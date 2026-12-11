"""The core this module is built against: core's latest release, locked in uv.lock."""

import claudechestra
from packaging.specifiers import SpecifierSet
from packaging.version import Version

# The core releases this module supports. A 0.x minor bump may break modules, so
# `make upgrade-core` to 0.2 fails here until it is reviewed.
SUPPORTED_CORE = ">=0.1,<0.2"


def test_core_is_a_supported_release() -> None:
    version = Version(claudechestra.__version__)

    assert not version.is_prerelease, f"core {version} is not a release (lock points off main?)"
    assert version in SpecifierSet(SUPPORTED_CORE), f"core {version} not in {SUPPORTED_CORE}"
