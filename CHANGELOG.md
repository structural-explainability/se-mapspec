# Changelog

<!-- markdownlint-disable MD024 -->

All notable changes to this project will be documented in this file.

The format is based on **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)**
and this project adheres to **[Semantic Versioning](https://semver.org/spec/v2.0.0.html)**.

## [Unreleased]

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

- **MAJOR** - Breaking changes to artifact structure or validation semantics.
- **MINOR** - Backward-compatible additions to schema or validation rules.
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

Recommended on Windows. Keep tools updated and check Markdown (requires extra tooling).

```shell
git update-git-for-windows
uv self update
uvx pup-clean@latest
uvx pup-clean@latest --delete
npx markdownlint-cli2 --fix

uv lock --upgrade
uv sync --all-extras
uv run pytest
uv run ty check
uv run ruff check .
```

Required. Update GitHub Actions and
pin all action references to specific vx.y.z SHAs.
Then audit the resulting GitHub configuration
for security findings.
Informational/ignored and some suppressed are fine.

```shell
uvx gha-tools@latest autoupdate --pin=all -s specific --write .github/workflows
uvx zizmor@latest .github/
```

Always last. Get situated for release.
If Mac/linux, use `bash sit.sh`.

```shell
./sit.ps1
uvx cffconvert --validate
uvx --with packaging validate-pyproject pyproject.toml
```

```shell
# Check release metadata.
uv run se_mapspec check-version

# Validate the canonical schema and example.
uv run se_mapspec validate-schema --strict
uv run se_mapspec validate-alignment --path examples/alignment.toml --strict

# Remove old build artifacts.
Remove-Item -Recurse -Force dist -ErrorAction SilentlyContinue

# Build both distributions.
uv build

# Validate only Python distribution artifacts.
$artifacts = Get-ChildItem dist -File |
    Where-Object { $_.Name -match '\.(whl|tar\.gz)$' } |
    Select-Object -ExpandProperty FullName

uv run python -m twine check @artifacts

# Verify that the wheel contains the canonical schema.
uv run python -c "from pathlib import Path; from zipfile import ZipFile; wheels = list(Path('dist').glob('*.whl')); assert len(wheels) == 1, 'Expected exactly one wheel'; names = ZipFile(wheels[0]).namelist(); assert 'se_mapspec/alignment-schema.toml' in names, 'Packaged schema missing'; print('Wheel schema verified')"

# Report capabilities (expect exit 0; adapters install separately).
uv run se_mapspec capabilities
```

### Task 3. Commit, push, tag

```shell
git add -A
git commit -m "Prepare X.Y.Z"
git push -u origin main
```

Verify actions run on GitHub. After success:

```shell
git tag vX.Y.Z -m "X.Y.Z"
git push origin vX.Y.Z
```

## Only As Needed (delete a tag)

```shell
git tag -d vX.Z.Y
git push origin :refs/tags/vX.Z.Y
```

## Record Results (As Needed)

Not part of a release.
Run in the repository that holds the example,
usually an adapter repository such as se-adapter-sssom.
A recorded result names the commit that produced it, so:

- commit code before the run and
- commit the result separately afterward.

### RR 1. Commit code

```shell
git add -A
git commit -m "Describe the code change"
git status --short
```

`git status --short` must print nothing.

### RR 2. Confirm the version

```shell
uv run se_mapspec capabilities
```

The first line must show a version with no `.d` suffix,
for example `0.1.1.dev9+gc8d256140`.
The `g` part is the commit the result will name.

### RR 3. Run and write the result

```shell
uv run se_mapspec inspect examples/inspection-mp_hp_eye_impc.toml --write
```

### RR 4. Commit the result

Commit the result file together with its development record.

```shell
git add -A
git commit -m "Record SSSOM inspection result"
```

## Links

[Unreleased]: https://github.com/structural-explainability/se-mapspec/compare/v0.2.1...HEAD
[0.2.1]: https://github.com/structural-explainability/se-mapspec/releases/tag/v0.2.1
[0.2.0]: https://github.com/structural-explainability/se-mapspec/releases/tag/v0.2.0
[0.1.0]: https://github.com/structural-explainability/se-mapspec/releases/tag/v0.1.0

<!-- markdownlint-enable MD024 -->
