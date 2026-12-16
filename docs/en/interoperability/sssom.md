# SSSOM Interoperability

## Purpose

Enable MapSpec to inspect and eventually exchange mappings
represented using the Simple Standard for Sharing
Ontological Mappings (SSSOM).

Reuse existing SSSOM mechanisms rather than develop
an independent parser.

## Primary Sources

- [SSSOM specification](https://mapping-commons.github.io/sssom/)
- [SSSOM repository](https://github.com/mapping-commons/sssom)
- [SSSOM Python implementation](https://mapping-commons.github.io/sssom-py/)
- [SSSOM research paper](https://doi.org/10.1093/database/baac035)

## Architectural Role

SSSOM provides established mechanisms for:

- Binary mapping assertions.
- Correspondence predicates.
- Mapping justification.
- Mapping metadata and provenance.
- Mapping-set interchange.
- Structural validation.

MapSpec retains native SSSOM artifacts
and exposes selected mapping information.

SSSOM is not presumed to provide a universal representation
for structured mathematical correspondence,
constructive witnesses, evidence dependencies,
or preservation judgments.

## Implementation

| Component           | Responsibility                                                |
| ------------------- | ------------------------------------------------------------- |
| `NativeArtifact`    | Preserve original bytes and compute digest                    |
| `MappingView`       | Expose selected binary mapping information                    |
| `MappingInspection` | Associate native artifacts, parser, mappings, and limitations |
| `inspect_sssom`     | Delegate SSSOM parsing to the existing implementation         |

SSSOM is an optional runtime dependency.

```shell
uv sync --extra sssom
```

## Development Record 2026-12-16

### Objective

Establish initial interoperability with an independently
developed SSSOM mapping dataset while retaining its
native representation.

### Input

- Repository: [mh_mapping_initiative](https://github.com/mapping-commons/mh_mapping_initiative)
- Artifact: `mappings/mp_hp_eye_impc.sssom.tsv`
- Local artifact: `examples/sssom/mp_hp_eye_impc.sssom.tsv`
- Upstream revision: Not yet recorded.
- Artifact license: Not yet verified.
- Parser: `sssom-py/0.4.23`
- Python: 3.15

SHA-256:

```text
b3bd039ad77952ca346327cc174002faab4f7028bb7e5fa8c67fdf7fa8444f2e
```

### Observed Results

| Observation                           | Result          |
| ------------------------------------- | --------------- |
| Native artifact acquisition           | Successful      |
| SHA-256 computation                   | Successful      |
| Strict parsing                        | Rejected        |
| Non-strict parsing                    | Successful      |
| Mapping views produced                | 47              |
| Native artifact preservation tests    | Passed          |
| Mapping modifier representation tests | Passed          |
| Strict specification conformance      | Not established |
| Mapping correctness                   | Not evaluated   |
| Round-trip fidelity                   | Not evaluated   |

### Strict Parsing Diagnostic

```text
ValueError: STRONG WARNING: The metadata provided contains non-standard and undefined metadata.+
```

The specific metadata responsible for rejection
has not yet been identified.

Non-strict parsing was subsequently enabled.

The native artifact was retained without modification.

### Selected Mapping Views

| Source     | Predicate       | Target     | Justification           |
| ---------- | --------------- | ---------- | ----------------------- |
| MP:0001289 | skos:closeMatch | HP:0007968 | semapv:LexicalMatching  |
| MP:0001293 | skos:exactMatch | HP:0000528 | semapv:LexicalMatching  |
| MP:0001303 | skos:closeMatch | HP:0000517 | semapv:LexicalMatching  |
| MP:0001304 | skos:exactMatch | HP:0000518 | semapv:LexicalMatching  |
| MP:0001307 | skos:closeMatch | HP:0011485 | semapv:LogicalReasoning |

### Architectural Observations

Inspection, conformance, substantive verification,
and preservation are distinct operations.

An artifact rejected by strict parsing may remain
accessible through permissive parsing.

A common mapping view can expose selected information
without replacing the native representation.

Native artifact retention enables subsequent inspection
of information omitted by the common view.

### Limitations

- External metadata sidecars are not yet supported.
- Parser diagnostics are not yet retained programmatically.
- Mapping-set metadata is not exposed through the common view.
- Identifier resolution and comparison semantics remain native.
- Mapping assertions have not been independently verified.
- Translation and round-trip fidelity have not been evaluated.

### Next Steps

- Record the upstream revision and artifact license.
- Identify the nonstandard metadata.
- Support explicit strict and permissive inspection modes.
- Retain parser diagnostics.
- Connect the existing MapSpec alignment representation.
- Compare the information exposed by both adapters.
- Evaluate translation fidelity.

## Disposition

Retain SSSOM as an initial interoperability integration.

Reuse its established parser, schema, and vocabulary.

Continue evaluating its capabilities and limitations
through engineering development and representative
research applications.
