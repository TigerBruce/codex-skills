"""Read-only pre-submit audit of a native HFSS .aedt file (v2, 2026-11-03).

Two modes:

  audit (default)
    python -I aedt_preflight_audit.py CANDIDATE.aedt --setup SETUP
           [--reference OK.aedt | --no-reference-reason "..."]
           [--g3derr FILE ...] [--via-sides 16] [--expect-vias N]
           [--max-body-faces 15000] [--max-face-ratio 1.5]
           [--max-iterative-residual 1e-6] --out preflight.json

  gate (call immediately before GenerateMesh / Analyze; exit 0 = may submit)
    python -I aedt_preflight_audit.py --gate preflight.json CANDIDATE.aedt --setup SETUP

The .aedt is only read as text. Missing or unreadable key data is a FAIL, never a
silent pass. Exit code: 0 = PASS, 1 = FAIL, 2 = usage error.
Regression tests: tests/test_preflight.py (must stay green after any change).
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone

SCRIPT_VERSION = "2.2"

BEGIN = re.compile(r"^\s*\$begin '([^']*)'")
END = re.compile(r"^\s*\$end '([^']*)'")
KV = re.compile(r"^\s*([A-Za-z_][\w+\-]*)=(.*)$")
# via copper and via cores (resin / plug) share the same circumference rule
VIA_NAME = re.compile(r"(?i)(^via|_via|via_|barrel|resin|plug|drill|hole)")
TOPO_KEYS = {"NumFaces": "faces", "NumLoops": "loops", "NumEdges": "edges"}
NO_DESIGN = "<no design block>"
OTHER_DESIGN_BLOCKS = {"Q3DModel", "2DExtractorModel", "HFSS 3D Layout Design", "Circuit Design",
                       "Maxwell3DModel", "Maxwell2DModel", "IcepakModel"}
# layer / plane / mask bodies can share a tube's topology (plate with one hole)
LAYER_LIKE = re.compile(r"(?i)layer|solder|mask|dielectric|gnd|ground|plane|pour|gap|fill|region|board")
# the only manual items the gate accepts as closed; each needs evidence
MANUAL_ITEMS = ("ports_and_reference_planes", "rlc_values", "materials_readback",
                "stackup", "airbox_padding")
# circumference counts that via exporters / users actually produce
EXPORTER_SIDES = {6, 8, 12, 16, 24, 32, 36, 48, 64, 72, 128}


def unquote(v):
    v = v.strip()
    return v[1:-1] if len(v) >= 2 and v[0] == v[-1] == "'" else v


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def new_design():
    return {"bodies": {}, "mesh": {}, "setups": {}, "bounds": Counter(), "boxes": [], "mesh_ops": 0}


def parse(path):
    """Collect, per HFSS design, body topology (final state), mesh settings, setups, boundaries,
    region boxes. Content outside any HFSSModel block is filed under NO_DESIGN."""
    designs = {NO_DESIGN: new_design()}
    other_designs = []
    stack = []
    part = box = setup = None
    d = designs[NO_DESIGN]
    pending = None  # HFSSModel block opened, name not read yet
    bound_type = None  # (depth, BoundType) of the boundary block being read
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = BEGIN.match(line)
            if m:
                name = m.group(1)
                stack.append(name)
                if len(stack) == 2 and name == "HFSSModel":
                    pending = new_design()
                    d = pending
                elif len(stack) == 2 and name in OTHER_DESIGN_BLOCKS:
                    other_designs.append(name)
                if name == "GeometryPart":
                    part = {"name": None, "faces": None, "loops": None, "edges": None}
                elif len(stack) >= 2 and stack[-2] == "MeshOperations":
                    d["mesh_ops"] += 1
                elif len(stack) >= 2 and stack[-2] == "SolveSetups":
                    setup = d["setups"].setdefault(name, {})
                elif name == "BoxParameters":
                    box = {}
                continue
            m = END.match(line)
            if m:
                name = m.group(1)
                if stack:
                    stack.pop()
                if len(stack) == 1 and name == "HFSSModel":
                    if pending is not None:  # design without a readable name
                        designs[f"<unnamed {len(designs)}>"] = pending
                        pending = None
                    d = designs[NO_DESIGN]
                elif name == "GeometryPart" and part is not None:
                    if part["name"]:
                        d["bodies"][part["name"]] = part
                    part = None
                elif setup is not None and stack and stack[-1] == "SolveSetups":
                    setup = None
                elif name == "BoxParameters" and box is not None:
                    d["boxes"].append(box)
                    box = None
                continue
            m = KV.match(line)
            if not m:
                continue
            key, val = m.group(1), unquote(m.group(2))
            top = stack[-1] if stack else ""
            if pending is not None and len(stack) == 2 and key == "Name":
                designs[val] = pending
                pending = None
                continue
            if part is not None:
                if top == "Attributes" and key == "Name" and part["name"] is None:
                    part["name"] = val
                elif top == "Topology" and key in TOPO_KEYS:
                    part[TOPO_KEYS[key]] = int(val)  # last topology = final body state
                elif box is not None and key.endswith(("Size", "Position")):
                    box[key] = val
                continue
            if "MeshSettings" in stack:
                d["mesh"][key] = val
            elif setup is not None and top == setup_name(stack):
                setup.setdefault(key, val)
            elif key == "BoundType":
                d["bounds"][val] += 1
                bound_type = (len(stack), val)
            elif key == "Type" and val == "IE" and bound_type == (len(stack), "Hybrid Region"):
                # 2026-11-11: an IE hybrid region is an open-region formulation (pure-IE linked target)
                d["bounds"]["IE Region"] += 1
    out = {}
    for name, x in designs.items():
        if name == NO_DESIGN and not (x["bodies"] or x["setups"] or x["mesh"]):
            continue  # nothing outside designs: real projects
        mesh = dict(x["mesh"], MeshOperationCount=x["mesh_ops"])
        out[name] = {"bodies": x["bodies"], "mesh": mesh, "setups": x["setups"],
                     "boundaries": dict(x["bounds"]), "region_boxes": x["boxes"]}
    return out, other_designs


def pick_design(path, wanted):
    """Return (design_name, data, problem). Multi-design files need --design."""
    designs, others = parse(path)
    if wanted:
        if wanted in designs:
            return wanted, designs[wanted], None
        return wanted, None, f"design {wanted!r} not found; HFSS designs {list(designs)}"
    if len(designs) == 1:
        name = next(iter(designs))
        return name, designs[name], None
    return None, None, f"{len(designs)} HFSS designs {list(designs)} (others {others}); pass --design"


def setup_name(stack):
    """Name of the setup block when the current line sits directly inside it."""
    return stack[-1] if len(stack) >= 2 and stack[-2] == "SolveSetups" else None


def polygon_sides(b):
    """Sides of an extruded polygon body: solid prism F=n+2, E=3n; tube F=2n+2, E=6n, 2 extra loops.
    Returns (n, hollow) or (None, None) when the topology is not a clean prism/tube."""
    f, e, lp = b["faces"], b["edges"], b["loops"]
    if not f or not e or lp is None:
        return None, None
    hollow = lp - f == 2
    n = (f - 2) // 2 if hollow else f - 2
    if n < 3 or e != (6 * n if hollow else 3 * n):
        return None, None
    return n, hollow


def summarize(d, not_via=()):
    bodies = d["bodies"]
    faces = {k: v["faces"] for k, v in bodies.items() if v["faces"] is not None}
    vias, unparsed_vias, prism_like = {}, [], []
    for k, b in bodies.items():
        n, hollow = polygon_sides(b)
        if k in not_via:
            continue
        # a via-like name always means via; the broad layer rule only guards the unnamed-tube heuristic
        # (2026-11-03 Codex finding: 'via_gnd_1' was skipped because of 'gnd'). Exceptions go through --not-via.
        if VIA_NAME.search(k):
            if n is None:
                unparsed_vias.append(k)
            else:
                vias[k] = {"sides": n, "hollow": hollow}
        elif n is not None and n >= 12 and hollow and not LAYER_LIKE.search(k):
            # hollow polygon tubes not named like vias or layers are the usual signature of a renamed via
            prism_like.append((k, n))
    return {
        "body_count": len(bodies),
        "bodies_with_topology": len(faces),
        "total_faces": sum(faces.values()),
        "top_bodies_by_faces": sorted(faces.items(), key=lambda kv: -kv[1])[:12],
        "via_count": len(vias),
        "via_sides_histogram": dict(Counter(v["sides"] for v in vias.values())),
        "vias": vias,
        "via_named_without_clean_topology": unparsed_vias,
        "unnamed_hollow_tubes": prism_like,
        "mesh": d["mesh"], "setups": d["setups"],
        "boundaries": d["boundaries"], "region_boxes": d["region_boxes"],
    }


def g3derr_oblique(paths):
    """Per file: 'oblique' with counts, 'clean' if the file has no Phi-suitability complaint,
    'unparsed' if it complains in a form this parser does not understand."""
    pat = re.compile(r"Found (\d+) oblique bodies and (\d+) oblique faces")
    complaint = re.compile(r"(?i)oblique|not suitable for phi|illegal tet")
    out = []
    for p in paths:
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                txt = fh.read()
        except OSError as exc:
            out.append({"file": p, "status": "unreadable", "detail": str(exc)})
            continue
        hits = [{"bodies": int(m.group(1)), "faces": int(m.group(2))} for m in pat.finditer(txt)]
        if hits:
            out.append({"file": p, "status": "oblique" if any(h["bodies"] for h in hits) else "clean", "hits": hits})
        elif complaint.search(txt):
            out.append({"file": p, "status": "unparsed"})
        elif "G3dErrFileVersion" in txt:
            out.append({"file": p, "status": "clean"})  # recognised mesher file, no Phi complaint
        else:
            # empty or unrelated text: not evidence of a clean mesh (2026-11-03 Codex finding)
            out.append({"file": p, "status": "not_a_g3derr"})
    return out


def audit(a):
    dname, ddata, dprob = pick_design(a.candidate, a.design)
    cand = summarize(ddata or {"bodies": {}, "mesh": {}, "setups": {}, "boundaries": {}, "region_boxes": []}, a.not_via)
    ref = None
    if a.reference:
        _, rdata, _ = pick_design(a.reference, a.reference_design)
        ref = summarize(rdata or {"bodies": {}, "mesh": {}, "setups": {}, "boundaries": {}, "region_boxes": []})
    checks = []

    def add(cid, ok, detail, hard=True):
        checks.append({"id": cid, "pass": bool(ok), "hard": hard, "detail": detail})

    add("C0_design_bound", dprob is None, dprob or f"design {dname!r}")
    if a.not_via:
        add("C1_not_via_overrides", True, f"bodies declared not-via by the operator (must be justified in the report): {a.not_via}", hard=False)
    # C0: refuse to judge a file we could not read
    ok0 = cand["bodies_with_topology"] > 0 and "MeshMethod" in cand["mesh"] and cand["setups"]
    add("C0_candidate_readable", ok0,
        f"bodies with topology {cand['bodies_with_topology']}, MeshMethod "
        f"{cand['mesh'].get('MeshMethod')}, setups {list(cand['setups'])}")
    if ref is not None:
        add("C0_reference_readable", ref["bodies_with_topology"] > 0 and "MeshMethod" in ref["mesh"],
            f"reference bodies with topology {ref['bodies_with_topology']}, MeshMethod {ref['mesh'].get('MeshMethod')}")
    add("C0_setup_bound", a.setup in cand["setups"], f"--setup {a.setup!r}; setups in file {list(cand['setups'])}")

    # C1: via circumference must equal the required side count (default 16, user rule)
    wrong = {k: v["sides"] for k, v in cand["vias"].items() if v["sides"] != a.via_sides}
    add("C1_via_sides", not wrong and not cand["via_named_without_clean_topology"],
        f"required {a.via_sides}; histogram {cand['via_sides_histogram']}; "
        f"{len(wrong)} wrong; via-named bodies without clean prism/tube topology "
        f"{cand['via_named_without_clean_topology'][:10]}")
    # a plate with one hole has the same topology as a tube, so only exporter-style side counts are hard
    suspect = [(k, n) for k, n in cand["unnamed_hollow_tubes"] if n in EXPORTER_SIDES and n != a.via_sides]
    other = [t for t in cand["unnamed_hollow_tubes"] if t not in suspect]
    add("C1_unnamed_tubes", not suspect,
        f"tubes not named like vias with exporter side counts (likely renamed vias): {suspect[:10]}")
    if other:
        add("C1_unnamed_tubes_review", True, f"other tube-like bodies, check by eye: {other[:10]}", hard=False)
    if a.expect_vias is not None:
        add("C1_via_count", cand["via_count"] == a.expect_vias,
            f"detected {cand['via_count']}, expected {a.expect_vias}")
    if ref is not None and ref["via_count"] > 0:
        add("C1_vias_found", cand["via_count"] > 0,
            f"candidate vias {cand['via_count']}, reference vias {ref['via_count']}")

    # C2/C3: geometric discretisation cost
    big = [(k, f) for k, f in cand["top_bodies_by_faces"] if f > a.max_body_faces]
    add("C2_body_faces", not big, f"bodies over {a.max_body_faces} faces: {big}")
    if ref is not None:
        ratio = cand["total_faces"] / max(ref["total_faces"], 1)
        add("C3_face_ratio", ratio <= a.max_face_ratio,
            f"total faces {cand['total_faces']} vs reference {ref['total_faces']} "
            f"(x{ratio:.2f}, limit x{a.max_face_ratio})")
    else:
        add("C3_face_ratio", bool(a.no_reference_reason),
            f"no reference; reason given: {a.no_reference_reason!r}")

    # C4/C5: mesh method and settings
    mm = cand["mesh"].get("MeshMethod")
    if a.diagnostic_mesh_method:
        # H4 (revised 2026-11-11): a diagnostic copy may force a mesher; its results are never formal values
        add("C4_mesh_method", mm == a.diagnostic_mesh_method and bool(a.diagnostic_reason),
            f"DIAGNOSTIC ONLY: MeshMethod={mm}, forced {a.diagnostic_mesh_method}; reason: {a.diagnostic_reason!r}")
    elif ref is not None:
        add("C4_mesh_method", mm == ref["mesh"].get("MeshMethod"),
            f"candidate {mm} / reference {ref['mesh'].get('MeshMethod')}")
        keys = set(cand["mesh"]) | set(ref["mesh"])
        diffs = {k: (cand["mesh"].get(k), ref["mesh"].get(k)) for k in sorted(keys)
                 if cand["mesh"].get(k) != ref["mesh"].get(k)}
        add("C5_mesh_settings_diff", not diffs,
            f"differences (candidate, reference) — each must be registered in the method list: {diffs}", hard=False)
    else:
        add("C4_mesh_method", mm == "Auto", f"MeshMethod={mm}; expected Auto without a reference")

    # C6: oblique faces from an earlier mesh attempt
    if a.g3derr:
        obl = g3derr_oblique(a.g3derr)
        add("C6_oblique_faces", all(o["status"] == "clean" for o in obl),
            f"g3derr reports (unparsed/unreadable also FAIL — a diagnostic we cannot read is not a clean one): {obl}")
    else:
        add("C6_oblique_faces", True, "no g3derr given (first mesh); rerun with --g3derr after any mesh attempt", hard=False)

    # C7: open boundary must exist; padding is judged by the reviewer from the box size
    rad = sum(cand["boundaries"].get(k, 0) for k in ("Radiation", "PML", "FE-BI", "IE Region"))
    add("C7_open_boundary", rad > 0 and cand["region_boxes"],
        f"Radiation/PML/FE-BI/IE-region boundaries {rad} (IE regions {cand['boundaries'].get('IE Region', 0)}: "
        f"reviewer confirms no closed FEM region remains); region boxes {cand['region_boxes']}")
    add("C7_airbox_padding", True,
        f"padding not computable from .aedt text; reviewer compares box {cand['region_boxes']} "
        f"with the reference rule", hard=False)

    # C8: iterative solver residual must be present and tight
    s = cand["setups"].get(a.setup, {})
    if s.get("DrivenSolverType", "").lower().startswith("iterative"):
        r = s.get("IterativeResidual")
        try:
            ok8 = r is not None and float(r) <= a.max_iterative_residual
        except ValueError:
            ok8 = False
        add("C8_iterative_residual", ok8, f"IterativeResidual {r} (limit {a.max_iterative_residual})")
    else:
        add("C8_iterative_residual", True, f"solver {s.get('DrivenSolverType', 'not iterative / not stated')}", hard=False)
    # C8b: a setup created through the API silently falls back to Direct (2026-11-03); pin the approved solver
    if a.expect_solver:
        got = s.get("DrivenSolverType", "")
        add("C8_solver_type", got.lower().startswith(a.expect_solver.lower()),
            f"setup solver {got or 'not stated'}; approved {a.expect_solver}")

    failed = [c["id"] for c in checks if c["hard"] and not c["pass"]]
    report = {
        "script_version": SCRIPT_VERSION,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "native HFSS .aedt text only; SIwave / 3D Layout / Q3D use the manual checklist",
        "candidate": a.candidate, "candidate_sha256": sha256(a.candidate), "design": dname, "setup": a.setup,
        "reference": a.reference, "reference_sha256": sha256(a.reference) if a.reference else None,
        "parameters": {k: getattr(a, k) for k in (
            "via_sides", "expect_vias", "max_body_faces", "max_face_ratio",
            "max_iterative_residual", "no_reference_reason", "g3derr", "not_via",
            "diagnostic_mesh_method", "diagnostic_reason")},
        "manual_items_required_at_gate": list(MANUAL_ITEMS),
        "checks": checks, "failed": failed, "result": "FAIL" if failed else "PASS",
        "candidate_summary": {k: v for k, v in cand.items() if k != "vias"},
        "reference_summary": {k: v for k, v in ref.items() if k != "vias"} if ref else None,
    }
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
    for c in checks:
        tag = "PASS" if c["pass"] else ("FAIL" if c["hard"] else "NOTE")
        print(f"[{tag}] {c['id']}: {c['detail']}")
    print("RESULT:", report["result"])
    return 1 if failed else 0


def gate(a):
    """Refuse submission unless a PASS report exists for exactly this file, setup and script version."""
    try:
        with open(a.gate, encoding="utf-8") as fh:
            rep = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"GATE FAIL: cannot read report {a.gate}: {exc}")
        return 1
    problems = []
    if rep.get("result") != "PASS":
        problems.append(f"report result {rep.get('result')} (failed {rep.get('failed')})")
    if rep.get("script_version") != SCRIPT_VERSION:
        problems.append(f"report script {rep.get('script_version')} != current {SCRIPT_VERSION}")
    if rep.get("candidate_sha256") != sha256(a.candidate):
        problems.append("candidate .aedt changed since the audit (sha256 mismatch)")
    if rep.get("setup") != a.setup:
        problems.append(f"audited setup {rep.get('setup')!r} != submitted setup {a.setup!r}")
    # the design is always checked: taken from --design, or resolved as the file's only design
    dname, _, dprob = pick_design(a.candidate, a.design)
    if dprob:
        problems.append(dprob)
    elif rep.get("design") != dname:
        problems.append(f"audited design {rep.get('design')!r} != submitted design {dname!r}")
    problems += manual_problems(a.manual_checks, rep.get("candidate_sha256"))
    print("GATE " + ("FAIL: " + "; ".join(problems) if problems else "PASS"))
    return 1 if problems else 0


def manual_problems(path, sha):
    """Manual checklist must exist, be bound to the same file hash, and close every item with evidence.
    Format: {"candidate_sha256": "...", "items": {"<item>": {"done": true, "evidence": "path or note"}}}"""
    if not path:
        return ["no --manual-checks file: manual items " + ", ".join(MANUAL_ITEMS) + " not closed"]
    try:
        with open(path, encoding="utf-8") as fh:
            man = json.load(fh)
    except (OSError, ValueError) as exc:
        return [f"cannot read manual checks {path}: {exc}"]
    out = []
    if man.get("candidate_sha256") != sha:
        out.append("manual checks were made on a different file (sha256 mismatch)")
    items = man.get("items", {})
    for k in MANUAL_ITEMS:
        it = items.get(k) or {}
        if it.get("done") is not True or not str(it.get("evidence", "")).strip():
            out.append(f"manual item {k!r} not closed with evidence")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidate")
    ap.add_argument("--setup", required=True)
    ap.add_argument("--gate", help="preflight.json to verify instead of auditing")
    ap.add_argument("--manual-checks", help="gate: closed manual checklist JSON bound to the same file hash")
    ap.add_argument("--design", help="HFSS design name; required when the project has several")
    ap.add_argument("--reference-design")
    ap.add_argument("--not-via", nargs="*", default=[],
                    help="bodies proven not to be vias (e.g. layer plates); listed in the report")
    ap.add_argument("--reference")
    ap.add_argument("--no-reference-reason", default="")
    ap.add_argument("--diagnostic-mesh-method", default="",
                    help="diagnostic copies only: forced MeshMethod (e.g. AnsoftTAU); needs --diagnostic-reason")
    ap.add_argument("--diagnostic-reason", default="")
    ap.add_argument("--g3derr", nargs="*", default=[])
    ap.add_argument("--out")
    ap.add_argument("--via-sides", type=int, default=16)
    ap.add_argument("--expect-vias", type=int)
    ap.add_argument("--max-body-faces", type=int, default=15000)
    ap.add_argument("--max-face-ratio", type=float, default=1.5)
    ap.add_argument("--max-iterative-residual", type=float, default=1e-6)
    ap.add_argument("--expect-solver", help="approved DrivenSolverType prefix, e.g. Iterative or Direct")
    a = ap.parse_args()
    return gate(a) if a.gate else audit(a)


if __name__ == "__main__":
    sys.exit(main())
