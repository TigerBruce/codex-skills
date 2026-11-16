"""Regression tests for aedt_preflight_audit.py. Run: python -I test_preflight.py

Every basic error that cost time must have a case here: the bad model must FAIL on the
expected check, and a clean model must PASS. Real-project cases are skipped when the file
is absent on this machine.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "aedt_preflight_audit.py"
OFFICIAL_BAD = Path(r"E:\ANSYS_Project\RF\NRF54_FRONTEND_LOCAL_R1\QUEUE_Q3B_X9_MASK_20261102\X9_official_nominal_2440_v2.aedt")
OFFICIAL_G3DERR = Path(r"E:\ANSYS_Project\RF\NRF54_FRONTEND_LOCAL_R1\QUEUE_Q4A_X9_20261102\mesher_diagnostics\defn_X9_2440.g3derr")
A_REFERENCE = Path(r"E:\ANSYS_Project\RF\NRF54_FRONTEND_LOCAL_R1\FALLBACK_RLC\A\frontend_rlc_a_adaptive.aedt")
OFFICIAL_FIXED = Path(r"E:\ANSYS_Project\RF\NRF54_FRONTEND_LOCAL_R1\QUEUE_Q4A_X9_REMESH_20261103\X9_official_16side_1um_centered.aedt")


def part(name, faces, edges, loops):
    return f"""$begin 'GeometryPart'
$begin 'Attributes'
Name='{name}'
$end 'Attributes'
$begin 'Operations'
$begin 'Operation'
$begin 'OperationIdentity'
$begin 'Topology'
NumFaces={faces}
NumLoops={loops}
NumEdges={edges}
$end 'Topology'
$end 'OperationIdentity'
$end 'Operation'
$end 'Operations'
$end 'GeometryPart'
"""


def tube(name, n):
    return part(name, 2 * n + 2, 6 * n, 2 * n + 4)


def prism(name, n):
    return part(name, n + 2, 3 * n, n + 2)


def model(bodies, mesh_method="Auto", residual="1e-06", radiation=True, box=True):
    region = """$begin 'GeometryPart'
