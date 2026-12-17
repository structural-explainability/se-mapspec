"""CLI command to report supported specifications and operations.

USAGE
    uv run se_mapspec capabilities

EXIT STATUS
    0  Capabilities reported, including when no adapters are installed.

REQ: Report adapters found through entry points, not a hand-maintained list.
REQ: Report each adapter's distribution, version, and parser version.
REQ: Report adapters that failed discovery, with the reason.
"""

from importlib.metadata import PackageNotFoundError, version
from typing import Final

from se_mapspec.adapters import (
    ADAPTER_API_VERSION,
    ENTRY_POINT_GROUP,
    discover_adapters,
)

__all__ = ["run"]

TAG: Final[str] = "[capabilities]"

# WHY: Implemented operations; each adapter lists which of these it supports.
OPERATIONS: Final[tuple[str, ...]] = (
    "inspect",
    "validate-schema",
    "validate-alignment",
    "check-version",
    "capabilities",
)

# WHY: Named in the CLI design; not yet implemented.
PLANNED_OPERATIONS: Final[tuple[str, ...]] = (
    "validate",
    "compare",
    "translate",
    "compose",
)


def run() -> int:
    """Print supported operations and installed adapters."""
    print(f"{TAG} se-mapspec {_installed('se-mapspec') or 'unknown'}")
    print(f"{TAG} Adapter API: {ADAPTER_API_VERSION}")
    print(f"{TAG} Operations: {', '.join(OPERATIONS)}")
    print(f"{TAG} Planned operations: {', '.join(PLANNED_OPERATIONS)}")

    discovery = discover_adapters()
    if not discovery.adapters:
        print(f"{TAG} Adapters: none installed (entry point group {ENTRY_POINT_GROUP})")
    for installed in discovery.adapters.values():
        config = installed.adapter.config
        parser = _installed(config.parser_distribution)
        print(f"{TAG} Adapter: {config.id}")
        print(f"{TAG}   distribution: {installed.distribution} {installed.version}")
        print(
            f"{TAG}   specification: {config.specification} ({config.specification_url})"
        )
        print(f"{TAG}   format: {config.format}")
        print(
            f"{TAG}   parser: {config.parser_distribution} {parser or 'not installed'}"
        )
        print(f"{TAG}   operations: inspect")
        for item in config.limitations:
            print(f"{TAG}   limitation: {item.feature} ({item.reason})")
    for problem in discovery.problems:
        print(f"{TAG} WARNING: {problem}")
    return 0


def _installed(distribution: str) -> str | None:
    """Return an installed distribution's version, or None."""
    try:
        return version(distribution)
    except PackageNotFoundError:
        return None
