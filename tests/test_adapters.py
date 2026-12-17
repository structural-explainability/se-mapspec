"""Tests for adapter discovery and the adapter contract checks."""

from dataclasses import dataclass, replace
from pathlib import Path

import pytest

from se_mapspec.adapters import ADAPTER_API_VERSION, Adapter, discover_adapters
from se_mapspec.configuration import AdapterConfig, ConfigError, load_adapter_config
from se_mapspec.interop import MappingInspection, NativeArtifact
from se_mapspec.testing import check_adapter

DATA = Path(__file__).resolve().parent / "data"


@dataclass
class FakeDist:
    name: str
    version: str


class FakeEntryPoint:
    def __init__(
        self, name: str, loaded: object, dist: str = "se-adapter-fake"
    ) -> None:
        self.name = name
        self.value = f"{dist.replace('-', '_')}:ADAPTER"
        self.dist = FakeDist(dist, "1.2.3")
        self._loaded = loaded

    def load(self) -> object:
        if isinstance(self._loaded, Exception):
            raise self._loaded
        return self._loaded


def use_entry_points(monkeypatch: pytest.MonkeyPatch, *points: FakeEntryPoint) -> None:
    monkeypatch.setattr("se_mapspec.adapters.entry_points", lambda group: list(points))


# === ADAPTER CONFIGURATION ===


def test_load_adapter_config_from_file() -> None:
    config = load_adapter_config(DATA / "toy.toml")
    assert config.id == "toy"
    assert config.required_projection["source_id"] == "source"
    assert config.optional_projection == {"note": "justification"}


def test_load_adapter_config_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="cannot read"):
        load_adapter_config(tmp_path / "missing.toml")


def test_projection_must_target_view_fields(toy: Adapter) -> None:
    from se_mapspec.configuration import _check_projection

    bad = replace(toy.config, optional_projection={"note": "colour"})
    with pytest.raises(ConfigError, match="unknown view fields"):
        _check_projection(bad, "test")


# === DISCOVERY ===


def test_discovery_finds_adapter(monkeypatch: pytest.MonkeyPatch, toy: Adapter) -> None:
    use_entry_points(monkeypatch, FakeEntryPoint("toy", toy))
    discovery = discover_adapters()
    assert list(discovery.adapters) == ["toy"]
    installed = discovery.adapters["toy"]
    assert (installed.distribution, installed.version) == ("se-adapter-fake", "1.2.3")
    assert discovery.problems == ()


def test_discovery_with_nothing_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    use_entry_points(monkeypatch)
    assert discover_adapters().adapters == {}


@pytest.mark.parametrize(
    ("loaded", "name", "message"),
    [
        (ImportError("no module"), "toy", "failed to load"),
        ("not an adapter", "toy", "is not a se_mapspec.adapters.Adapter"),
        (None, "other", "entry point name must equal"),
    ],
)
def test_discovery_reports_broken_adapters(
    monkeypatch: pytest.MonkeyPatch,
    toy: Adapter,
    loaded: object,
    name: str,
    message: str,
) -> None:
    use_entry_points(
        monkeypatch, FakeEntryPoint(name, toy if loaded is None else loaded)
    )
    discovery = discover_adapters()
    assert discovery.adapters == {}
    assert len(discovery.problems) == 1
    assert message in discovery.problems[0]


def test_discovery_rejects_other_api_version(
    monkeypatch: pytest.MonkeyPatch, toy: Adapter
) -> None:
    future = replace(toy, api_version=ADAPTER_API_VERSION + 1)
    use_entry_points(monkeypatch, FakeEntryPoint("toy", future))
    discovery = discover_adapters()
    assert discovery.adapters == {}
    assert "adapter API" in discovery.problems[0]


def test_discovery_rejects_duplicate_ids(
    monkeypatch: pytest.MonkeyPatch, toy: Adapter
) -> None:
    use_entry_points(
        monkeypatch,
        FakeEntryPoint("toy", toy, "se-adapter-one"),
        FakeEntryPoint("toy", toy, "se-adapter-two"),
    )
    discovery = discover_adapters()
    assert discovery.adapters == {}
    assert "more than one" in discovery.problems[0]


def test_broken_adapter_does_not_hide_others(
    monkeypatch: pytest.MonkeyPatch, toy: Adapter
) -> None:
    use_entry_points(
        monkeypatch,
        FakeEntryPoint("bad", RuntimeError("boom"), "se-adapter-bad"),
        FakeEntryPoint("toy", toy),
    )
    discovery = discover_adapters()
    assert list(discovery.adapters) == ["toy"]
    assert len(discovery.problems) == 1


# === CONTRACT ===


def test_toy_adapter_meets_contract(toy: Adapter, toy_sample: Path) -> None:
    assert check_adapter(toy, toy_sample) == []


def test_contract_reports_altered_native_bytes(toy: Adapter, toy_sample: Path) -> None:
    def altered(
        path: Path, *, modes: tuple[str, ...], config: AdapterConfig
    ) -> MappingInspection:
        result = toy.inspect(path, modes=modes, config=config)
        return replace(result, native=NativeArtifact(config.format, None, b"changed"))

    problems = check_adapter(replace(toy, inspect=altered), toy_sample)
    assert "native content differs from the sample bytes" in problems
    assert "native digest is not the SHA-256 of the sample bytes" in problems


def test_contract_reports_dropped_rows(toy: Adapter, toy_sample: Path) -> None:
    def dropping(
        path: Path, *, modes: tuple[str, ...], config: AdapterConfig
    ) -> MappingInspection:
        result = toy.inspect(path, modes=modes, config=config)
        return replace(result, mappings=result.mappings[:1])

    problems = check_adapter(replace(toy, inspect=dropping), toy_sample)
    assert any("not fully accepted" in p for p in problems)


def test_contract_reports_unordered_attempts(toy: Adapter, toy_sample: Path) -> None:
    problems = check_adapter(toy, toy_sample, modes=("permissive", "strict"))
    assert problems == []
    reversed_attempts = check_adapter(
        replace(
            toy,
            inspect=lambda path, *, modes, config: toy.inspect(
                path, modes=tuple(reversed(modes)), config=config
            ),
        ),
        toy_sample,
    )
    assert any("not a prefix" in p for p in reversed_attempts)


def test_contract_rejects_non_adapter(toy_sample: Path) -> None:
    problems = check_adapter("nope", toy_sample)  # ty: ignore[invalid-argument-type]
    assert problems == ["adapter is str, not se_mapspec.adapters.Adapter"]
