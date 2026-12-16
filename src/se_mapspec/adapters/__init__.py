"""Adapters for inspecting native mapping artifacts.

Each adapter pairs a packaged configuration file
(config/adapters/<id>.toml) with an inspection function.

REQ: Register an adapter here only when its inspection works.
REQ: Keep adapter modules importable without their optional
     dependency; import that dependency inside functions.
"""

from pathlib import Path
from typing import Protocol

from se_mapspec.adapters.sssom import inspect_sssom
from se_mapspec.configuration import AdapterConfig
from se_mapspec.interop import MappingInspection

__all__ = ["INSPECTORS", "Inspector"]


class Inspector(Protocol):
    """The call every adapter inspection function accepts."""

    def __call__(
        self,
        path: Path,
        *,
        modes: tuple[str, ...],
        adapter: AdapterConfig | None,
    ) -> MappingInspection:
        """Inspect one native artifact."""
        ...


# WHY: One entry per adapter id; capabilities reports from this table.
INSPECTORS: dict[str, Inspector] = {
    "sssom": inspect_sssom,
}
