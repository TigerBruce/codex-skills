"""Compare two complete EasyEDA Pro v2 JSON netlist exports. Exit 0/1/2 = same/different/error."""
import argparse
import json
import sys
from pathlib import Path


def load_netlist(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not str(data.get("version", "")).startswith("2."):
        raise ValueError(f"{path}: expected an EasyEDA Pro version 2 netlist")
    components = data.get("components")
    if not isinstance(components, dict) or not components:
        raise ValueError(f"{path}: missing or empty components map")
    for key, component in components.items():
        pins = component["pinInfoMap"]
        if not isinstance(component["props"], dict) or not isinstance(pins, dict):
            raise ValueError(f"{path}: invalid component {key}")
        for pin, info in pins.items():
            if not isinstance(info, dict) or "net" not in info:
                raise ValueError(f"{path}: missing net field for {key}.{pin}")
    return data


def differences(left, right, path, parts):
    if isinstance(left, dict) and isinstance(right, dict):
        for key in sorted(left.keys() | right.keys()):
            label = key
            if path == ("components",) and key in parts:
                label = f"{parts[key]['props'].get('Designator', '?')} [{key}]"
            location = (*path, label)
            if key not in left:
                yield f"{' / '.join(location)}: added"
            elif key not in right:
                yield f"{' / '.join(location)}: removed"
            else:
                yield from differences(left[key], right[key], location, parts)
    elif type(left) is not type(right) or left != right:
        yield f"{' / '.join(path)}: {str(left)[:100]!r} -> {str(right)[:100]!r}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        before, after = (load_netlist(path) for path in (args.before, args.after))
        if before.get("projectId") != after.get("projectId"):
            raise ValueError("Different project IDs. Export both files from the same project.")
        parts = before["components"] | after["components"]
        count = 0
        for count, change in enumerate(differences(before, after, (), parts), 1):
            if count <= 30:
                print(change)
        pins = sum(len(part["pinInfoMap"]) for part in before["components"].values())
        print(f"Baseline: {len(before['components'])} components, {pins} pins. Differences: {count}.")
        return int(count > 0)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
