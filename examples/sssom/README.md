# SSSOM Interoperability Example

## Purpose

Inspect an independently developed SSSOM mapping artifact
while preserving its native representation.

## Source

- [SSSOM Python implementation](https://mapping-commons.github.io/sssom-py/)
- [Mapping dataset repository](https://github.com/mapping-commons/mh_mapping_initiative)
- Artifact: `mappings/mp_hp_eye_impc.sssom.tsv`
- [Latest upstream file revision](https://github.com/mapping-commons/mh_mapping_initiative/commit/9cde4f389facdb3a36c9d0765f63b8224a6419ea)
- Revision date: 2025-05-22
- Artifact license: [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)
- Creator: [ORCID 0000-0002-2232-0967](https://orcid.org/0000-0002-2232-0967)
- Mapping provider: [International Mouse Phenotyping Consortium](https://www.mousephenotype.org/)

## Setup

Added SSSOM as an optional dependency in `pyproject.toml`.

Acquired the example artifact:

```powershell
Invoke-WebRequest `
  -Uri "https://raw.githubusercontent.com/mapping-commons/mh_mapping_initiative/master/mappings/mp_hp_eye_impc.sssom.tsv" `
  -OutFile "examples/sssom/mp_hp_eye_impc.sssom.tsv"
```

Computed the artifact hash:

```powershell
Get-FileHash examples/sssom/mp_hp_eye_impc.sssom.tsv -Algorithm SHA256
```

Observed SHA-256:

```text
B3BD039AD77952CA346327CC174002FAAB4F7028BB7E5FA8C67FDF7FA8444F2E
```

Examined embedded license and attribution metadata
to establish redistribution permissions and provenance:

```powershell
Select-String -Path examples/sssom/mp_hp_eye_impc.sssom.tsv -Pattern '^# (license|creator_id|mapping_provider):'
```

The native artifact declares:

| Metadata         | Value                                                                         |
| ---------------- | ----------------------------------------------------------------------------- |
| License          | [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)       |
| Creator          | [ORCID 0000-0002-2232-0967](https://orcid.org/0000-0002-2232-0967)            |
| Mapping provider | [International Mouse Phenotyping Consortium](https://www.mousephenotype.org/) |

The declared license permits redistribution of the artifact.
The original artifact is retained with its embedded attribution
and provenance metadata.

## Implementation

The SSSOM adapter uses the existing SSSOM parser
to inspect a native mapping artifact and expose
selected information through the MapSpec interface.

### Inputs

| Input                       | Location                                                      |
| --------------------------- | ------------------------------------------------------------- |
| Native artifact             | [mp_hp_eye_impc.sssom.tsv](mp_hp_eye_impc.sssom.tsv)          |
| Adapter configuration       | [sssom.toml](../../src/se_mapspec/config/adapters/sssom.toml) |
| Inspection configuration    | [inspection.toml](inspection.toml)                            |
| Adapter implementation      | [sssom.py](../../src/se_mapspec/adapters/sssom.py)            |
| Shared inspection interface | [interop.py](../../src/se_mapspec/interop.py)                 |

### Parsing Policy

The intended inspection configuration declares
which parsing modes to attempt and in what order.

Strict parsing only:

```toml
[parsing]
strict_modes = [true]
```

Permissive parsing only:

```toml
[parsing]
strict_modes = [false]
```

Strict parsing followed by permissive parsing if necessary:

```toml
[parsing]
strict_modes = [true, false]
```

The configuration-driven parsing policy is not yet
connected to the adapter implementation.

### Execute

Inspect the native artifact to evaluate whether MapSpec
can preserve the original representation and expose
mapping assertions using an existing external parser.

Run from the repository root:

```powershell
uv run --extra sssom python -c "from pathlib import Path; from se_mapspec.adapters.sssom import inspect_sssom; r = inspect_sssom(Path('examples/sssom/mp_hp_eye_impc.sssom.tsv')); print(r.native.digest); print(r.parser); print(len(r.mappings)); print(*r.mappings[:5], sep='\n')"
```

The command reports:

- Native artifact SHA-256 digest.
- Parser identity and version.
- Number of extracted mapping assertions.
- First five mapping views.

These observations support evaluation of artifact
preservation and mapping inspection capabilities.
