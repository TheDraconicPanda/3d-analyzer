"""Importer for the 3MF Core model format."""

from __future__ import annotations

import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import trimesh

from clearance_analyzer.importer.models import ImportedAssembly, ImportedPart

_NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
_UNIT_TO_MM = {
    "micron": 0.001,
    "millimeter": 1.0,
    "centimeter": 10.0,
    "inch": 25.4,
    "foot": 304.8,
    "meter": 1000.0,
}


class ThreeMFImportError(ValueError):
    """Raised when a 3MF archive cannot be interpreted safely."""


def _tag(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def _matrix(value: str | None) -> np.ndarray:
    """Convert the 3MF twelve-value affine transform to a 4x4 matrix."""
    result = np.eye(4, dtype=float)
    if not value:
        return result
    try:
        values = [float(item) for item in value.split()]
    except ValueError as exc:
        raise ThreeMFImportError("A 3MF transform must contain only numeric values.") from exc
    if len(values) != 12:
        raise ThreeMFImportError("A 3MF transform must contain exactly 12 numbers.")
    if not np.isfinite(values).all():
        raise ThreeMFImportError("A 3MF transform cannot contain NaN or infinity.")
    a, b, c, d, e, f, g, h, i, j, k, translation_z = values
    result[:3, :3] = np.array([[a, d, g], [b, e, h], [c, f, i]], dtype=float)
    result[:3, 3] = [j, k, translation_z]
    return result


def _find_model(archive: zipfile.ZipFile) -> str:
    candidates = [name for name in archive.namelist() if name.lower().endswith(".model")]
    preferred = next((name for name in candidates if name.lower() == "3d/3dmodel.model"), None)
    if preferred:
        return preferred
    if len(candidates) == 1:
        return candidates[0]
    raise ThreeMFImportError("Could not identify a unique 3MF model file.")


def load_3mf(path: str | Path) -> ImportedAssembly:
    """Load mesh objects and build-item instances from a 3MF archive.

    The importer supports 3MF Core meshes, component objects, and build-item
    transforms. Materials and slicer-specific project metadata are not interpreted.
    """
    source = Path(path)
    try:
        with zipfile.ZipFile(source) as archive:
            model_name = _find_model(archive)
            root = ET.fromstring(archive.read(model_name))
    except (OSError, zipfile.BadZipFile, ET.ParseError) as exc:
        raise ThreeMFImportError(f"Unable to read 3MF file: {exc}") from exc

    model_unit = root.attrib.get("unit", "millimeter").lower()
    if model_unit not in _UNIT_TO_MM:
        raise ThreeMFImportError(f"Unsupported 3MF unit: {model_unit!r}")
    scale = _UNIT_TO_MM[model_unit]

    resources = next((child for child in root if _tag(child) == "resources"), None)
    build = next((child for child in root if _tag(child) == "build"), None)
    if resources is None or build is None:
        raise ThreeMFImportError("3MF model must contain resources and build elements.")

    objects: dict[str, ET.Element] = {}
    for element in resources:
        if _tag(element) == "object":
            object_id = element.attrib.get("id")
            if object_id:
                if object_id in objects:
                    raise ThreeMFImportError(f"Duplicate 3MF object id: {object_id}.")
                objects[object_id] = element

    resolved: dict[str, trimesh.Trimesh] = {}
    resolving: set[str] = set()

    def resolve_object(object_id: str) -> trimesh.Trimesh:
        if object_id in resolved:
            return resolved[object_id].copy()
        if object_id in resolving:
            raise ThreeMFImportError(f"Cyclic component reference involving object {object_id}.")
        element = objects.get(object_id)
        if element is None:
            raise ThreeMFImportError(f"Build references missing object {object_id}.")
        resolving.add(object_id)

        vertices: list[np.ndarray] = []
        faces: list[np.ndarray] = []
        for child in element:
            kind = _tag(child)
            if kind == "mesh":
                vertex_element = next((node for node in child if _tag(node) == "vertices"), None)
                triangle_element = next((node for node in child if _tag(node) == "triangles"), None)
                if vertex_element is None or triangle_element is None:
                    continue
                offset = sum(len(block) for block in vertices)
                block_vertices = np.array(
                    [
                        [float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"])]
                        for v in vertex_element
                    ],
                    dtype=float,
                )
                block_faces = np.array(
                    [
                        [int(t.attrib["v1"]), int(t.attrib["v2"]), int(t.attrib["v3"])]
                        for t in triangle_element
                    ],
                    dtype=np.int64,
                )
                if len(block_vertices) and len(block_faces):
                    vertices.append(block_vertices)
                    faces.append(block_faces + offset)
            elif kind == "components":
                for component in child:
                    if _tag(component) != "component":
                        continue
                    child_id = component.attrib.get("objectid")
                    if child_id is None:
                        continue
                    child_mesh = resolve_object(child_id)
                    child_mesh.apply_transform(_matrix(component.attrib.get("transform")))
                    vertices.append(np.asarray(child_mesh.vertices))
                    face_offset = sum(len(block) for block in vertices[:-1])
                    faces.append(np.asarray(child_mesh.faces) + face_offset)

        resolving.remove(object_id)
        if not vertices or not faces:
            mesh = trimesh.Trimesh()
        else:
            mesh = trimesh.Trimesh(
                vertices=np.vstack(vertices),
                faces=np.vstack(faces),
                process=False,
            )
        resolved[object_id] = mesh.copy()
        return mesh

    assembly = ImportedAssembly(source=source, file_format="3mf", units="millimeter")
    instance_counts: dict[str, int] = {}
    for build_index, item in enumerate(build):
        if _tag(item) != "item":
            continue
        object_id = item.attrib.get("objectid")
        if object_id is None:
            assembly.warnings.append(f"Build item {build_index} has no objectid and was skipped.")
            continue
        try:
            mesh = resolve_object(object_id)
        except ThreeMFImportError:
            raise
        if mesh.is_empty:
            assembly.warnings.append(f"Object {object_id} contains no supported triangle mesh.")
            continue
        mesh.apply_scale(scale)
        transform = _matrix(item.attrib.get("transform"))
        transform[:3, 3] *= scale
        count = instance_counts.get(object_id, 0)
        instance_counts[object_id] = count + 1
        object_name = objects[object_id].attrib.get("name", f"Object {object_id}")
        assembly.parts.append(
            ImportedPart(
                name=object_name,
                object_id=object_id,
                instance_index=count,
                mesh=mesh,
                transform=transform,
                build_item_index=build_index,
            )
        )

    if not assembly.parts:
        assembly.warnings.append("The 3MF build contains no importable mesh instances.")
    return assembly
