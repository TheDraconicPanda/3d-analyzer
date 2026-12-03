"""Shared data structures returned by model importers."""

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh


@dataclass(slots=True)
class ImportedPart:
    """One placed instance of a mesh object in an imported assembly."""

    name: str
    object_id: str | None
    instance_index: int
    mesh: trimesh.Trimesh
    transform: np.ndarray
    build_item_index: int | None = None

    @property
    def world_mesh(self) -> trimesh.Trimesh:
        """Return a copy of this part's mesh positioned in assembly coordinates."""
        mesh = self.mesh.copy()
        mesh.apply_transform(self.transform)
        return mesh


@dataclass(slots=True)
class ImportedAssembly:
    """A collection of placed mesh instances and importer diagnostics."""

    source: Path
    file_format: str
    units: str
    parts: list[ImportedPart] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def part_count(self) -> int:
        """Number of placed mesh instances, not unique source objects."""
        return len(self.parts)
