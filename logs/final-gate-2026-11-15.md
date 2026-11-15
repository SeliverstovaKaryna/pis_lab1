# FINAL-GATE Decision

## Sports Activity Control API

| Field | Value |
|---|---|
| Date | 2026-11-15 |
| Gate | FINAL-GATE |
| Decision | REVISE |
| Scope | Laboratory checkpoint for basic REST API implementation |
| Base specification | `spec/srs.md` v1.1 |
| API contract | `spec/openapi.yaml`, `spec/api.md` |
| Traceability matrix | `spec/traceability_matrix.md` |
| Test evidence | `tests/test_openapi_contract.py`, `tests/test_rest_api_behavior.py`, `logs/test-run-2026-11-15.md` |

## Control Evidence

Latest control run:

```text
python -m unittest tests.test_openapi_contract tests.test_rest_api_behavior -v
Ran 9 tests in 0.006s
OK
```

Verified as passing:

- OpenAPI API-GATE and REST surface checks.
- Public registration and login behavior.
- Bearer guard for private endpoints.
- Fixed English Exercise Catalog.
- Activity Entry create/list/get/update/delete behavior.
- Ownership isolation and `403` behavior for чужі записи.
- Duration, date, exercise and notes validation boundaries.
- Date range filtering, case-insensitive exercise filtering, sorting.
- Day/week summary behavior and empty summary response.
- Out-of-scope operations remain absent from the API contract.

## Decision Rationale

The decision is `REVISE`, not `GO`, because the tested REST behavior is green but the final checkpoint still has specification-level gaps:

1. `REQ-NF-001` is not closed: password hashing with bcrypt cost `>= 10` is not implemented or tested.
2. `REQ-NF-006` is only partially represented: tests inject the current date, but there is no `APP_TIMEZONE` configuration behavior.
3. The current implementation is in-memory; the target PostgreSQL persistence from `src/src.md` is not implemented.
4. Bearer tokens are behaviorally represented for tests, but JWT signing/verification infrastructure is not implemented.

This is not a `STOP` decision because the implemented and tested REST behavior matches the current OpenAPI contract for the basic API surface, and the remaining issues are concrete revision tasks rather than blocking contradictions.

## Required Revisions Before GO

| Revision | Related requirements | Required evidence |
|---|---|---|
| Implement password hashing with bcrypt cost `>= 10` | `REQ-NF-001` | Unit/behavior test proving stored password is not plaintext and bcrypt cost is acceptable. |
| Implement signed bearer tokens or JWT-compatible token verification | `REQ-F-003`, `REQ-F-005` | Auth tests for invalid/tampered/expired token behavior. |
| Add `APP_TIMEZONE` configuration for current-date validation | `REQ-F-016`, `REQ-NF-006` | Timezone tests with controlled dates around day boundaries. |
| Replace in-memory storage with planned persistence layer or explicitly approve in-memory scope | `REQ-NF-005`, `src/src.md` | Repository/model tests or approved addendum limiting persistence scope. |

## Gate Summary

The laboratory checkpoint may proceed to revision with the current test suite retained as regression coverage. Final `GO` should be reconsidered only after the required revisions pass tests and the traceability matrix is updated again.
