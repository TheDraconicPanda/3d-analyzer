"""Command-line entry point for the 3D Analyzer."""

import argparse
import json
from pathlib import Path

from clearance_analyzer.importer import load_model


def _inspect(path: Path) -> int:
    assembly = load_model(path)
    report = {
        "source": str(assembly.source),
        "format": assembly.file_format,
        "units": assembly.units,
        "part_count": assembly.part_count,
        "warnings": assembly.warnings,
        "parts": [
            {
                "name": part.name,
                "object_id": part.object_id,
                "instance_index": part.instance_index,
                "vertices": len(part.mesh.vertices),
                "faces": len(part.mesh.faces),
                "bounds": part.mesh.bounds.tolist(),
                "transform": part.transform.tolist(),
            }
            for part in assembly.parts
        ],
    }
    print(json.dumps(report, indent=2))
    return 0


def main() -> None:
    """Run the command-line application."""
    parser = argparse.ArgumentParser(prog="clearance-analyzer")
    commands = parser.add_subparsers(dest="command", required=True)
    inspect_parser = commands.add_parser("inspect", help="import a 3MF or STL and list its parts")
    inspect_parser.add_argument("model", type=Path, help="path to a .3mf or .stl file")
    args = parser.parse_args()
    if args.command == "inspect":
        raise SystemExit(_inspect(args.model))


if __name__ == "__main__":
    main()
