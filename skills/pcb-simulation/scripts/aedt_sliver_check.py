#!/usr/bin/env python
"""Geometry cleanliness gate: find sliver bodies, sliver faces and tiny edges in any material.

Run after every Boolean edit and before every GenerateMesh. Independent of aedt_preflight_audit.py.

Input is a native readback JSON, either form:
  {"objects": {name: {"edges": [{"id", "length_mm"}], "face_data": [{"id", "edge_ids", "area_mm2"}]}}}
  {"objects": {name: [{"id", "area_mm2", "perimeter_mm", "shortest_edge_mm"}]}}
and/or a board plan JSON ("--plan") with layers[layer][net] = [{"outer": [[x, y], ...], "holes": [...]}].

Metric: mean width = 2 * area / perimeter. A body whose largest face is thinner than --min-body-width-um
cannot be fabricated. Exit 1 on any failure not covered by --exceptions (object or object:id, with reason).
"""
import argparse
import json
import math
import sys


def faces_of(obj):
    """Return (rows, shortest_edge_um) with rows of (face_id, area_mm2, perimeter_mm)."""
    if isinstance(obj, list):
        rows = [(f["id"], f["area_mm2"], f["perimeter_mm"]) for f in obj]
        edges = [f["shortest_edge_mm"] for f in obj if f.get("shortest_edge_mm") is not None]
        return rows, [(None, e) for e in edges]
    edges = {e["id"]: e["length_mm"] for e in obj.get("edges", [])}
    rows = []
    for f in obj.get("face_data", []):
        area = f.get("area_mm2", f.get("area", 0)) or 0
        rows.append((f.get("id"), area, sum(edges[i] for i in f.get("edge_ids", []) if i in edges)))
    return rows, list(edges.items())


def width_um(area, perimeter):
    return 2 * area / perimeter * 1000 if perimeter > 0 else 0.0


def check_objects(objects, a):
    out = {"bodies": [], "faces": [], "edges": [], "warn_faces": 0, "checked_objects": 0, "checked_faces": 0}
    for name, obj in objects.items():
        rows, edges = faces_of(obj)
        rows = [r for r in rows if r[1] > 0 and r[2] > 0]
        if not rows:
            continue
        out["checked_objects"] += 1
        out["checked_faces"] += len(rows)
        # A swept sliver has two equal thin caps whose walls can be larger than the caps, so the largest
        # face does not reveal it. Long-perimeter test excludes short arc-facet side walls of normal copper.
        pmax = max(r[2] for r in rows)
        thin = sorted((r for r in rows if width_um(r[1], r[2]) < a.min_body_width_um and r[2] >= 0.25 * pmax),
                      key=lambda r: r[1])
        # Exactly two: a via barrel has many equal thin long facets and is not a sliver.
        same = [[y for y in thin if abs(x[1] - y[1]) <= 0.01 * y[1]] for x in thin]
        long_faces = sum(1 for r in rows if r[2] >= 0.5 * pmax)
        cap = next((g[0] for g in same if len(g) == 2), None) if long_faces <= 6 else None
        if cap is None and width_um(*max(rows, key=lambda r: r[1])[1:]) < a.min_body_width_um:
            cap = max(rows, key=lambda r: r[1])
        if cap is not None:
            out["bodies"].append({"object": name, "largest_face": cap[0], "mean_width_um": round(width_um(cap[1], cap[2]), 4),
                                  "area_um2": round(cap[1] * 1e6, 2), "perimeter_mm": round(cap[2], 4)})
        for fid, area, perim in rows:
            w = width_um(area, perim)
            if w < a.min_face_width_um:
                out["faces"].append({"object": name, "face": fid, "mean_width_um": round(w, 4)})
            elif w < a.warn_face_width_um:
                out["warn_faces"] += 1
        for eid, length in edges:
            if length * 1000 < a.min_edge_um:
                # eid None: scan input keeps only each face's shortest edge, so records can repeat and undercount.
                out["edges"].append({"object": name, "edge": eid, "length_um": round(length * 1000, 4),
                                     "independent_edge": eid is not None})
    return out


def ring_stats(ring):
    n = len(ring)
    area = abs(sum(ring[i][0] * ring[(i + 1) % n][1] - ring[(i + 1) % n][0] * ring[i][1] for i in range(n))) / 2
    perim = sum(math.dist(ring[i], ring[(i + 1) % n]) for i in range(n))
    return area, perim


def check_plan(plan, a):
    out = []
    for layer, nets in plan.get("layers", {}).items():
        for net, polys in nets.items():
            for k, q in enumerate(polys):
                area, perim = ring_stats(q["outer"])
                w = width_um(area, perim)
                if w < a.min_body_width_um:
                    out.append({"layer": layer, "net": net, "index": k, "points": len(q["outer"]),
                                "mean_width_um": round(w, 4), "area_um2": round(area * 1e6, 2),
                                "first_point": q["outer"][0]})
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--readback", action="append", default=[], help="native readback or scan JSON")
    p.add_argument("--plan", action="append", default=[], help="board plan JSON")
    p.add_argument("--min-body-width-um", type=float, default=10.0,
                   help="whole-body limit. Default 10 um avoids via-fill rings at about 19 um; for plan copper "
                        "pass the board house line-width limit and record its source")
    p.add_argument("--min-face-width-um", type=float, default=1.0)
    p.add_argument("--warn-face-width-um", type=float, default=5.0)
    p.add_argument("--min-edge-um", type=float, default=1.0)
    p.add_argument("--exceptions", help="JSON {object or object:id: reason}")
    p.add_argument("--out")
    a = p.parse_args(argv)
    if not a.readback and not a.plan:
        p.error("give --readback or --plan")
    exc = json.load(open(a.exceptions, encoding="utf8")) if a.exceptions else {}

    def allowed(obj, item_id):
        return obj in exc or f"{obj}:{item_id}" in exc

    report = {"thresholds": {k: getattr(a, k) for k in
                             ("min_body_width_um", "min_face_width_um", "warn_face_width_um", "min_edge_um")},
              "exceptions": exc, "sources": []}
    fail = 0
    for path in a.readback:
        data = json.load(open(path, encoding="utf8"))
        r = check_objects(data["objects"], a)
        r["bodies"] = [x for x in r["bodies"] if not allowed(x["object"], x["largest_face"])]
        r["faces"] = [x for x in r["faces"] if not allowed(x["object"], x["face"])]
        r["edges"] = [x for x in r["edges"] if not allowed(x["object"], x["edge"])]
        fail += len(r["bodies"]) + len(r["faces"]) + len(r["edges"])
        report["sources"].append(dict(r, path=path))
        print(f"{path}: objects={r['checked_objects']} faces={r['checked_faces']} sliver_bodies={len(r['bodies'])} "
              f"thin_faces={len(r['faces'])} short_edges={len(r['edges'])} warn_faces={r['warn_faces']}")
        for x in r["bodies"][:30]:
            print("  BODY", x)
        for x in r["faces"][:15]:
            print("  FACE", x)
        for x in r["edges"][:15]:
            print("  EDGE", x)
    for path in a.plan:
        r = check_plan(json.load(open(path, encoding="utf8")), a)
        fail += len(r)
        report["sources"].append({"path": path, "plan_slivers": r})
        print(f"{path}: plan_slivers={len(r)}")
        for x in r[:30]:
            print("  PLAN", x)
    report["result"] = "FAIL" if fail else "PASS"
    if a.out:
        json.dump(report, open(a.out, "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print("RESULT:", report["result"], f"({fail} items)")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
