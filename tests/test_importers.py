from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh

from clearance_analyzer.importer import ThreeMFImportError, load_model

MODEL_XML = """<?xml version="1.0" encoding="UTF-8"?>
<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
       unit="millimeter" xml:lang="en-US">
  <resources>
    <object id="1" type="model" name="Test tetrahedron">
      <mesh>
        <vertices>
          <vertex x="0" y="0" z="0"/>
          <vertex x="1" y="0" z="0"/>
          <vertex x="0" y="1" z="0"/>
          <vertex x="0" y="0" z="1"/>
        </vertices>
        <triangles>
          <triangle v1="0" v2="2" v3="1"/>
          <triangle v1="0" v2="1" v3="3"/>
          <triangle v1="0" v2="3" v3="2"/>
          <triangle v1="1" v2="2" v3="3"/>
        </triangles>
      </mesh>
    </object>
  </resources>
  <build>
    <item objectid="1"/>
    <item objectid="1" transform="1 0 0 0 1 0 0 0 1 10 0 0"/>
  </build>
</model>
"""


def make_3mf(path: Path, xml: str = MODEL_XML) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("3D/3dmodel.model", xml)
    return path


def test_imports_multiple_build_instances_and_preserves_transforms(tmp_path: Path) -> None:
    assembly = load_model(make_3mf(tmp_path / "assembly.3mf"))

    assert assembly.file_format == "3mf"
    assert assembly.units == "millimeter"
    assert assembly.part_count == 2
    assert assembly.parts[0].name == "Test tetrahedron"
    assert assembly.parts[0].object_id == assembly.parts[1].object_id == "1"
    assert assembly.parts[1].instance_index == 1
    assert np.allclose(assembly.parts[1].transform[:3, 3], [10, 0, 0])
    assert np.allclose(assembly.parts[1].world_mesh.bounds[0], [10, 0, 0])


def test_applies_3mf_unit_scale_to_geometry_and_translation(tmp_path: Path) -> None:
    xml = MODEL_XML.replace('unit="millimeter"', 'unit="centimeter"')
    assembly = load_model(make_3mf(tmp_path / "centimetres.3mf", xml))

    assert np.allclose(assembly.parts[0].mesh.bounds[1], [10, 10, 10])
    assert np.allclose(assembly.parts[1].transform[:3, 3], [100, 0, 0])


def test_rejects_invalid_transform(tmp_path: Path) -> None:
    xml = MODEL_XML.replace(
        'transform="1 0 0 0 1 0 0 0 1 10 0 0"',
        'transform="1 0 0"',
    )
    with pytest.raises(ThreeMFImportError, match="12 numbers"):
        load_model(make_3mf(tmp_path / "bad-transform.3mf", xml))


def test_imports_stl_and_warns_about_missing_units(tmp_path: Path) -> None:
    path = tmp_path / "cube.stl"
    trimesh.creation.box(extents=[2, 3, 4]).export(path)
    assembly = load_model(path)

    assert assembly.part_count == 1
    assert assembly.parts[0].name == "cube"
    assert "assumed" in assembly.units
    assert assembly.warnings


def test_rejects_unsupported_extension(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="supported formats"):
        load_model(tmp_path / "model.obj")


COMPONENT_MODEL_XML = """<?xml version="1.0" encoding="UTF-8"?>
<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" unit="millimeter">
  <resources>
    <object id="1" type="model" name="Child tetrahedron">
      <mesh>
        <vertices>
          <vertex x="0" y="0" z="0"/>
          <vertex x="1" y="0" z="0"/>
          <vertex x="0" y="1" z="0"/>
          <vertex x="0" y="0" z="1"/>
        </vertices>
        <triangles>
          <triangle v1="0" v2="2" v3="1"/>
          <triangle v1="0" v2="1" v3="3"/>
          <triangle v1="0" v2="3" v3="2"/>
          <triangle v1="1" v2="2" v3="3"/>
        </triangles>
      </mesh>
    </object>
    <object id="2" type="model" name="Translated assembly">
      <components>
        <component objectid="1" transform="1 0 0 0 1 0 0 0 1 5 0 0"/>
      </components>
    </object>
  </resources>
  <build>
    <item objectid="2" transform="1 0 0 0 1 0 0 0 1 10 0 0"/>
  </build>
</model>
"""


def test_resolves_component_mesh_and_composes_component_and_build_transforms(
    tmp_path: Path,
) -> None:
    assembly = load_model(make_3mf(tmp_path / "components.3mf", COMPONENT_MODEL_XML))

    assert assembly.part_count == 1
    part = assembly.parts[0]
    assert part.name == "Translated assembly"
    assert part.mesh.bounds[0, 0] == pytest.approx(5)
    assert part.world_mesh.bounds[0, 0] == pytest.approx(15)
    assert part.world_mesh.bounds[1, 0] == pytest.approx(16)


def test_rejects_cyclic_component_references(tmp_path: Path) -> None:
    xml = """<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
      <resources>
        <object id="1"><components><component objectid="2"/></components></object>
        <object id="2"><components><component objectid="1"/></components></object>
      </resources>
      <build><item objectid="1"/></build>
    </model>"""
    with pytest.raises(ThreeMFImportError, match="Cyclic component reference"):
        load_model(make_3mf(tmp_path / "cycle.3mf", xml))


def test_rejects_missing_component_object_reference(tmp_path: Path) -> None:
    xml = """<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
      <resources>
        <object id="1"><components><component objectid="99"/></components></object>
      </resources>
      <build><item objectid="1"/></build>
    </model>"""
    with pytest.raises(ThreeMFImportError, match="missing object 99"):
        load_model(make_3mf(tmp_path / "missing-component.3mf", xml))


def test_rejects_duplicate_object_ids(tmp_path: Path) -> None:
    xml = MODEL_XML.replace(
        "</resources>",
        '<object id="1" name="Duplicate"/></resources>',
    )
    with pytest.raises(ThreeMFImportError, match="Duplicate 3MF object id"):
        load_model(make_3mf(tmp_path / "duplicate-id.3mf", xml))


@pytest.mark.parametrize(
    "transform",
    [
        "1 0 0 0 1 0 0 0 1 nope 0 0",
        "1 0 0 0 1 0 0 0 1 nan 0 0",
        "1 0 0 0 1 0 0 0 1 inf 0 0",
    ],
)
def test_rejects_non_numeric_or_non_finite_transforms(
    tmp_path: Path,
    transform: str,
) -> None:
    xml = MODEL_XML.replace(
        'transform="1 0 0 0 1 0 0 0 1 10 0 0"',
        f'transform="{transform}"',
    )
    with pytest.raises(ThreeMFImportError, match="numeric|NaN or infinity"):
        load_model(make_3mf(tmp_path / "invalid-transform.3mf", xml))


def test_rejects_unsupported_3mf_units(tmp_path: Path) -> None:
    xml = MODEL_XML.replace('unit="millimeter"', 'unit="parsec"')
    with pytest.raises(ThreeMFImportError, match="Unsupported 3MF unit"):
        load_model(make_3mf(tmp_path / "unsupported-unit.3mf", xml))


def test_rejects_corrupt_3mf_archive(tmp_path: Path) -> None:
    path = tmp_path / "corrupt.3mf"
    path.write_bytes(b"not a zip archive")
    with pytest.raises(ThreeMFImportError, match="Unable to read 3MF file"):
        load_model(path)


def test_rejects_malformed_3mf_xml(tmp_path: Path) -> None:
    with pytest.raises(ThreeMFImportError, match="Unable to read 3MF file"):
        load_model(make_3mf(tmp_path / "malformed.3mf", "<model>"))
