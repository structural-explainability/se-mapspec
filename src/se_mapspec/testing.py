"""Contract checks that any adapter, in any repository, can run.

USAGE (in an adapter repository's tests)
    from se_mapspec.testing import check_adapter
    from se_adapter_sssom import ADAPTER

    def test_adapter_contract() -> None:
        assert check_adapter(ADAPTER, Path("examples/sample.sssom.tsv")) == []

REQ: Supply a sample the adapter fully accepts; the contract is checked
     against a successful inspection.
REQ: Return every violation found, so one run shows all problems.
REQ: Plain Python only; no test-framework dependency in se-mapspec.
"""

from hashlib import sha256
from pathlib import Path

from se_mapspec.adapters import ADAPTER_API_VERSION, Adapter
from se_mapspec.configuration import (
    PARSING_MODES,
    ConfigError,
    _check_projection,
)
from se_mapspec.interop import MappingInspection

__all__ = ["check_adapter"]


def check_adapter(
    adapter: Adapter,
    sample: Path,
    *,
    modes: tuple[str, ...] = PARSING_MODES,
) -> list[str]:
    """Check an adapter against the MapSpec adapter contract.

    Args:
        adapter: The adapter object its entry point provides.
        sample: A native artifact the adapter fully accepts.
        modes: Parsing modes to request, in order.

    Returns:
        Contract violations; an empty list means the adapter meets the contract.
    """
    problems: list[str] = []
    if not isinstance(adapter, Adapter):
        return [f"adapter is {type(adapter).__name__}, not se_mapspec.adapters.Adapter"]
    if adapter.api_version != ADAPTER_API_VERSION:
        problems.append(
            f"api_version is {adapter.api_version}; expected {ADAPTER_API_VERSION}"
        )
    try:
        _check_projection(adapter.config, f"adapter {adapter.id}")
    except ConfigError as exc:
        problems.append(str(exc))

    first = adapter.inspect(sample, modes=modes, config=adapter.config)
    if not isinstance(first, MappingInspection):
        problems.append(
            f"inspect returned {type(first).__name__}, not MappingInspection"
        )
        return problems

    problems.extend(_check_native(first, sample, adapter))
    problems.extend(_check_attempts(first, modes))
    problems.extend(_check_views(first))

    second = adapter.inspect(sample, modes=modes, config=adapter.config)
    if second != first:
        problems.append("inspecting the same sample twice gave different results")
    return problems


def _check_native(
    inspection: MappingInspection, sample: Path, adapter: Adapter
) -> list[str]:
    """Require the native artifact to be preserved byte for byte."""
    problems: list[str] = []
    content = sample.read_bytes()
    if inspection.native.content != content:
        problems.append("native content differs from the sample bytes")
    if inspection.native.digest != sha256(content).hexdigest():
        problems.append("native digest is not the SHA-256 of the sample bytes")
    if inspection.native.format != adapter.config.format:
        problems.append(
            f"native format is '{inspection.native.format}'; "
            f"configuration declares '{adapter.config.format}'"
        )
    if not inspection.parser:
        problems.append("parser identity is empty")
    return problems


def _check_attempts(inspection: MappingInspection, modes: tuple[str, ...]) -> list[str]:
    """Require attempts in the requested order, stopping at the first accepted."""
    problems: list[str] = []
    attempted = tuple(attempt.mode for attempt in inspection.parse_attempts)
    if attempted != modes[: len(attempted)] or not attempted:
        problems.append(f"attempted modes {attempted} are not a prefix of {modes}")
    accepted = [a for a in inspection.parse_attempts if a.accepted]
    if len(accepted) > 1:
        problems.append("more than one parsing attempt was accepted")
    if accepted and inspection.parse_attempts[-1] is not accepted[0]:
        problems.append("attempts continued after a mode accepted the artifact")
    return problems


def _check_views(inspection: MappingInspection) -> list[str]:
    """Require a complete, accepted inspection with one view per native row."""
    if not inspection.ok:
        return [
            (
                "sample was not fully accepted "
                f"(accepted mode {inspection.accepted_mode}, "
                f"missing {list(inspection.missing_required_fields)}, "
                f"rows not viewed {inspection.rows_not_viewed})"
            )
        ]
    problems: list[str] = []
    if inspection.native_row_count is None:
        problems.append("native_row_count was not reported")
    indexes = [view.index for view in inspection.mappings]
    if len(indexes) != len(set(indexes)):
        problems.append("mapping view indexes are not unique")
    for view in inspection.mappings:
        if not (view.source and view.relation and view.target):
            problems.append(
                f"mapping view {view.index} lacks source, relation, or target"
            )
    return problems
