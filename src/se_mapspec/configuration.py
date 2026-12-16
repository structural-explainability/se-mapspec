"""Load and check operation and adapter configuration files.

Operation configurations (for example inspection.toml) describe one run:
which adapter, which native artifact, which parsing modes, where results go.
Adapter configurations (src/se_mapspec/config/adapters/*.toml) describe
one specification: its identity, parser, projection rules, and limitations.

REQ: Resolve paths inside an operation configuration relative to that file.
REQ: Report every configuration problem with the file and key involved.
REQ: Adapter configurations are package data and travel with the wheel.

USAGE
    from se_mapspec.configuration import load_inspection_config
    config = load_inspection_config(Path("examples/sssom/inspection.toml"))
"""

from collections.abc import Mapping
from dataclasses import dataclass, fields
from importlib.resources import files
from pathlib import Path
import tomllib
from typing import Any, Final

from se_mapspec.interop import MappingView

__all__ = [
    "PARSING_MODES",
    "AdapterConfig",
    "ConfigError",
    "InspectionConfig",
    "Limitation",
    "adapter_ids",
    "load_adapter_config",
    "load_inspection_config",
]

# === CONSTANTS ===

SUPPORTED_CONFIG_VERSION: Final[int] = 1

# WHY: Explicit names for parsing modes; the order in a configuration
#      is the order in which modes are attempted.
PARSING_MODES: Final[tuple[str, ...]] = ("strict", "permissive")

# WHY: Every mapping view needs these; adapters may project more.
REQUIRED_VIEW_FIELDS: Final[frozenset[str]] = frozenset(
    {"source", "relation", "target"}
)

PACKAGE_NAME: Final[str] = "se_mapspec"
ADAPTER_CONFIG_DIR: Final[str] = "config/adapters"


class ConfigError(Exception):
    """A configuration file is missing, unreadable, or inconsistent."""


# === ADAPTER CONFIGURATION ===


@dataclass(frozen=True, slots=True)
class Limitation:
    """A declared, known limitation of an adapter."""

    feature: str
    reason: str


@dataclass(frozen=True, slots=True)
class AdapterConfig:
    """Specification-specific settings for one adapter."""

    id: str
    specification: str
    specification_url: str
    format: str
    parser_distribution: str
    required_projection: Mapping[str, str]
    optional_projection: Mapping[str, str]
    limitations: tuple[Limitation, ...]

    @property
    def projection(self) -> dict[str, str]:
        """Return all native-field to view-field projections."""
        return {**self.required_projection, **self.optional_projection}


def adapter_ids() -> tuple[str, ...]:
    """List adapters that have a packaged configuration file."""
    directory = files(PACKAGE_NAME).joinpath(ADAPTER_CONFIG_DIR)
    return tuple(
        sorted(
            entry.name.removesuffix(".toml")
            for entry in directory.iterdir()
            if entry.name.endswith(".toml")
        )
    )


def load_adapter_config(adapter_id: str) -> AdapterConfig:
    """Load and check the packaged configuration for one adapter."""
    if adapter_id not in adapter_ids():
        known = ", ".join(adapter_ids()) or "none"
        raise ConfigError(f"Unknown adapter '{adapter_id}'. Known adapters: {known}.")
    resource = files(PACKAGE_NAME).joinpath(ADAPTER_CONFIG_DIR, f"{adapter_id}.toml")
    label = f"adapter configuration {adapter_id}.toml"
    try:
        data = tomllib.loads(resource.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"{label}: {exc}") from exc

    _check_config_version(data, label)
    adapter = _table(data, "adapter", label)
    parser = _table(data, "parser", label)
    projection = _table(data, "projection", label)
    required = _string_map(projection, "required", f"{label} [projection]")
    optional = _string_map(projection, "optional", f"{label} [projection]", default={})

    config = AdapterConfig(
        id=_string(adapter, "id", f"{label} [adapter]"),
        specification=_string(adapter, "specification", f"{label} [adapter]"),
        specification_url=_string(adapter, "specification_url", f"{label} [adapter]"),
        format=_string(adapter, "format", f"{label} [adapter]"),
        parser_distribution=_string(parser, "distribution", f"{label} [parser]"),
        required_projection=required,
        optional_projection=optional,
        limitations=_limitations(data, label),
    )
    if config.id != adapter_id:
        raise ConfigError(
            f"{label}: [adapter].id is '{config.id}', expected '{adapter_id}'."
        )
    _check_projection(config, label)
    return config


