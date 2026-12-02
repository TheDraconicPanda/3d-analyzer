from clearance_analyzer import __version__


def test_package_has_development_version() -> None:
    assert __version__ == "0.1.0"


def test_package_version_is_a_string() -> None:
    assert isinstance(__version__, str)
