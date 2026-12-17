"""CLI command to inspect a native mapping artifact.

USAGE
    uv run se_mapspec inspect                       # ./inspection.toml, dry run
    uv run se_mapspec i examples/inspection.toml
    uv run se_mapspec i examples/inspection.toml --write

    Requires an installed adapter for the configured [inspection].adapter,
    for example se-adapter-sssom. List adapters: uv run se_mapspec capabilities

EXIT STATUS
    0  Inspection ran; a declared parsing mode accepted the artifact,
       and every native row produced a mapping view.
    1  Inspection ran; every mode rejected the artifact, required native
       fields were missing, or native rows produced no mapping view.
    2  Inspection could not run: missing or invalid configuration,
       missing input, or no installed adapter for the configured id.

REQ: Report the configuration path being used.
REQ: Without --write, change no files; report what would be written.
REQ: With --write, say whether a result was created or replaced.
"""

from pathlib import Path
from typing import Any, Final

from se_mapspec.adapters import discover_adapters
from se_mapspec.configuration import (
    AdapterConfig,
    ConfigError,
    load_inspection_config,
)
from se_mapspec.interop import FieldCheck, MappingInspection
from se_mapspec.results import inspection_result, write_result

__all__ = ["DEFAULT_CONFIG", "run"]

DEFAULT_CONFIG: Final[Path] = Path("inspection.toml")
PREVIEW_COUNT: Final[int] = 5

EXIT_OK: Final[int] = 0
EXIT_REJECTED: Final[int] = 1
EXIT_CANNOT_RUN: Final[int] = 2

TAG: Final[str] = "[inspect]"


def run(*, config_path: Path | None = None, write: bool = False) -> int:
    """Inspect the artifact named by an inspection configuration.

    Args:
        config_path: Inspection configuration; defaults to ./inspection.toml.
        write: Write the result file, replacing any existing result.
    """
    path = config_path or DEFAULT_CONFIG
    if not path.is_file():
        print(f"{TAG} ERROR: configuration not found: {path.resolve()}")
        print(f"{TAG} Run from a folder containing {DEFAULT_CONFIG}, or pass a path:")
        print(f"{TAG}   uv run se_mapspec inspect examples/inspection.toml")
        return EXIT_CANNOT_RUN
    print(f"{TAG} Configuration: {path}")

    try:
        config = load_inspection_config(path)
    except ConfigError as exc:
        print(f"{TAG} ERROR: {exc}")
        return EXIT_CANNOT_RUN

    discovery = discover_adapters()
    for problem in discovery.problems:
        print(f"{TAG} WARNING: {problem}")
    installed = discovery.adapters.get(config.adapter)
    if installed is None:
        names = ", ".join(discovery.adapters) or "none"
        print(f"{TAG} ERROR: no installed adapter '{config.adapter}'.")
        print(f"{TAG} Installed adapters: {names}.")
        print(f"{TAG} Install the distribution that provides it, by convention:")
        print(f"{TAG}   uv add se-adapter-{config.adapter}")
        return EXIT_CANNOT_RUN
    adapter = installed.adapter.config
    if not config.input_path.is_file():
        print(f"{TAG} ERROR: input not found: {config.input_path}")
        print(f"{TAG} [input].path is resolved relative to {path}.")
        return EXIT_CANNOT_RUN

    print(f"{TAG} Input: {config.input_path}")
    print(
        f"{TAG} Adapter: {adapter.id} ({adapter.specification}) from "
        f"{installed.distribution} {installed.version}"
    )
    try:
        inspection = installed.adapter.inspect(
            config.input_path, modes=config.modes, config=adapter
        )
    except ModuleNotFoundError as exc:
        print(f"{TAG} ERROR: {exc}")
        print(f"{TAG} Reinstall the adapter distribution: {installed.distribution}")
        return EXIT_CANNOT_RUN

    _report(inspection, adapter)
    _save(config.output_path, inspection_result(config, installed, inspection), write)
    return EXIT_OK if inspection.ok else EXIT_REJECTED


def _report(inspection: MappingInspection, adapter: AdapterConfig) -> None:
    """Print a human-readable summary of an inspection."""
    print(f"{TAG} SHA-256: {inspection.native.digest}")
    print(f"{TAG} Parser: {inspection.parser}")
    for attempt in inspection.parse_attempts:
        verdict = "accepted" if attempt.accepted else "rejected"
        print(f"{TAG} Parse {attempt.mode}: {verdict}")
        if attempt.diagnostic:
            print(f"{TAG}   diagnostic: {attempt.diagnostic}")
        for message in attempt.warnings:
            print(f"{TAG}   warning: {message}")
    _report_fields("metadata", inspection.native_metadata_check)
    _report_fields("columns", inspection.native_column_check)

    if inspection.accepted_mode is None:
        print(f"{TAG} REJECTED: no declared parsing mode accepted the artifact.")
        return
    if inspection.missing_required_fields:
        missing = ", ".join(inspection.missing_required_fields)
        print(f"{TAG} REJECTED: required {adapter.id} fields missing: {missing}")
        return
    print(f"{TAG} Accepted mode: {inspection.accepted_mode}")
    print(
        f"{TAG} Mappings: {len(inspection.mappings)}"
        f" of {inspection.native_row_count} native rows"
    )
    if inspection.rows_not_viewed:
        print(
            f"{TAG} REJECTED: {inspection.rows_not_viewed} native row(s) "
            "produced no mapping view (dropped by the parser or incomplete)."
        )
    for view in inspection.mappings[:PREVIEW_COUNT]:
        modifier = f" [{view.modifier}]" if view.modifier else ""
        print(
            f"{TAG}   {view.source} {view.relation}{modifier} {view.target}"
            f" ({view.justification})"
        )
    if inspection.unprojected_fields:
        print(f"{TAG} Not projected: {', '.join(inspection.unprojected_fields)}")


def _report_fields(label: str, check: FieldCheck | None) -> None:
    """Print the independent field check for one part of the artifact."""
    if check is None:
        return
    print(
        f"{TAG} Native {label}: {len(check.standard)} standard, "
        f"{len(check.nonstandard)} nonstandard"
    )
    if check.nonstandard:
        print(f"{TAG}   nonstandard {label}: {', '.join(check.nonstandard)}")


def _save(path: Path, data: dict[str, Any], write: bool) -> None:
    """Write the result when asked; otherwise describe what would happen."""
    exists = path.exists()
    if not write:
        action = "would replace" if exists else "would create"
        print(f"{TAG} Dry run: {action} {path}")
        print(f"{TAG} Pass --write (-w) to save the result.")
        return
    write_result(path, data)
    print(f"{TAG} {'Replaced' if exists else 'Created'}: {path}")
