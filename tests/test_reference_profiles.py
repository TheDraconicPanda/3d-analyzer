from __future__ import annotations

import pytest

from clearance_analyzer.reference_profiles import (
    load_reference_profile,
    load_static_contact_baseline,
)


def test_loads_dummy13tpu200_reference_profile() -> None:
    profile = load_reference_profile()

    assert profile["immutable_reference"] is True
    assert profile["component_count"] == 43
    assert profile["units"] == "mm"
    assert profile["regions"]["arm_assemblies"]


def test_loads_dummy13tpu200_static_contact_baseline() -> None:
    baseline = load_static_contact_baseline()

    assert baseline["summary"]["surface_intersection_pairs"] == 52
    assert baseline["summary"]["aabb_overlap_pairs"] == 54
    assert baseline["summary"]["exact_coincident_duplicate_pairs"] == [[5, 13]]


@pytest.mark.parametrize("loader", [load_reference_profile, load_static_contact_baseline])
def test_rejects_unknown_reference_profile(loader) -> None:
    with pytest.raises(ValueError, match="Unknown reference profile"):
        loader("not-a-profile")
