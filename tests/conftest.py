"""Shared fixtures: a toy adapter that exercises the adapter interface.

The toy format is a TSV with columns source_id, relation_id, target_id,
and optional note. Strict mode rejects any file with a "# extra" line.
"""

from pathlib import Path

import pytest

from se_mapspec.adapters import Adapter, Discovery, InstalledAdapter
from se_mapspec.configuration import AdapterConfig, load_adapter_config
from se_mapspec.interop import (
    MappingInspection,
    MappingView,
    NativeArtifact,
    ParseAttempt,
)

DATA = Path(__file__).resolve().parent / "data"

TOY_TSV = (
    "# toy mapping set\n"
    "source_id\trelation_id\ttarget_id\tnote\n"
    "A:1\tskos:exactMatch\tB:1\tmanual\n"
    "A:2\tskos:closeMatch\tB:2\t\n"
)


def inspect_toy(
    path: Path, *, modes: tuple[str, ...], config: AdapterConfig
) -> MappingInspection:
    """Inspect a toy TSV file."""
    artifact = NativeArtifact.read(path, format=config.format)
    lines = artifact.content.decode("utf-8").splitlines()
    table = [line for line in lines if line and not line.startswith("#")]
    header, rows = table[0].split("\t"), table[1:]

    attempts: list[ParseAttempt] = []
    for mode in modes:
        if mode == "strict" and "# extra" in lines:
            attempts.append(ParseAttempt(mode, False, "extra metadata"))
            continue
        attempts.append(ParseAttempt(mode, True))
        break

    views: list[MappingView] = []
    if attempts and attempts[-1].accepted:
        for index, row in enumerate(rows):
            values = dict(zip(header, row.split("\t"), strict=False))
            views.append(
                MappingView(
                    index=index,
                    source=values["source_id"],
                    relation=values["relation_id"],
                    target=values["target_id"],
                    justification=values.get("note") or None,
                )
            )
    return MappingInspection(
        native=artifact,
        parser="toy/1",
        mappings=tuple(views),
        parse_attempts=tuple(attempts),
        projected_fields=tuple(sorted(set(header) & config.projection.keys())),
        native_row_count=len(rows),
    )


TOY = Adapter(config=load_adapter_config(DATA / "toy.toml"), inspect=inspect_toy)
TOY_INSTALLED = InstalledAdapter(
    adapter=TOY, distribution="se-adapter-toy", version="1.0.0"
)


@pytest.fixture
def toy_sample(tmp_path: Path) -> Path:
    path = tmp_path / "artifact.toy.tsv"
    path.write_text(TOY_TSV, encoding="utf-8", newline="\n")
    return path


@pytest.fixture
def toy_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the toy adapter the only installed adapter for CLI commands."""

    def discover() -> Discovery:
        return Discovery(adapters={"toy": TOY_INSTALLED})

    monkeypatch.setattr("se_mapspec.commands.inspect.discover_adapters", discover)
    monkeypatch.setattr("se_mapspec.commands.capabilities.discover_adapters", discover)


@pytest.fixture
def toy() -> Adapter:
    """Return the toy adapter."""
    return TOY
