"""Adapter interface and discovery for native mapping specifications.

An adapter connects one external mapping specification (for example SSSOM)
to the MapSpec interfaces. Adapters live in their own distributions
(by convention se-adapter-<id>) and are found through Python entry points,
so se-mapspec never imports or depends on any specific adapter.

REQ: Each adapter distribution declares exactly one entry point per adapter:

         [project.entry-points."se_mapspec.adapters"]
         sssom = "se_adapter_sssom:ADAPTER"

     The entry point name must equal the adapter id,
     and the object must be an Adapter instance.
REQ: An adapter declares the ADAPTER_API_VERSION it was built for.
     Discovery skips adapters built for a different version.
REQ: A broken adapter is reported, never allowed to stop other adapters
     or the CLI from working.
REQ: Prove an adapter meets the contract with se_mapspec.testing.check_adapter.

USAGE
    from se_mapspec.adapters import discover_adapters
    discovery = discover_adapters()
    installed = discovery.adapters["sssom"]
    result = installed.adapter.inspect(path, modes=("strict",), config=installed.adapter.config)
"""

from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import EntryPoint, entry_points
from pathlib import Path
from typing import Final, Protocol

from se_mapspec.configuration import AdapterConfig
from se_mapspec.interop import MappingInspection

__all__ = [
    "ADAPTER_API_VERSION",
    "ENTRY_POINT_GROUP",
    "Adapter",
    "Discovery",
    "Inspector",
    "InstalledAdapter",
    "discover_adapters",
]

# WHY: Increase when the Adapter or Inspector interface changes incompatibly.
ADAPTER_API_VERSION: Final[int] = 1

ENTRY_POINT_GROUP: Final[str] = "se_mapspec.adapters"


class Inspector(Protocol):
    """The call every adapter inspection function accepts."""

    def __call__(
        self,
        path: Path,
        *,
        modes: tuple[str, ...],
        config: AdapterConfig,
    ) -> MappingInspection:
        """Inspect one native artifact.

        Args:
            path: The native artifact.
            modes: Parsing modes to attempt, in order.
            config: The adapter's own configuration.
        """
        ...


@dataclass(frozen=True, slots=True)
class Adapter:
    """What an adapter distribution provides through its entry point."""

    config: AdapterConfig
    inspect: Inspector
    api_version: int = ADAPTER_API_VERSION

    @property
    def id(self) -> str:
        """Return the adapter id declared in its configuration."""
        return self.config.id


@dataclass(frozen=True, slots=True)
class InstalledAdapter:
    """An adapter together with the distribution that installed it."""

    adapter: Adapter
    distribution: str
    version: str


@dataclass(frozen=True, slots=True)
class Discovery:
    """Adapters found through entry points, and problems found on the way."""

    adapters: Mapping[str, InstalledAdapter]
    problems: tuple[str, ...] = ()


def discover_adapters() -> Discovery:
    """Find installed adapters through the se_mapspec.adapters entry points."""
    found: dict[str, InstalledAdapter] = {}
    problems: list[str] = []
    duplicates: set[str] = set()

    for entry in entry_points(group=ENTRY_POINT_GROUP):
        installed = _load(entry, problems)
        if installed is None:
            continue
        if installed.adapter.id in found:
            duplicates.add(installed.adapter.id)
            continue
        found[installed.adapter.id] = installed

    for adapter_id in sorted(duplicates):
        # WHY: Two distributions claiming one id is ambiguous; use neither.
        del found[adapter_id]
        problems.append(
            f"adapter '{adapter_id}' is provided by more than one installed "
            "distribution; uninstall all but one"
        )
    return Discovery(adapters=dict(sorted(found.items())), problems=tuple(problems))


def _load(entry: EntryPoint, problems: list[str]) -> InstalledAdapter | None:
    """Load and check one entry point, recording any problem."""
    distribution = entry.dist.name if entry.dist else "unknown"
    version = entry.dist.version if entry.dist else "unknown"
    where = f"entry point '{entry.name}' ({entry.value}) from {distribution}"
    try:
        loaded = entry.load()
    # WHY: Adapters are third-party code; any import failure must be
    #      reported without stopping discovery of the other adapters.
    except Exception as exc:  # noqa: BLE001
        problems.append(f"{where} failed to load: {type(exc).__name__}: {exc}")
        return None
    if not isinstance(loaded, Adapter):
        problems.append(f"{where} is not a se_mapspec.adapters.Adapter")
        return None
    if loaded.api_version != ADAPTER_API_VERSION:
        problems.append(
            f"{where} targets adapter API {loaded.api_version}; "
            f"this se-mapspec supports {ADAPTER_API_VERSION}"
        )
        return None
    if entry.name != loaded.id:
        problems.append(
            f"{where} declares adapter id '{loaded.id}'; "
            "the entry point name must equal the adapter id"
        )
        return None
    return InstalledAdapter(adapter=loaded, distribution=distribution, version=version)
