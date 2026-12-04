"""Importer for Bambu Studio assembly objects with external 3MF components."""

from __future__ import annotations

import posixpath
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import trimesh

from clearance_analyzer.importer.models import ImportedAssembly, ImportedPart
from clearance_analyzer.importer.three_mf import (
    ThreeMFImportError,
    _UNIT_TO_MM,
    _matrix,
)

_CORE_NS = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
_PROD_NS = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
_NS = {"m": _CORE_NS}


def _tag(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def _model_unit(root: ET.Element) -> float:
    unit = root.attrib.get("unit", "millimeter").lower()
    if unit not in _UNIT_TO_MM:
        raise ThreeMFImportError(f"Unsupported 3MF unit: {unit!r}")
    return _UNIT_TO_MM[unit]


def _archive_model_path(path: str, current_model: str) -> str:
    """Resolve a 3MF component path safely inside the archive."""
    candidate = path or current_model
    normalized = posixpath.normpath(candidate.lstrip("/"))
    if normalized in {"", "."} or normalized == ".." or normalized.startswith("../"):
        raise ThreeMFImportError(f"Invalid external 3MF component path: {path!r}")
    return normalized


def _mesh_from_object(element: ET.Element, unit_scale: float) -> trimesh.Trimesh:
    mesh_element = element.find("m:mesh", _NS)
    if mesh_element is None:
        raise ThreeMFImportError(
            f"Component object {element.attrib.get('id', '?')} has no triangle mesh."
        )
    vertices_element = mesh_element.find("m:vertices", _NS)
    triangles_element = mesh_element.find("m:triangles", _NS)
    if vertices_element is None or triangles_element is None:
        raise ThreeMFImportError("A 3MF component mesh is missing vertices or triangles.")

    vertices = np.asarray(
        [
            [float(vertex.attrib[key]) for key in ("x", "y", "z")]
            for vertex in vertices_element
        ],
        dtype=float,
    )
    faces = np.asarray(
        [
            [int(triangle.attrib[key]) for key in ("v1", "v2", "v3")]
            for triangle in triangles_element
        ],
        dtype=np.int64,
    )
    if not len(vertices) or not len(faces):
        raise ThreeMFImportError("A 3MF component mesh contains no triangles.")
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
    mesh.apply_scale(unit_scale)
    return mesh


def _part_names(archive: zipfile.ZipFile, object_id: str) -> dict[str, str]:
    """Read Bambu Studio's per-component labels when model_settings is present."""
    try:
        root = ET.fromstring(archive.read("Metadata/model_settings.config"))
    except (KeyError, ET.ParseError):
        return {}
    parent = root.find(f"./object[@id='{object_id}']")
    if parent is None:
        return {}
    names: dict[str, str] = {}
    for part in parent.findall("part"):
        part_id = part.attrib.get("id")
        name = next(
            (
                metadata.attrib.get("value")
                for metadata in part.findall("metadata")
                if metadata.attrib.get("key") == "name"
            ),
            None,
        )
        if part_id and name:
            names[part_id] = name
    return names


def load_bambu_assembly(
    path: str | Path,
    object_id: str,
    *,
    normalize_placement: bool = True,
) -> ImportedAssembly:
    """Import the direct components of one Bambu Studio 3MF assembly object.

    Unlike :func:`load_3mf`, this preserves the assembly's component meshes as
    separate parts and resolves Production Extension component paths. By default,
    the build item's printer-bed translation is removed while its scale and
    orientation are retained.
    """
    source = Path(path)
    try:
        archive_context = zipfile.ZipFile(source)
    except (OSError, zipfile.BadZipFile) as exc:
        raise ThreeMFImportError(f"Unable to read 3MF file: {exc}") from exc

    with archive_context as archive:
        model_path = "3D/3dmodel.model"
        try:
            root = ET.fromstring(archive.read(model_path))
        except (KeyError, ET.ParseError) as exc:
            raise ThreeMFImportError("Bambu 3MF is missing its main model file.") from exc

        root_scale = _model_unit(root)
        resources = root.find("m:resources", _NS)
        build = root.find("m:build", _NS)
        if resources is None or build is None:
            raise ThreeMFImportError("3MF model must contain resources and build elements.")

        objects = {
            element.attrib["id"]: element
            for element in resources.findall("m:object", _NS)
            if "id" in element.attrib
        }
        assembly_object = objects.get(str(object_id))
        if assembly_object is None:
            raise ThreeMFImportError(f"Assembly object {object_id!r} was not found.")
        components = assembly_object.find("m:components", _NS)
        if components is None:
            raise ThreeMFImportError(f"Object {object_id!r} is not a component assembly.")

        build_items = [
            (index, item)
            for index, item in enumerate(build.findall("m:item", _NS))
            if item.attrib.get("objectid") == str(object_id)
        ]
        if not build_items:
            raise ThreeMFImportError(
                f"Assembly object {object_id!r} is not placed in the 3MF build."
            )
        if len(build_items) > 1:
            raise ThreeMFImportError(
                f"Assembly object {object_id!r} has multiple build instances; "
                "selecting a single instance is not yet supported."
            )

        build_index, build_item = build_items[0]
        build_transform = _matrix(build_item.attrib.get("transform"))
        build_transform[:3, 3] *= root_scale
        if normalize_placement:
            build_transform[:3, 3] = 0.0

        names = _part_names(archive, str(object_id))
        assembly = ImportedAssembly(
            source=source,
            file_format="3mf",
            units="millimeter",
        )
        cache: dict[str, tuple[ET.Element, float]] = {}

        def read_external_model(model_name: str) -> tuple[ET.Element, float]:
            normalized = _archive_model_path(model_name, model_path)
            if normalized not in cache:
                try:
                    external_root = ET.fromstring(archive.read(normalized))
                except (KeyError, ET.ParseError) as exc:
                    raise ThreeMFImportError(
                        f"Unable to read external 3MF component model {normalized!r}."
                    ) from exc
                cache[normalized] = (external_root, _model_unit(external_root))
            return cache[normalized]

        for component_index, component in enumerate(components.findall("m:component", _NS)):
            child_id = component.attrib.get("objectid")
            if child_id is None:
                raise ThreeMFImportError("An assembly component has no objectid.")
            component_path = component.attrib.get(f"{{{_PROD_NS}}}path")
            child_model_path = _archive_model_path(component_path or model_path, model_path)
            child_root, child_scale = read_external_model(child_model_path)
            child_resources = child_root.find("m:resources", _NS)
            if child_resources is None:
                raise ThreeMFImportError(
                    f"External component model {child_model_path!r} has no resources."
                )
            child_object = next(
                (
                    item
                    for item in child_resources.findall("m:object", _NS)
                    if item.attrib.get("id") == child_id
                ),
                None,
            )
            if child_object is None:
                raise ThreeMFImportError(
                    f"External component object {child_id!r} was not found in "
                    f"{child_model_path!r}."
                )

            mesh = _mesh_from_object(child_object, child_scale)
            component_transform = _matrix(component.attrib.get("transform"))
            component_transform[:3, 3] *= root_scale
            transform = build_transform @ component_transform
            component_name = names.get(child_id) or child_object.attrib.get(
                "name", f"Component {child_id}"
            )
            assembly.parts.append(
                ImportedPart(
                    name=component_name,
                    object_id=child_id,
                    instance_index=component_index,
                    mesh=mesh,
                    transform=transform,
                    build_item_index=build_index,
                )
            )

        if not assembly.parts:
            assembly.warnings.append(
                f"Assembly object {object_id!r} contains no direct components."
            )
        if any(name.startswith("实体") for name in names.values()):
            assembly.warnings.append(
                "Bambu Studio source labels are generic entity names; "
                "anatomical component labels have not been inferred."
            )
        return assembly
