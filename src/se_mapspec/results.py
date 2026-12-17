"""Build and write operation result files.

Result files record what an operation observed, with enough
provenance to repeat it: input digests and tool versions.

REQ: Results are deterministic: the same inputs and tools give the same bytes.
     WHY: No timestamps; digests and versions identify a run.
REQ: Paths in results are relative to the configuration file's directory.
REQ: Never replace an existing result unless the caller asks to write.
"""

from dataclasses import asdict
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import platform
from typing import Any, Final

from se_mapspec.adapters import InstalledAdapter
from se_mapspec.configuration import InspectionConfig
from se_mapspec.interop import FieldCheck, MappingInspection

__all__ = ["RESULT_VERSION", "inspection_result", "write_result"]

# WHY: Version 2 records the adapter distribution and adapter API version.
RESULT_VERSION: Final[int] = 2


def inspection_result(
    config: InspectionConfig,
    installed: InstalledAdapter,
    inspection: MappingInspection,
) -> dict[str, Any]:
    """Describe one inspection run as plain JSON-ready data."""
    adapter = installed.adapter.config
    base = config.path.resolve().parent
    return {
        "result_version": RESULT_VERSION,
        "operation": "inspect",
        "outcome": "accepted" if inspection.ok else "rejected",
        "configuration": {
            "path": config.path.name,
            "sha256": sha256(config.path.read_bytes()).hexdigest(),
            "modes": list(config.modes),
        },
        "native": {
            "path": _relative(config.input_path, base),
            "format": inspection.native.format,
            "specification_version": inspection.native.specification_version,
            "sha256": inspection.native.digest,
            "size_bytes": len(inspection.native.content),
            "row_count": inspection.native_row_count,
        },
        "adapter": {
            "id": adapter.id,
            "specification": adapter.specification,
            "specification_url": adapter.specification_url,
            "distribution": installed.distribution,
            "version": installed.version,
            "api_version": installed.adapter.api_version,
            "limitations": [asdict(item) for item in adapter.limitations],
        },
        "tools": {
            "parser": inspection.parser,
            "se_mapspec": _distribution_version("se-mapspec"),
            "python": platform.python_version(),
        },
        "parsing": {
            "accepted_mode": inspection.accepted_mode,
            "attempts": [asdict(item) for item in inspection.parse_attempts],
        },
        "native_fields": {
            "metadata": _field_check(inspection.native_metadata_check),
            "columns": _field_check(inspection.native_column_check),
        },
        "projection": {
            "projected_fields": list(inspection.projected_fields),
            "unprojected_fields": list(inspection.unprojected_fields),
            "missing_required_fields": list(inspection.missing_required_fields),
            "parsed_metadata_fields": list(inspection.metadata_fields),
        },
        "mappings": {
            "count": len(inspection.mappings),
            "rows_not_viewed": inspection.rows_not_viewed,
            "items": [asdict(item) for item in inspection.mappings],
        },
    }


def write_result(path: Path, data: dict[str, Any]) -> None:
    """Write a result as JSON, creating parent folders as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"

    # REQ: encoding = "utf-8"
    # REQ: newline = "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def _field_check(check: FieldCheck | None) -> dict[str, list[str]] | None:
    """Return a field check as lists, or None when not performed."""
    if check is None:
        return None
    return {"standard": list(check.standard), "nonstandard": list(check.nonstandard)}


def _relative(path: Path, base: Path) -> str:
    """Express a path relative to base using forward slashes."""
    return path.resolve().relative_to(base, walk_up=True).as_posix()


def _distribution_version(name: str) -> str:
    """Return an installed distribution's version, or 'unknown'."""
    try:
        return version(name)
    except PackageNotFoundError:
        return "unknown"