$begin 'Attributes'
Name='Region'
$end 'Attributes'
$begin 'Operation'
OperationType='Box'
$begin 'BoxParameters'
XSize='30mm'
YSize='30mm'
ZSize='30mm'
$end 'BoxParameters'
$end 'Operation'
$end 'GeometryPart'
""" if box else ""
    bound = "$begin 'Rad1'\nBoundType='Radiation'\n$end 'Rad1'\n" if radiation else ""
    return f"""$begin 'Model'
{''.join(bodies)}{region}$end 'Model'
$begin 'BoundarySetup'
{bound}$end 'BoundarySetup'
$begin 'MeshSetup'
$begin 'MeshSettings'
MeshMethod='{mesh_method}'
SliderMeshSettings=5
$end 'MeshSettings'
$begin 'MeshOperations'
$end 'MeshOperations'
$end 'MeshSetup'
$begin 'SolveSetups'
$begin 'S1'
Frequency='2.44GHz'
DrivenSolverType='Iterative Solver'
IterativeResidual={residual}
$end 'S1'
$end 'SolveSetups'
"""


def run(args):
    # decode as UTF-8 whatever the console code page or -X utf8 mode is (2026-11-03 Codex finding)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True,
                       encoding="utf-8", errors="replace", env=env)
    return p.returncode, p.stdout + p.stderr


def fails(stdout):
    return {line.split("]")[1].split(":")[0].strip() for line in stdout.splitlines() if line.startswith("[FAIL]")}


def main():
    tmp = Path(tempfile.mkdtemp())
    good_bodies = [tube("via_1", 16), prism("REF_RESIN_1", 16), prism("Top_Layer", 200), prism("Top_Solder", 400)]

    def write(name, text):
        p = tmp / name
        p.write_text(text, encoding="utf-8")
        return p

    good = write("good.aedt", model(good_bodies))
    results = []

    def case(title, args, expect_rc, must_fail=(), must_not_fail=()):
        rc, out = run(args)
        f = fails(out)
        crashed = "Traceback" in out
        ok = rc == expect_rc and set(must_fail) <= f and not (set(must_not_fail) & f) and not crashed
        results.append((ok, title + (" [CRASH]" if crashed else ""), rc, sorted(f)))

    def manual(path, sha, missing=()):
        items = {k: {"done": True, "evidence": "fixture"} for k in
                 ("ports_and_reference_planes", "rlc_values", "materials_readback", "stackup", "airbox_padding")
                 if k not in missing}
        path.write_text(json.dumps({"candidate_sha256": sha, "items": items}), encoding="utf-8")
        return path

    case("clean model passes", [good, "--setup", "S1", "--reference", good], 0)
    case("empty file fails", [write("empty.aedt", ""), "--setup", "S1", "--reference", good], 1, ["C0_candidate_readable"])
    case("empty reference fails", [good, "--setup", "S1", "--reference", write("e2.aedt", "")], 1, ["C0_reference_readable"])
    case("unknown setup fails", [good, "--setup", "X", "--reference", good], 1, ["C0_setup_bound"])
    case("32-sided via fails", [write("v32.aedt", model([tube("via_1", 32)] + good_bodies[1:])), "--setup", "S1", "--reference", good], 1, ["C1_via_sides"])
    v6_bodies = [tube("via_1", 6), prism("REF_RESIN_1", 6)] + good_bodies[2:]
    case("6-sided via fails unless specified", [write("v6.aedt", model(v6_bodies)), "--setup", "S1", "--reference", good], 1, ["C1_via_sides"])
    case("6-sided via passes when specified", [tmp / "v6.aedt", "--setup", "S1", "--reference", tmp / "v6.aedt", "--via-sides", "6"], 0)
    case("renamed 32-sided via is caught", [write("ren.aedt", model([tube("pin_7", 32)] + good_bodies)), "--setup", "S1", "--reference", good], 1, ["C1_unnamed_tubes"])
    case("plate with one hole is not a via", [write("plate.aedt", model(good_bodies + [tube("Mid_Layer_2_L32", 50)])), "--setup", "S1", "--reference", good], 0)
    case("layer plate with 36-edge hole is not a via (2026-11-03 false positive)",
         [write("plate36.aedt", model(good_bodies + [tube("Mid_Layer_2_L10", 36)])), "--setup", "S1", "--reference", good], 0)
    case("renamed 36-sided via still caught", [write("ren36.aedt", model(good_bodies + [tube("pin_9", 36)])), "--setup", "S1", "--reference", good], 1, ["C1_unnamed_tubes"])
    case("over-faceted body fails", [write("big.aedt", model(good_bodies + [part("Mask", 31136, 90000, 31136)])), "--setup", "S1", "--reference", good], 1, ["C2_body_faces", "C3_face_ratio"])
    case("Classic vs Auto fails", [write("cl.aedt", model(good_bodies, "AnsoftClassic")), "--setup", "S1", "--reference", good], 1, ["C4_mesh_method"])
    case("forced mesher on a diagnostic copy passes with a reason",
         [tmp / "cl.aedt", "--setup", "S1", "--reference", good, "--diagnostic-mesh-method", "AnsoftClassic", "--diagnostic-reason", "fixture"], 0)
    case("forced mesher without a reason fails",
         [tmp / "cl.aedt", "--setup", "S1", "--reference", good, "--diagnostic-mesh-method", "AnsoftClassic"], 1, ["C4_mesh_method"])
    case("no reference and no reason fails", [good, "--setup", "S1"], 1, ["C3_face_ratio"])
    case("missing residual fails", [write("nr.aedt", model(good_bodies, residual="")), "--setup", "S1", "--reference", good], 1, ["C8_iterative_residual"])
    case("loose residual fails", [write("lr.aedt", model(good_bodies, residual="1e-3")), "--setup", "S1", "--reference", good], 1, ["C8_iterative_residual"])
    case("no open boundary fails", [write("nb.aedt", model(good_bodies, radiation=False)), "--setup", "S1", "--reference", good], 1, ["C7_open_boundary"])
    # 2026-11-11: a pure-IE linked target has an IE hybrid region and no radiation boundary
    ie = "$begin 'IE1'\nBoundType='Hybrid Region'\nType='IE'\n$end 'IE1'\n"
    po = "$begin 'PO1'\nBoundType='Hybrid Region'\nType='PO'\n$end 'PO1'\n"
    nb_text = model(good_bodies, radiation=False)
    case("IE hybrid region counts as open boundary", [write("ie.aedt", nb_text.replace("$begin 'BoundarySetup'\n", "$begin 'BoundarySetup'\n" + ie)), "--setup", "S1", "--reference", good], 0)
    case("PO hybrid region alone is not an open boundary", [write("po.aedt", nb_text.replace("$begin 'BoundarySetup'\n", "$begin 'BoundarySetup'\n" + po)), "--setup", "S1", "--reference", good], 1, ["C7_open_boundary"])
    # 2026-11-03: a band-edge setup created through the API fell back to Direct
    direct = write("direct.aedt", model(good_bodies).replace("DrivenSolverType='Iterative Solver'", "DrivenSolverType='Direct Solver'"))
    case("setup silently on Direct fails when Iterative approved", [direct, "--setup", "S1", "--reference", good, "--expect-solver", "Iterative"], 1, ["C8_solver_type"])
    case("Iterative setup passes when Iterative approved", [good, "--setup", "S1", "--reference", good, "--expect-solver", "Iterative"], 0)

    # designs: a project with two HFSS designs must name the one being run
    def wrap(name, body):
        return f"$begin 'HFSSModel'\nName='{name}'\n{body}$end 'HFSSModel'\n"
    two = write("two.aedt", "$begin 'AnsoftProject'\n" + wrap("D1", model(good_bodies)) +
                wrap("D2", model([tube("via_1", 32)] + good_bodies[1:], "AnsoftClassic")) + "$end 'AnsoftProject'\n")
    case("two designs without --design fails", [two, "--setup", "S1", "--reference", good], 1, ["C0_design_bound"])
    case("design D1 selected passes", [two, "--setup", "S1", "--design", "D1", "--reference", good], 0)
    case("design D2 selected fails on its own vias", [two, "--setup", "S1", "--design", "D2", "--reference", good], 1,
         ["C1_via_sides", "C4_mesh_method"])
    case("unknown design fails", [two, "--setup", "S1", "--design", "D9", "--reference", good], 1, ["C0_design_bound"])

    # g3derr: a complaint we cannot parse is not a clean report
    case("unparsed Phi complaint fails", [good, "--setup", "S1", "--reference", good, "--g3derr",
                                         write("odd.g3derr", "Body/Face not suitable for Phi. (new wording)\n")], 1, ["C6_oblique_faces"])
    case("clean g3derr passes", [good, "--setup", "S1", "--reference", good, "--g3derr",
                                write("ok.g3derr", "G3dErrFileVersion 2025R1\n")], 0)
    case("empty g3derr is not clean", [good, "--setup", "S1", "--reference", good, "--g3derr",
                                      write("empty.g3derr", "")], 1, ["C6_oblique_faces"])
    case("unrelated text as g3derr is not clean", [good, "--setup", "S1", "--reference", good, "--g3derr",
                                                  write("notes.g3derr", "meshing finished ok\n")], 1, ["C6_oblique_faces"])
    case("via-named body with 'gnd' in the name is still checked (2026-11-03 Codex finding)",
         [write("vgnd.aedt", model(good_bodies + [tube("via_gnd_1", 36)])), "--setup", "S1", "--reference", good], 1, ["C1_via_sides"])
    case("missing g3derr file fails", [good, "--setup", "S1", "--reference", good, "--g3derr", tmp / "nope.g3derr"], 1, ["C6_oblique_faces"])
    case("--not-via override is honoured", [write("ren2.aedt", model([tube("pin_7", 32)] + good_bodies)), "--setup", "S1",
                                            "--reference", good, "--not-via", "pin_7"], 0)

    # gate: needs a PASS report for this exact file, setup and design, plus closed manual items on the same file
    rep = tmp / "pre.json"
    run([good, "--setup", "S1", "--reference", good, "--out", rep])
    sha = json.loads(rep.read_text(encoding="utf-8"))["candidate_sha256"]
    full = manual(tmp / "man.json", sha)
    case("gate passes with closed manual items", [good, "--setup", "S1", "--gate", rep, "--manual-checks", full], 0)
    case("gate fails without manual checks", [good, "--setup", "S1", "--gate", rep], 1)
    case("gate fails with an open manual item", [good, "--setup", "S1", "--gate", rep, "--manual-checks",
                                                 manual(tmp / "man2.json", sha, ["airbox_padding"])], 1)
    case("gate fails with manual checks of another file", [good, "--setup", "S1", "--gate", rep, "--manual-checks",
                                                           manual(tmp / "man3.json", "0" * 64)], 1)
    case("gate fails on other setup", [good, "--setup", "S2", "--gate", rep, "--manual-checks", full], 1)
    fail_rep = tmp / "fail.json"
    run([tmp / "v32.aedt", "--setup", "S1", "--reference", good, "--out", fail_rep])
    case("gate fails on a FAIL report", [tmp / "v32.aedt", "--setup", "S1", "--gate", fail_rep, "--manual-checks",
                                         manual(tmp / "man4.json", json.loads(fail_rep.read_text(encoding="utf-8"))["candidate_sha256"])], 1)
    # gate on a two-design file: the design must be named and must match the audited one (2026-11-03 Codex finding)
    rep_d1 = tmp / "pre_d1.json"
    run([two, "--setup", "S1", "--design", "D1", "--reference", good, "--out", rep_d1])
    man_two = manual(tmp / "man_two.json", json.loads(rep_d1.read_text(encoding="utf-8"))["candidate_sha256"])
    case("gate on two-design file passes with matching --design", [two, "--setup", "S1", "--design", "D1",
                                                                   "--gate", rep_d1, "--manual-checks", man_two], 0)
    case("gate on two-design file fails without --design", [two, "--setup", "S1", "--gate", rep_d1, "--manual-checks", man_two], 1)
    case("gate fails when submitted design differs", [two, "--setup", "S1", "--design", "D2",
                                                      "--gate", rep_d1, "--manual-checks", man_two], 1)
    good.write_text(model(good_bodies) + "\n", encoding="utf-8")
    case("gate fails after file change", [good, "--setup", "S1", "--gate", rep, "--manual-checks", full], 1)

    if OFFICIAL_BAD.exists() and A_REFERENCE.exists():
        case("2026-11-03 official board fails", [OFFICIAL_BAD, "--setup", "X9_2440", "--reference", A_REFERENCE,
                                                 "--g3derr", OFFICIAL_G3DERR], 1,
             ["C1_via_sides", "C2_body_faces", "C3_face_ratio", "C4_mesh_method", "C6_oblique_faces"])
        case("official board: layer plate not flagged as via", [OFFICIAL_BAD, "--setup", "X9_2440", "--reference", A_REFERENCE], 1,
             must_not_fail=["C1_unnamed_tubes"])
    else:
        results.append((None, "official board cases SKIPPED (file absent)", None, []))
    if OFFICIAL_FIXED.exists() and A_REFERENCE.exists():
        case("2026-11-03 rebuilt official board passes automatic checks", [OFFICIAL_FIXED, "--setup", "X9_2440",
                                                                          "--reference", A_REFERENCE], 0)
    else:
        results.append((None, "rebuilt official board case SKIPPED (file absent)", None, []))

    bad = [r for r in results if r[0] is False]
    skipped = [r for r in results if r[0] is None]
    for ok, title, rc, f in results:
        tag = "SKIP" if ok is None else ("ok  " if ok else "FAIL")
        print(f"{tag} {title}  rc={rc} failed={f}")
    print(json.dumps({"total": len(results), "failed": len(bad), "skipped": len(skipped)}))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
