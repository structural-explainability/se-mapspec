"""CLI command to report supported specifications and operations.

USAGE
    uv run se_mapspec capabilities

EXIT STATUS
    0  Capabilities reported.
    2  A packaged adapter configuration is invalid.

REQ: Report from the adapter registry and packaged configurations,
     not from a hand-maintained list.
REQ: Report whether each adapter's optional dependency is installed.
"""

from importlib.metadata import PackageNotFoundError, version
from typing import Final

from se_mapspec.adapters import INSPECTORS
from se_mapspec.configuration import ConfigError, adapter_ids, load_adapter_config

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
    """Print supported operations and adapters."""
    print(f"{TAG} se-mapspec {_installed('se-mapspec') or 'unknown'}")
    print(f"{TAG} Operations: {', '.join(OPERATIONS)}")
    print(f"{TAG} Planned operations: {', '.join(PLANNED_OPERATIONS)}")

    for adapter_id in adapter_ids():
        try:
            adapter = load_adapter_config(adapter_id)
        except ConfigError as exc:
            print(f"{TAG} ERROR: {exc}")
            return 2
        operations = ["inspect"] if adapter.id in INSPECTORS else []
        installed = _installed(adapter.parser_distribution)
        parser = (
            f"{adapter.parser_distribution} {installed}"
            if installed
            else f"{adapter.parser_distribution} not installed "
            f"(uv sync --extra {adapter.id})"
        )
        print(f"{TAG} Adapter: {adapter.id}")
        print(
            f"{TAG}   specification: {adapter.specification} ({adapter.specification_url})"
        )
        print(f"{TAG}   format: {adapter.format}")
        print(f"{TAG}   parser: {parser}")
        print(f"{TAG}   operations: {', '.join(operations) or 'none'}")
        for item in adapter.limitations:
            print(f"{TAG}   limitation: {item.feature} ({item.reason})")
    return 0


def _installed(distribution: str) -> str | None:
    """Return an installed distribution's version, or None."""
    try:
        return version(distribution)
    except PackageNotFoundError:
        return None
