"""Regression cases for aedt_sliver_check.py. Run: python -I scripts/tests/test_sliver_check.py"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "aedt_sliver_check.py")


def run(data, *extra, kind="--readback"):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "in.json")
        json.dump(data, open(path, "w", encoding="utf8"))
        args = [sys.executable, "-I", SCRIPT, kind, path, *extra]
        return subprocess.run(args, capture_output=True, text=True).returncode


GOOD = {"objects": {"copper": [{"id": 1, "area_mm2": 1.0, "perimeter_mm": 4.0, "shortest_edge_mm": 0.04}]}}
# Real failure: PCB_L1_N3_1 RF6 Boolean residue, 295.63 um2, perimeter 1.5048 mm, 0.393 um mean width.
SLIVER = {"objects": {"PCB_L1_N3_1": [{"id": 199163, "area_mm2": 295.63e-6, "perimeter_mm": 1.5048,
                                       "shortest_edge_mm": 0.04}]}}
PLASTIC = {"objects": {"shell": [{"id": 5, "area_mm2": 50.0, "perimeter_mm": 30.0, "shortest_edge_mm": 0.0002}]}}
THIN_FACE = {"objects": {"nickel": [{"id": 7, "area_mm2": 2.0, "perimeter_mm": 6.0, "shortest_edge_mm": 0.05},
                                    {"id": 8, "area_mm2": 10.17e-6, "perimeter_mm": 0.2002, "shortest_edge_mm": 0.05}]}}
READBACK_FORM = {"objects": {"copper": {"edges": [{"id": 1, "length_mm": 1.0}, {"id": 2, "length_mm": 1.0},
                                                  {"id": 3, "length_mm": 1.0}, {"id": 4, "length_mm": 1.0}],
                                        "face_data": [{"id": 9, "edge_ids": [1, 2, 3, 4], "area_mm2": 1.0}]}}}
# Swept form of the real failure: walls (0.75 mm x 40.64 um) are larger than the 0.39 um wide caps.
SWEPT_SLIVER = {"objects": {"PCB_L1_N3_1": [
    {"id": 1, "area_mm2": 295.63e-6, "perimeter_mm": 1.5048, "shortest_edge_mm": 0.0014},
    {"id": 2, "area_mm2": 295.63e-6, "perimeter_mm": 1.5048, "shortest_edge_mm": 0.0014},
    {"id": 3, "area_mm2": 0.0305, "perimeter_mm": 1.5813, "shortest_edge_mm": 0.0014},
    {"id": 4, "area_mm2": 0.0305, "perimeter_mm": 1.5813, "shortest_edge_mm": 0.0014}]}}
# A normal pad: arc-facet walls are thin (15 x 40 um) and come in equal pairs, but must not count as caps.
PAD = {"objects": {"pad": [{"id": 1, "area_mm2": 0.0177, "perimeter_mm": 0.471, "shortest_edge_mm": 0.015},
                           {"id": 2, "area_mm2": 0.0177, "perimeter_mm": 0.471, "shortest_edge_mm": 0.015},
                           {"id": 3, "area_mm2": 6e-4, "perimeter_mm": 0.11, "shortest_edge_mm": 0.015},
                           {"id": 4, "area_mm2": 6e-4, "perimeter_mm": 0.11, "shortest_edge_mm": 0.015}]}}
# Via barrel: 16 equal facets 19 um mean width over 0.77 mm height, must not count as a sliver body.
VIA = {"objects": {"Via16": [{"id": i, "area_mm2": 0.0155, "perimeter_mm": 1.61, "shortest_edge_mm": 0.02}
                             for i in range(16)] + [{"id": 99, "area_mm2": 0.0177, "perimeter_mm": 0.47,
                                                     "shortest_edge_mm": 0.02}]}}
PLAN_SLIVER = {"layers": {"top": {"RF6": [{"outer": [[14.793, 6.5712], [14.793, 5.8187], [14.7938, 6.5693]],
                                           "holes": []}]}}}
PLAN_GOOD = {"layers": {"top": {"RF6": [{"outer": [[0, 0], [1, 0], [1, 1], [0, 1]], "holes": []}]}}}


def swept_body_reported():
    """Return 1 only when the swept sliver is named as a body, not merely as thin faces."""
    with tempfile.TemporaryDirectory() as d:
        path, out = os.path.join(d, "in.json"), os.path.join(d, "out.json")
        json.dump(SWEPT_SLIVER, open(path, "w", encoding="utf8"))
        subprocess.run([sys.executable, "-I", SCRIPT, "--readback", path, "--out", out], capture_output=True)
        return 1 if json.load(open(out, encoding="utf8"))["sources"][0]["bodies"] else 0


def main():
    cases = [
        ("clean copper passes", run(GOOD), 0),
        ("real RF6 sliver fails", run(SLIVER), 1),
        ("plastic with 0.2 um edge fails", run(PLASTIC), 1),
        ("nickel with 0.1 um face fails", run(THIN_FACE), 1),
        ("readback form passes", run(READBACK_FORM), 0),
        ("normal pad with arc walls passes", run(PAD), 0),
        ("via barrel passes", run(VIA), 0),
        ("swept sliver reported as body", swept_body_reported(), 1),
        ("plan sliver fails", run(PLAN_SLIVER, kind="--plan"), 1),
        ("plan clean passes", run(PLAN_GOOD, kind="--plan"), 0),
    ]
    bad = [c for c in cases if c[1] != c[2]]
    for name, got, want in cases:
        print("ok " if got == want else "BAD", name, got, want)
    print(f"{len(cases) - len(bad)}/{len(cases)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
