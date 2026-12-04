"""Load bundled reference profile metadata."""

from __future__ import annotations

import json
from importlib.resources import files
from typing import Any

_PROFILE_NAMES = {"dummy13tpu200"}


def _load_json(filename: str) -> dict[str, Any]:
    resource = files("clearance_analyzer.reference_profiles").joinpath(filename)
    try:
        data = json.loads(resource.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Unable to load reference profile resource {filename!r}.") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Reference profile resource {filename!r} must contain a JSON object.")
    return data


def load_reference_profile(name: str = "dummy13tpu200") -> dict[str, Any]:
    """Load metadata for a bundled fixed reference skeleton.

    The returned dictionary describes the reference geometry and its known
    identity/quality caveats. It does not load component meshes.
    """
    if name not in _PROFILE_NAMES:
        raise ValueError(f"Unknown reference profile {name!r}.")
    return _load_json(f"{name}.json")


def load_static_contact_baseline(name: str = "dummy13tpu200") -> dict[str, Any]:
    """Load the static component-contact diagnostic baseline for a profile."""
    if name not in _PROFILE_NAMES:
        raise ValueError(f"Unknown reference profile {name!r}.")
    return _load_json(f"{name}_static_contacts.json")