def _check_projection(config: AdapterConfig, label: str) -> None:
    """Require projection targets to be real, distinct mapping view fields."""
    view_fields = {item.name for item in fields(MappingView)} - {"index"}
    both = set(config.required_projection) & set(config.optional_projection)
    if both:
        raise ConfigError(
            f"{label}: native fields listed as both required and optional: {sorted(both)}."
        )
    targets = list(config.projection.values())
    unknown = sorted(set(targets) - view_fields)
    if unknown:
        raise ConfigError(
            f"{label}: unknown view fields {unknown}; allowed: {sorted(view_fields)}."
        )
    if len(targets) != len(set(targets)):
        raise ConfigError(f"{label}: each view field may be projected only once.")
    missing = sorted(REQUIRED_VIEW_FIELDS - set(config.required_projection.values()))
    if missing:
        raise ConfigError(
            f"{label}: [projection.required] must provide view fields {missing}."
        )


def _limitations(data: Mapping[str, Any], label: str) -> tuple[Limitation, ...]:
    """Read the optional [[limitations]] array of tables."""
    items = data.get("limitations", [])
    if not isinstance(items, list):
        raise ConfigError(f"{label}: [[limitations]] must be an array of tables.")
    return tuple(
        Limitation(
            feature=_string(item, "feature", f"{label} [[limitations]]"),
            reason=_string(item, "reason", f"{label} [[limitations]]"),
        )
        for item in items
    )


# === INSPECTION CONFIGURATION ===


@dataclass(frozen=True, slots=True)
class InspectionConfig:
    """One inspection run, with all paths resolved."""

    path: Path
    adapter: str
    input_path: Path
    modes: tuple[str, ...]
    output_path: Path


def load_inspection_config(path: Path) -> InspectionConfig:
    """Load and check an inspection configuration file.

    Args:
        path: The inspection configuration file.
    """
    label = str(path)
    try:
        with path.open("rb") as stream:
            data = tomllib.load(stream)
    except OSError as exc:
        raise ConfigError(f"{label}: cannot read file: {exc}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"{label}: {exc}") from exc

    _check_config_version(data, label)
    base = path.resolve().parent
    inspection = _table(data, "inspection", label)
    source = _table(data, "input", label)
    parsing = _table(data, "parsing", label)
    output = _table(data, "output", label)
    return InspectionConfig(
        path=path,
        adapter=_string(inspection, "adapter", f"{label} [inspection]"),
        input_path=base / _string(source, "path", f"{label} [input]"),
        modes=_modes(parsing, f"{label} [parsing]"),
        output_path=base / _string(output, "path", f"{label} [output]"),
    )


def _modes(table: Mapping[str, Any], label: str) -> tuple[str, ...]:
    """Read a non-empty, duplicate-free list of known parsing modes."""
    allowed = ", ".join(f'"{mode}"' for mode in PARSING_MODES)
    value = table.get("modes")
    if (
        not isinstance(value, list)
        or not value
        or any(item not in PARSING_MODES for item in value)
        or len(value) != len(set(value))
    ):
        raise ConfigError(
            f"{label}: modes must be a non-empty list of distinct values from {allowed}; "
            f"found {value!r}."
        )
    return tuple(value)


# === SHARED HELPERS ===


def _check_config_version(data: Mapping[str, Any], label: str) -> None:
    """Require the configuration format version this code understands."""
    version = data.get("config_version")
    if version != SUPPORTED_CONFIG_VERSION:
        raise ConfigError(
            f"{label}: config_version must be {SUPPORTED_CONFIG_VERSION}; found {version!r}."
        )


def _table(data: Mapping[str, Any], key: str, label: str) -> Mapping[str, Any]:
    """Return a required TOML table."""
    value = data.get(key)
    if not isinstance(value, dict):
        raise ConfigError(f"{label}: missing required table [{key}].")
    return value


def _string(data: Mapping[str, Any], key: str, label: str) -> str:
    """Return a required non-empty string value."""
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{label}: '{key}' must be a non-empty string.")
    return value


def _string_map(
    data: Mapping[str, Any],
    key: str,
    label: str,
    default: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Return a table whose values are all strings."""
    value = data.get(key)
    if value is None and default is not None:
        return dict(default)
    if not isinstance(value, dict) or not all(
        isinstance(item, str) for item in value.values()
    ):
        raise ConfigError(f"{label}: [{key}] must be a table of string values.")
    return dict(value)
