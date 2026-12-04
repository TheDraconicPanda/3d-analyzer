from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np
import pytest

from clearance_analyzer.importer import ThreeMFImportError, load_bambu_assembly

ROOT_MODEL = """<?xml version="1.0" encoding="UTF-8"?>
<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
       xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
       unit="millimeter">
  <resources>
    <object id="2" type="model">
      <components>
        <component p:path="/3D/Objects/child.model" objectid="1"
                   transform="1 0 0 0 1 0 0 0 1 5 0 0"/>
      </components>
    </object>
  </resources>
  <build>
    <item objectid="2" transform="2 0 0 0 2 0 0 0 2 100 0 0"/>
  </build>
</model>
"""

CHILD_MODEL = """<?xml version="1.0" encoding="UTF-8"?>
<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
       unit="millimeter">
  <resources>
    <object id="1" type="model">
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
          <triangle v1="0" v3="2" v2="3"/>
          <triangle v1="1" v2="2" v3="3"/>
        </triangles>
      </mesh>
    </object>
  </resources>
</model>
"""

MODEL_SETTINGS = """<?xml version="1.0" encoding="UTF-8"?>
<config>
  <object id="2">
    <part id="1">
      <metadata key="name" value="Left forearm"/>
    </part>
  </object>
</config>
"""


def make_bambu_project(path: Path) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("3D/3dmodel.model", ROOT_MODEL)
        archive.writestr("3D/Objects/child.model", CHILD_MODEL)
        archive.writestr("Metadata/model_settings.config", MODEL_SETTINGS)
    return path


def test_imports_external_component_and_normalizes_build_translation(
    tmp_path: Path,
) -> None:
    assembly = load_bambu_assembly(make_bambu_project(tmp_path / "bambu.3mf"), "2")

    assert assembly.part_count == 1
    part = assembly.parts[0]
    assert part.name == "Left forearm"
    assert part.object_id == "1"
    assert np.allclose(part.transform[:3, :3], np.eye(3) * 2)
    assert np.allclose(part.transform[:3, 3], [10, 0, 0])
    assert np.allclose(part.world_mesh.bounds, [[10, 0, 0], [12, 2, 2]])


def test_can_preserve_printer_bed_build_translation(tmp_path: Path) -> None:
    assembly = load_bambu_assembly(
        make_bambu_project(tmp_path / "bambu.3mf"),
        "2",
        normalize_placement=False,
    )

    assert np.allclose(assembly.parts[0].world_mesh.bounds[0], [110, 0, 0])


def test_rejects_missing_assembly_object(tmp_path: Path) -> None:
    path = make_bambu_project(tmp_path / "bambu.3mf")
    with pytest.raises(ThreeMFImportError, match="Assembly object"):
        load_bambu_assembly(path, "999")
