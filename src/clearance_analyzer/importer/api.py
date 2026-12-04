"""Public model-import API."""

from pathlib import Path

from clearance_analyzer.importer.bambu import load_bambu_assembly
from clearance_analyzer.importer.models import ImportedAssembly, ImportedPart
from clearance_analyzer.importer.stl import load_stl
from clearance_analyzer.importer.three_mf import ThreeMFImportError, load_3mf


def load_model(path: str | Path) -> ImportedAssembly:
    """Import a supported 3MF or STL model based on its file extension."""
    source = Path(path)
    suffix = source.suffix.lower()
    if suffix == ".3mf":
        return load_3mf(source)
    if suffix == ".stl":
        return load_stl(source)
    raise ValueError(f"Unsupported model format {suffix!r}; supported formats are .3mf and .stl.")


__all__ = [
    "ImportedAssembly",
    "ImportedPart",
    "ThreeMFImportError",
    "load_3mf",
    "load_bambu_assembly",
    "load_model",
    "load_stl",
]
