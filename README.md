# aikit-security

Policy, tokens, secrets, RBAC, audit trails and a hardened SQLite layer.

7 packages, one repository, one CI, one license. Every package keeps its own `src/` layout, its own tests and its own `pyproject.toml`, so any of them still installs and runs on its own. Importing them side by side is the first step: shared helpers and a common release come next.

Why one repo instead of 7: a dozen separate repositories of one module each gave no shared tests, no CI and no release. Side by side, the suite runs in one job and a change in one package can be tested against the rest.

## Packages

| Package | What it does | Python LOC | Tests |
|---|---|---:|---|
| [`api-key-vault`](packages/api-key-vault) | Local API key management: masked storage, SHA-256 fingerprints, usage tracking, environment-variable fallback, pattern-based key detection, and audit  | 337 | pass |
| [`audit-log-platform`](packages/audit-log-platform) | An immutable audit platform: SHA-256 hash-chained records, pluggable sinks (memory / JSONL file), actor-action queries, and tamper detection that pinp | 308 | pass |
| [`rbac-mini-engine`](packages/rbac-mini-engine) | A minimal role-based access control engine: wildcard resource grants, role inheritance with cycle detection, and frozen subjects — ~150 lines, zero de | 224 | pass |
| [`security-chain-framework`](packages/security-chain-framework) | An enterprise security pipeline: rate limiting → authentication → RBAC with level ceilings → payload policy — every request walks the chain, every den | 441 | pass |
| [`security-policy-engine`](packages/security-policy-engine) | A policy-as-code engine: attribute-based access control with allow/deny effects, wildcard resources, subject/environment conditions, and deny-override | 338 | pass |
| [`sqlite-security-layer`](packages/sqlite-security-layer) | A security wrapper around SQLite: role-based access control, PII masking with free-text pattern redaction, and a tamper-evident SHA-256 audit chain —  | 619 | pass |
| [`token-manager`](packages/token-manager) | Token lifecycle management: opaque access/refresh pairs with revocation and rotation, plus an HMAC signer for stateless tokens — constant-time verifie | 319 | pass |

## Run everything

```bash
make test
```

## Run one package

```bash
PYTHONPATH=packages/<name>/src python -m pytest -q packages/<name>/tests
```

## Layout

```
packages/<name>/
  pyproject.toml
  README.md
  src/<package>/
  tests/
```

Local suite at merge time: 7 of 7 packages passing on Python 3.15, Windows.

Every package is dependency-light on purpose: the standard library carries most of it, and `duckdb` is the only heavier one.

## License

MIT, see [LICENSE](LICENSE).
