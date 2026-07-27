#!/usr/bin/env python3
"""Run west with Windows-safe UTF-8 and NCS toolchain environment."""

from __future__ import annotations

import argparse
import os
import runpy
import shutil
import sys
from pathlib import Path


DEFAULT_WORKSPACE_ROOT = os.environ.get("NCS_WORKSPACE_ROOT")
DEFAULT_TOOLCHAIN_BIN = os.environ.get("NCS_TOOLCHAIN_BIN")
DEFAULT_MINGW_BIN = os.environ.get("NCS_MINGW_BIN")


def parse_args() -> tuple[argparse.Namespace, list[str]]:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--workspace-root", default=DEFAULT_WORKSPACE_ROOT)
    parser.add_argument("--toolchain-bin", default=DEFAULT_TOOLCHAIN_BIN)
    parser.add_argument("--mingw-bin", default=DEFAULT_MINGW_BIN)
    parser.add_argument("--check-env", action="store_true")
    parser.add_argument("--help-wrapper", action="store_true")
    args, west_args = parser.parse_known_args()
    if west_args and west_args[0] == "--":
        west_args = west_args[1:]
    return args, west_args


def configure_env(args: argparse.Namespace) -> None:
    path_prefix = os.pathsep.join([args.toolchain_bin, args.mingw_bin])
    existing_path = os.environ.get("PATH") or os.environ.get("Path") or ""
    new_path = os.pathsep.join([path_prefix, existing_path])

    os.environ["PATH"] = new_path
    os.environ["Path"] = new_path
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PYTHONIOENCODING"] = "utf-8"
    os.environ["PYTHONLEGACYWINDOWSSTDIO"] = "0"
    os.environ["GIT_CONFIG_COUNT"] = "1"
    os.environ["GIT_CONFIG_KEY_0"] = "safe.directory"
    os.environ["GIT_CONFIG_VALUE_0"] = "*"


def print_wrapper_help() -> None:
    print("Usage: python -X utf8 scripts/ncs_west_utf8.py [wrapper options] <west args>")
    print("Configure --workspace-root, --toolchain-bin, and --mingw-bin.")
    print("The NCS_WORKSPACE_ROOT, NCS_TOOLCHAIN_BIN, and NCS_MINGW_BIN environment variables are also accepted.")
    print("Use --check-env to verify CMake/west discovery.")


def require_configuration(args: argparse.Namespace) -> None:
    missing = [
        option
        for option, value in (
            ("--workspace-root or NCS_WORKSPACE_ROOT", args.workspace_root),
            ("--toolchain-bin or NCS_TOOLCHAIN_BIN", args.toolchain_bin),
            ("--mingw-bin or NCS_MINGW_BIN", args.mingw_bin),
        )
        if not value
    ]
    if missing:
        raise SystemExit("Missing NCS configuration: " + ", ".join(missing))


def main() -> None:
    args, west_args = parse_args()

    if args.help_wrapper:
        print_wrapper_help()
        return

    require_configuration(args)
    configure_env(args)

    workspace_root = Path(args.workspace_root)
    if not workspace_root.exists():
        raise SystemExit(f"NCS workspace root does not exist: {workspace_root}")

    if args.check_env:
        print(f"workspace: {workspace_root}")
        print(f"python: {sys.executable}")
        print(f"cmake: {shutil.which('cmake')}")
        print(f"west: {shutil.which('west')}")
        print(f"PATH prefix: {os.environ.get('PATH', '')[:240]}")
        return

    if not west_args:
        print_wrapper_help()
        raise SystemExit(2)

    os.chdir(workspace_root)
    sys.argv = ["west", *west_args]
    runpy.run_module("west", run_name="__main__")


if __name__ == "__main__":
    main()
