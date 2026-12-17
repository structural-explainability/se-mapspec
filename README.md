# se-mapspec

<!--
REQ: This README is shown on PyPI; use full URLs, never relative links.
REQ: Python and license badges read from PyPI (shields.io pypi/pyversions, pypi/l).
REQ: Badge only workflows with their own triggers; a workflow that runs
     only through workflow_call shows "no status".
-->

[![PyPI](https://img.shields.io/pypi/v/se-mapspec?logo=pypi&label=pypi)](https://pypi.org/project/se-mapspec/)
[![Docs Site](https://img.shields.io/badge/docs-site-blue?logo=github)](https://structural-explainability.github.io/se-mapspec/)
[![Repo](https://img.shields.io/badge/repo-GitHub-black?logo=github)](https://github.com/structural-explainability/se-mapspec)
[![Python versions](https://img.shields.io/pypi/pyversions/se-mapspec?logo=python)](https://github.com/structural-explainability/se-mapspec/blob/main/pyproject.toml)
[![uv managed](https://img.shields.io/badge/uv-managed-DE5FE9)](https://docs.astral.sh/uv/)
[![ty type checked](https://img.shields.io/badge/ty-type_checked-2F80ED)](https://docs.astral.sh/ty/)
[![Zensical docs](https://img.shields.io/badge/Zensical-docs-purple)](https://zensical.org/)
[![License](https://img.shields.io/pypi/l/se-mapspec?color=yellow)](https://github.com/structural-explainability/se-mapspec/blob/main/LICENSE)

[![CI](https://github.com/structural-explainability/se-mapspec/actions/workflows/ci-python-zensical.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-mapspec/actions/workflows/ci-python-zensical.yml)
[![Docs-Deploy](https://github.com/structural-explainability/se-mapspec/actions/workflows/deploy-zensical.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-mapspec/actions/workflows/deploy-zensical.yml)
[![Release](https://github.com/structural-explainability/se-mapspec/actions/workflows/release-pypi.yml/badge.svg)](https://github.com/structural-explainability/se-mapspec/actions/workflows/release-pypi.yml)
[![Links](https://github.com/structural-explainability/se-mapspec/actions/workflows/links.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-mapspec/actions/workflows/links.yml)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-brightgreen.svg)](https://github.com/structural-explainability/se-mapspec/security)

> Structural Explainability MapSpec:
> mapping vocabulary and structural correspondence rules for the SE ecosystem.

## Context

- se-constitution defines rules
- se-kernel defines primitives those rules depend on
- se-admin enforces rules across repositories
- se-mapspec defines how structures correspond across systems

## Owns

- mapping vocabulary
- mapping relation patterns
- constraints for expressing mappings between artifacts

## Includes

### mapping primitives

- source-target relationships
- correspondence identifiers

### mapping structure

- how mappings are declared
- how elements align across systems

### mapping constraints

- allowed mapping forms
- structural consistency requirements

### reference patterns

- stable references between mapped elements

## Elsewhere

- se-mapping-\*
- se-adapter-\*

Other projects will provide:

- adapters
- runtime transformations
- runtime connectors
- data processing logic
- domain semantics

## Development

### Clone and Open in VS Code

```shell
git clone https://github.com/structural-explainability/se-mapspec

cd se-mapspec
code .
```

### Set Up the Project

```shell
uv sync

# List commands (prints help).
uv run python -m se_mapspec

# List supported specifications and adapters.
uv run se_mapspec capabilities

# Inspection needs an adapter, for example:
# https://github.com/structural-explainability/se-adapter-sssom
```

## Annotations

[.annotations/annotations.md](https://github.com/structural-explainability/se-mapspec/blob/main/.annotations/annotations.md)

## Changelog

[CHANGELOG.md](https://github.com/structural-explainability/se-mapspec/blob/main/CHANGELOG.md)

## Citation

[CITATION.cff](https://github.com/structural-explainability/se-mapspec/blob/main/CITATION.cff)

## Contributing

See [CONTRIBUTING.md](https://github.com/structural-explainability/se-mapspec/blob/main/CONTRIBUTING.md)
for development setup, validation, and contribution instructions.

## Documentation

- [Documentation](https://structural-explainability.github.io/se-mapspec/)

## License

[MIT](https://github.com/structural-explainability/se-mapspec/blob/main/LICENSE)

## Manifest

[SE_MANIFEST.toml](https://github.com/structural-explainability/se-mapspec/blob/main/SE_MANIFEST.toml)
