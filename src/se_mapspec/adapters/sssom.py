"""Inspect native SSSOM mappings using sssom-py.

The adapter configuration (config/adapters/sssom.toml) is the single
source of truth for which native fields project to which view fields.

REQ: Delegate parsing to sssom-py; never re-implement SSSOM parsing.
REQ: Record each parse attempt's verdict and messages unchanged.
REQ: Check native field names and row counts from the native bytes,
     independently of the parser's verdict.

OBS: sssom-py 0.4.23 strict mode inverts its metadata check:
     it rejects artifacts whose metadata is entirely standard.
OBS: sssom-py 0.4.23 fills an absent mapping_justification column with
     semapv:UnspecifiedMatching and drops rows missing required values.
     Native checks make each of these visible in results.

USAGE
    from se_mapspec.adapters.sssom import inspect_sssom
    result = inspect_sssom(path, modes=("strict", "permissive"))
"""

from collections.abc import Generator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from importlib.metadata import version
from io import StringIO
import logging
from pathlib import Path
from typing import Any

from se_mapspec.configuration import AdapterConfig, load_adapter_config
from se_mapspec.interop import (
    FieldCheck,
    MappingInspection,
    MappingView,
    NativeArtifact,
    ParseAttempt,
)

__all__ = ["ADAPTER_ID", "inspect_sssom"]

ADAPTER_ID = "sssom"


def inspect_sssom(
    path: Path,
    *,
    modes: tuple[str, ...] = ("strict",),
    adapter: AdapterConfig | None = None,
    specification_version: str | None = None,
) -> MappingInspection:
    """Inspect a self-contained SSSOM TSV artifact.

    Attempts each parsing mode in order and stops at the first accepted one.
    A rejected artifact returns an inspection with no mappings, not an error.

    Args:
        path: The native SSSOM TSV file.
        modes: Parsing modes to attempt, in order ("strict", "permissive").
        adapter: Adapter configuration; defaults to the packaged sssom.toml.
        specification_version: SSSOM version the artifact claims, if known.
    """
    import sssom

    adapter = adapter or load_adapter_config(ADAPTER_ID)
    artifact = NativeArtifact.read(
        path,
        format=adapter.format,
        specification_version=specification_version,
    )
    content = artifact.content.decode("utf-8")
    native = _read_native(content)

    attempts: list[ParseAttempt] = []
    parsed = None
    for mode in modes:
        with _captured_warnings() as messages:
            try:
                parsed = sssom.parse_tsv(StringIO(content), strict=(mode == "strict"))
            except ValueError as exc:
                attempts.append(
                    ParseAttempt(mode, False, str(exc).strip(), tuple(messages))
                )
                continue
        attempts.append(ParseAttempt(mode, True, None, tuple(messages)))
        break

    # WHY: Judge required fields by the native columns, because the parser
    #      may add a column the artifact never declared.
    missing = tuple(sorted(set(adapter.required_projection) - native.columns))
    mappings: tuple[MappingView, ...] = ()
    columns: set[str] = set()
    metadata_fields: tuple[str, ...] = ()
    if parsed is not None:
        columns = set(parsed.df.columns)
        metadata_fields = tuple(sorted(parsed.metadata))
        if not missing:
            rows = parsed.df.to_dict(orient="records")
            views = (_view(i, row, adapter) for i, row in enumerate(rows))
            mappings = tuple(view for view in views if view is not None)

    return MappingInspection(
        native=artifact,
        parser=f"sssom-py/{version(adapter.parser_distribution)}",
        mappings=mappings,
        parse_attempts=tuple(attempts),
        projected_fields=tuple(sorted(columns & adapter.projection.keys())),
        unprojected_fields=tuple(sorted(columns - adapter.projection.keys())),
        metadata_fields=metadata_fields,
        missing_required_fields=missing,
        native_metadata_check=native.metadata_check,
        native_column_check=native.column_check,
        native_row_count=native.row_count,
    )


def _view(
    index: int, row: Mapping[str, Any], adapter: AdapterConfig
) -> MappingView | None:
    """Project one parsed row onto a mapping view, or None if incomplete."""
    values = {
        view_field: _text(row.get(native_field))
        for native_field, view_field in adapter.projection.items()
    }
    source, relation, target = (
        values.get("source"),
        values.get("relation"),
        values.get("target"),
    )
    if source is None or relation is None or target is None:
        return None
    return MappingView(
        index=index,
        source=source,
        relation=relation,
        target=target,
        modifier=values.get("modifier"),
        justification=values.get("justification"),
    )


def _text(value: object) -> str | None:
    """Return a non-empty string, or None for blanks and pandas missing values."""
    return value if isinstance(value, str) and value else None


# === NATIVE OBSERVATIONS ===


@dataclass(frozen=True, slots=True)
class _Native:
    """Field names and row count read directly from native SSSOM TSV text."""

    columns: set[str]
    row_count: int
    metadata_check: FieldCheck
    column_check: FieldCheck


def _read_native(content: str) -> _Native:
    """Read field names and data rows from the native text.

    WHY: Read from the native bytes, not the parsed result, because
         parsing can move, add, or drop information (for example,
         propagating mapping_provider into a column).
    """
    from sssom.constants import SSSOMSchemaView
    import yaml

    lines = content.splitlines()
    header = "\n".join(line[1:] for line in lines if line.startswith("#"))
    metadata = yaml.safe_load(header) if header.strip() else {}
    metadata_keys = set(metadata) if isinstance(metadata, dict) else set()
    table = [line for line in lines if line.strip() and not line.startswith("#")]
    columns = {name for name in table[0].split("\t") if name} if table else set()

    schema = SSSOMSchemaView()
    return _Native(
        columns=columns,
        row_count=max(len(table) - 1, 0),
        metadata_check=_sort_fields(metadata_keys, set(schema.mapping_set_slots)),
        column_check=_sort_fields(columns, set(schema.mapping_slots)),
    )


def _sort_fields(observed: set[str], standard: set[str]) -> FieldCheck:
    """Split observed names into standard and nonstandard."""
    return FieldCheck(
        standard=tuple(sorted(observed & standard)),
        nonstandard=tuple(sorted(observed - standard)),
    )


# === PARSER MESSAGES ===


class _ListHandler(logging.Handler):
    """Collect log messages in a list."""

    def __init__(self, messages: list[str]) -> None:
        """Create a handler that appends to the given list."""
        super().__init__(level=logging.WARNING)
        self.messages = messages

    def emit(self, record: logging.LogRecord) -> None:
        """Store one formatted message."""
        self.messages.append(record.getMessage())


@contextmanager
def _captured_warnings() -> Generator[list[str]]:
    """Capture parser log warnings so they are reported, not just printed.

    WHY: sssom-py reports dropped rows and unknown fields only through logging.
    """
    messages: list[str] = []
    handler = _ListHandler(messages)
    root = logging.getLogger()
    root.addHandler(handler)
    try:
        yield messages
    finally:
        root.removeHandler(handler)
