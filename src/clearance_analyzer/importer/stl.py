"""STL mesh importer."""

from pathlib import Path

import numpy as np
import trimesh

from clearance_analyzer.importer.models import ImportedAssembly, ImportedPart


def load_stl(path: str | Path) -> ImportedAssembly:
    """Load an STL file as one mesh instance, using millimetres as the assumed unit."""
    source = Path(path)
    loaded = trimesh.load(source, force="mesh", process=False)
    if not isinstance(loaded, trimesh.Trimesh) or loaded.is_empty:
        raise ValueError(f"No triangle mesh could be loaded from {source}.")
    assembly = ImportedAssembly(
        source=source,
        file_format="stl",
        units="millimeter (assumed; STL has no unit metadata)",
        warnings=["STL does not encode units; dimensions are assumed to be millimetres."],
    )
    assembly.parts.append(
        ImportedPart(
            name=source.stem,
            object_id=None,
            instance_index=0,
            mesh=loaded,
            transform=np.eye(4),
            build_item_index=0,
        )
    )
    return assembly
