# Changelog

<!-- markdownlint-disable MD024 -->

All notable changes to this project will be documented in this file.

The format is based on **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)**
and this project adheres to **[Semantic Versioning](https://semver.org/spec/v2.0.0.html)**.

## [Unreleased]

### Changed

- Streamlined CHANGELOG.md.

---

## [0.3.0] - 2026-12-17

### Added

- Support for Python 3.14.
- Workflow `release-pypi-versions.yml` runs the tests on Python 3.14 and 3.15.

### Changed

- README.md to be user-focused.
- Docs site name and description.
- Release procedure runs twine through `uvx`.
- Renamed the CLI executable from `se_mapspec` to `se-mapspec`.
- Alignment schema 0.2.0 permits equal source and target identifiers.
  Identifier equality alone does not establish entity identity.

### Removed

- Record Results procedure; experiments run in pilot repositories.

---

## [0.2.1] - 2026-12-17

### Added

- CONTRIBUTING.md with development setup and validation steps.
- README badges for tooling and workflow status.
- README sections: Annotations, Changelog, Contributing, Documentation.

### Changed

- README links use full URLs so they work on PyPI.
- README Python and license badges read their values from PyPI.
- CITATION.cff and pyproject.toml note that their keyword lists must match.

### Fixed

- The changelog link for 0.2.0 pointed to the v0.1.0 release.

---

## [0.2.0] - 2026-12-17

### Added

- CLI commands: `inspect` (alias `i`) and `capabilities`.
- Inspection configurations with ordered parsing modes (`strict`, `permissive`)
  and an `[output]` result path; dry run unless `--write` (`-w`).
- Deterministic JSON inspection results with input digests and tool versions.
- Native field and row checks independent of the parser verdict.
- Adapter interface (`Adapter`, `Inspector`, adapter API version 1)
  and discovery through the `se_mapspec.adapters` entry point group.
- `se_mapspec.testing.check_adapter`: contract checks any adapter can run.
- Inspection results record the adapter distribution and version
  (result version 2).
- SSSOM support lives in the separate `se-adapter-sssom` distribution.

### Changed

- Updated to Python 3.15.
- Updated with pup-up@latest.
- Updated Changelog procedures, adding a procedure for recording results.
- uv rebuilds the editable install when the commit or tags change,
  so the reported version names the current commit.

---

## [0.1.0] - 2026-09-29

### Added

- Initial structural alignment schema and mapping vocabulary.
- Typed alignment record representation.
- Alignment-record loading and structural validation.
- Schema validation.
- CLI commands: `validate-schema`, `validate-alignment`, and `check-version`.
- Canonical root-level `alignment-schema.toml`, included in package distributions.
- Alignment examples and automated tests.
- Documentation, repository scaffolding, and CI.

---

## Notes on versioning and releases

We use **SemVer**:

- **MAJOR** - Breaking changes.
- **MINOR** - Backward-compatible additions.
- **PATCH** - Fixes, documentation, and tooling.

Package versions are derived from Git tags. Tag `vX.Y.Z` to release.

The version in `alignment-schema.toml` tracks the schema contract independently
of the package version. Update it when the schema contract changes.

## Release Procedure (Required)

Follow these steps exactly when creating a new release.

### Task 1. Update release metadata (manual edits)

1.1. `alignment-schema.toml` version ONLY WHEN the schema contract changes.
1.2. CHANGELOG.md: add section, move unreleased entries, update links
1.3. `CITATION.cff` - update `version` and `date-released`
1.4. `pyproject.toml` - update build system `fallback-version`

Do not manually edit the generated `src/se_mapspec/_version.py`.

### Task 2. Set Up & Validate

NOTE: These commands will update key project support
files to those maintained by the PUP pack projects
and get the project situated for pushing or releasing.
Informational and suppressed security findings are fine.
To run steps one at a time,
see [CONTRIBUTING.md](./CONTRIBUTING.md).

```shell
# Optional - helps with frequent uvx calls.
$env:GITHUB_TOKEN = gh auth token

# Update supporting files.
uvx pup-up@latest --write

# Get project situated for pushing.
uvx pup-sit@latest

# Test the CUSTOM built package.
uv run --isolated --no-project --with (Get-Item dist/*.whl).FullName python -c "import se_mapspec; print(se_mapspec.__file__)"
```

If `pup-sit` stops, fix the problem it shows and run it again.
Optional: Check the docs (CTRL+C to quit).

```shell
uv run python -m zensical serve
```

Then run the checks for this project.

```shell
# Check release metadata.
uv run se-mapspec check-version

# Validate the canonical schema and example.
uv run se-mapspec validate-schema --strict
uv run se-mapspec validate-alignment --path examples/alignment.toml --strict

# Verify that the wheel contains the canonical schema.
uv run python -c "from pathlib import Path; from zipfile import ZipFile; wheels = list(Path('dist').glob('*.whl')); assert len(wheels) == 1, 'Expected exactly one wheel'; names = ZipFile(wheels[0]).namelist(); assert 'se_mapspec/alignment-schema.toml' in names, 'Packaged schema missing'; print('Wheel schema verified')"

# Report capabilities (expect exit 0; adapters install separately).
uv run se-mapspec capabilities
```

### Task 3. Commit, push, tag

```shell
git add -A
git commit -m "Prepare X.Y.Z"
git push -u origin main
```

Verify actions run on GitHub. After success
the following commands are the equivalent of:

```shell
# git tag vX.Y.Z -m "X.Y.Z"
# git push origin vX.Y.Z
```

```shell
uvx pup-check@latest
if ($LASTEXITCODE -ne 0) { throw "Repository validation failed" }

$version = uv run --no-sync python -c "import tomllib; print(tomllib.load(open('pyproject.toml', 'rb'))['tool']['hatch']['version']['fallback-version'])"
if ($LASTEXITCODE -ne 0 -or -not $version) { throw "Cannot read project version" }

$tag = "v$version"

git tag -a $tag -m $version
if ($LASTEXITCODE -ne 0) { throw "Tag creation failed" }

git push origin $tag
```

## Delete an Incorrect Tag (Only As Needed)

Use only to correct an erroneous tag, not to retry a failed workflow.
Do not reuse versions already published to PyPI or archived by Zenodo.
Do not delete a tag after its version is on PyPI.
Release a new version instead.

```shell
git tag -d vX.Y.Z
git push origin :refs/tags/vX.Y.Z
```

## Links

[Unreleased]: https://github.com/structural-explainability/se-mapspec/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/structural-explainability/se-mapspec/releases/tag/v0.3.0
[0.2.1]: https://github.com/structural-explainability/se-mapspec/releases/tag/v0.2.1
[0.2.0]: https://github.com/structural-explainability/se-mapspec/releases/tag/v0.2.0
[0.1.0]: https://github.com/structural-explainability/se-mapspec/releases/tag/v0.1.0

<!-- markdownlint-enable MD024 -->
