# LOAN-201 - Collateral Coverage Monitoring Architecture

## Status and authority

**Architecture draft - Solution Architect and Security approval required.**

`artifacts/requirements.md` contains a requirements-stage approval record for **PO / Business SME**, recorded at **2026-12-06T03:20:46.153845+00:00 UTC**. The artifact also explicitly says **NOT READY FOR BUILD** and leaves material business policies unresolved. The approval is recorded as approval of the requirements-stage artifact; it does not resolve or authorize assumptions for the listed open policy questions. This architecture describes the existing educational slice and marks unresolved decisions as blockers.

## 1. Context and scope

The educational service synchronously calculates a collateral coverage ratio using values supplied by the API caller, then returns a status relative to a caller-supplied minimum ratio. The intended user is a lending portfolio analyst who uses the result to prioritize review.

### In scope

- Existing Java 17 / Spring Boot REST application.
- `POST /api/v1/loans/{loanId}/collateral-coverage`.
- Calculation and response as currently implemented.
- Current request validation and error behavior, including gaps to resolve.
- Architecture recommendations and decisions needed before production use.

### Out of scope / not implemented

- Authoritative loan exposure retrieval.
- Collateral eligibility determination or collateral record retrieval.
- Valuation source, valuation freshness, or haircuts.
- FX conversion, concentration controls, or threshold configuration lookup.
- Persistence, audit history, review case creation, notification, or event publication.
- Authentication, authorization, entitlement checks, override workflow, or production deployment.

Any future connection to Loan Exposure, Collateral Valuation, FX, or an event platform is **proposed only**. No enterprise endpoint, event schema, integration, or source system contract is defined by this repository.

## 2. Domain concepts

The model below reflects the current API and implementation; it is not a complete enterprise lending data model.

| Concept | Meaning in this slice | Current ownership |
|---|---|---|
| Loan ID | Path value identifying the loan being assessed | Supplied by API caller |
| Outstanding exposure | Positive decimal used as the denominator | Supplied by API caller |
| Eligible collateral value | Non-negative decimal used as the numerator; eligibility is not calculated here | Supplied by API caller |
| Minimum coverage ratio | Positive decimal threshold used for classification | Supplied by API caller |
| Coverage ratio | Eligible collateral value divided by outstanding exposure, scaled to four decimals with `HALF_UP` | Calculated transiently by service |
| Coverage status | `ADEQUATELY_COVERED` or `REVIEW_REQUIRED` | Calculated by service |

No persisted aggregate, collateral entity, valuation record, review case, or event model exists. Currency is not represented by the request or response model.

## 3. Component responsibilities

- **`CollateralCoverageController`**: Maps the REST route, accepts `loanId` and a validated request body, rejects a blank loan ID, and delegates to the service.
- **`CoverageRequest`**: Request record containing `outstandingExposure`, `eligibleCollateralValue`, and `minimumCoverageRatio`; each field has a `@NotNull` constraint.
- **`CollateralCoverageService`**: Checks required values and numeric bounds, calculates the ratio, compares it to the threshold, and builds the response. It contains the calculation logic.
- **`CoverageResponse`**: Response record containing loan ID, ratio, threshold, status, and message.
- **`CoverageStatus`**: Enumerates the two response classifications.
- **`ApiExceptionHandler`**: Converts `IllegalArgumentException` to HTTP 400 with `code` and `message`. It does not define a uniform response for every framework validation or deserialization failure.
- **Spring Boot application**: Starts the application; no additional integration, persistence, authentication, or observability components are configured in the inspected source.

## 4. API request, response, and error contract

### Existing operation

`POST /api/v1/loans/{loanId}/collateral-coverage`

The caller supplies the path loan ID and a JSON body. Existing request fields are:

```json
{
  "outstandingExposure": 800000,
  "eligibleCollateralValue": 1000000,
  "minimumCoverageRatio": 1.10
}
```

No currency, valuation date, data-source identifier, or idempotency key is accepted. The response fields, as defined by `CoverageResponse`, are:

```json
{
  "loanId": "LOAN-778",
  "coverageRatio": 1.2500,
  "minimumCoverageRatio": 1.10,
  "status": "ADEQUATELY_COVERED",
  "message": "Collateral coverage meets the minimum threshold"
}
```

The values are illustrative of current code and README examples, not an approved production API contract.

### Implemented calculation behavior

- Computes `eligibleCollateralValue / outstandingExposure`, scale 4, `RoundingMode.HALF_UP`.
- Compares the **rounded** ratio to `minimumCoverageRatio` using inclusive `>=`.
- Returns `ADEQUATELY_COVERED` when comparison succeeds; otherwise `REVIEW_REQUIRED`.
- Rejects null required values, exposure `<= 0`, collateral `< 0`, threshold `<= 0`, and blank loan ID.

These are current implementation facts, not confirmation that business policy has been approved. In particular, rounding before comparison and whether zero collateral is acceptable require Product Owner confirmation.

### Implemented errors and contract gaps

- `IllegalArgumentException` is returned as HTTP 400 with JSON fields `code: "INVALID_REQUEST"` and `message`.
- `CoverageRequest` uses bean-validation `@NotNull`. The current advice does not explicitly normalize bean-validation exceptions, malformed JSON, or other framework errors to the same error body. Exact response shape for those cases is therefore not guaranteed by this application code.
- The source does not define explicit response codes for success, a formal OpenAPI contract, error field constraints, or a request-size limit.

**Architecture action:** Before exposing beyond the local demo, agree and implement a single documented error contract for invalid fields, malformed JSON, and invalid path values. Do not treat framework-default messages as a stable external contract.

## 5. Sequence flow

1. Analyst or API caller sends a POST request with loan ID and calculation values.
2. Spring MVC maps the request to `CollateralCoverageController`; bean validation is applied to the body.
3. Controller checks that the loan ID is not blank.
4. Controller calls `CollateralCoverageService.calculate`.
5. Service checks required fields and numeric bounds.
6. Service divides collateral value by exposure, rounds to scale 4 using `HALF_UP`, and compares that rounded value with the requested threshold.
7. Service returns a `CoverageResponse`; Spring serializes it as JSON to the caller.
8. For an `IllegalArgumentException`, `ApiExceptionHandler` returns HTTP 400 with the current `ApiError` fields.

There is no database write, external service call, event, notification, or review workflow in this sequence.

## 6. Data ownership and source of truth

In the current demo, the caller supplies all inputs and is effectively responsible for their correctness. The service performs arithmetic only; it does not establish that the values are authoritative, current, eligible, in a common currency, or tied to the specified loan.

There is no source of truth configured for exposure, collateral, valuation, FX, or threshold. No integration contracts are present. A production design must not accept caller-supplied values as authoritative without explicit business, data-governance, and security approval.

### Proposed future ownership boundaries (not implemented)

- An approved Loan Exposure source would own exposure values and their effective timestamps.
- An approved Collateral Valuation source would own valuation amounts and valuation dates.
- A governed collateral policy/source would determine eligibility and any haircut basis.
- A business-owned configuration source would provide the applicable minimum ratio.
- An approved FX source would provide currency conversion inputs if cross-currency calculations are required.

These are conceptual responsibilities only; names do not assert that specific systems or APIs exist.

## 7. Persistence, audit, and events

- **Persistence:** None. Request inputs and results are not saved by this slice.
- **Audit:** No durable record of caller, input lineage, calculation, threshold, result, or override is written.
- **Events:** No event is published; no review case or notification is created.
- **Privacy:** Do not add raw request values or customer/loan details to logs without an approved data-handling policy.

Before production use, owners must determine retention, audit fields, tamper protection, access to audit records, and how to reproduce a result from the source values and policy versions. If a review event is needed, its producer, consumer, schema, delivery semantics, and failure handling must be separately approved. None is specified or implemented here.

## 8. Authentication and authorization

The inspected Maven dependencies and source show no Spring Security configuration or endpoint authentication/authorization. The demo therefore has no application-level identity, loan-level entitlement check, role check, or override control. Deployment network restrictions are not described and must not be assumed to provide these controls.

**Production blocker:** Security partner must define caller identity, authentication mechanism, authorization by loan/customer scope, service-to-service trust if applicable, override permissions, and audit requirements before any non-local exposure.

## 9. Input validation and business-rule boundary

Current code validates:

- Required body fields (`@NotNull` and service-level null checks).
- Exposure must be greater than zero.
- Collateral value cannot be negative.
- Threshold must be greater than zero.
- Loan ID must not be blank.

Current code does not define maximum numeric precision/range, currency consistency, decimal scale restrictions, valuation freshness, or whether zero collateral is valid. There is also no evidence of a stable API validation error mapping for all invalid request forms.

The service should remain the owner of calculation invariants; controllers should remain thin. Before production, contract tests should cover boundary values and the agreed error representation. Business-specific validations must wait for approved policy.

## 10. Resiliency and idempotency

The current calculation is synchronous, stateless, and has no downstream dependencies or side effects. Repeating the same request produces the same result under the same implementation. There are no retry, timeout, circuit-breaker, queue, or idempotency-key mechanisms, and none is required for the current pure calculation.

If authoritative systems or event publishing are added, define dependency timeouts, retry limits, stale/unavailable-data behavior, duplicate handling, and whether a repeated request may create duplicate review actions. Do not automatically retry side-effecting actions without an approved idempotency design.

## 11. Observability

No application metrics, tracing, structured request correlation, or audit logging is evident in the inspected source. No service-level objectives are provided.

For a future deployed service, Solution Architect and Security should approve:

- Health/readiness endpoints and operational ownership.
- Request correlation and trace propagation.
- Metrics for request volume, latency, validation failures, and server errors, without sensitive request values.
- Structured logs that avoid credentials, customer data, and full request payloads.
- Alert thresholds, retention, access, and incident ownership.
- Audit events separately from diagnostic logs.

No production targets or monitoring thresholds are invented here.

## 12. Performance and scalability

The current calculation is a constant-work decimal division and comparison, with no I/O. There are no measured capacity results, throughput/latency targets, concurrency assumptions, or load tests in the inspected source. The stateless design can be replicated at the application tier in principle, but that is not a capacity claim or deployment decision.

If integrations or persistence are introduced, their latency, quotas, consistency, and throughput will likely dominate; sizing and SLOs require workload evidence and owner approval.

## 13. Deployment assumptions

- Build/runtime: Maven, Java 17, Spring Boot 3.3.5.
- README demonstrates local service execution and port 8080; no environment-specific deployment configuration was found.
- No production environment, container image, orchestration platform, network topology, secret configuration, or deployment pipeline is specified by this architecture.
- This is an educational reference implementation and must not be connected to production data or credentials.

Any deployment beyond a local/demo environment requires approved platform, configuration, network, security, and operational designs.

## 14. Threats and control considerations

| Threat / concern | Current state | Required control or decision |
|---|---|---|
| Unauthorized access to loan-level calculations | No app authentication or authorization evident | Define identity, loan entitlement, and role controls |
| Caller manipulates exposure, collateral, or threshold | All are accepted from caller | Retrieve or validate against governed sources; approve trust boundary |
| Invalid or extreme numeric input | Basic null/sign checks only | Approve bounds/scale and map all invalid requests consistently |
| Misclassification near threshold | Rounded value is used before comparison | PO approves rounding and comparison semantics; add boundary tests |
| Currency mismatch | Currency is not represented | Enforce common currency or approved FX policy |
| Stale or ineligible collateral | Not checked | Define eligibility, valuation source, freshness, and haircut policy |
| Sensitive data leakage | No explicit logging policy/instrumentation | Minimize and redact logs; restrict diagnostic and audit access |
| Unauthorized override or result alteration | No override feature exists | If required, define maker-checker, reasons, and immutable audit |
| Replay/duplicate review action | No side effects today | If event/review side effects are added, define idempotency and deduplication |
| Unavailable authoritative data | No integrations today | Define fail-closed/fail-open behavior, timeouts, and stale-data handling before integration |

## 15. Alternatives and trade-offs

1. **Caller-supplied inputs (current demo):** Minimal, synchronous, and easy to demonstrate. It does not establish data authority, currency compatibility, eligibility, or freshness, so it is unsuitable as a production control without a trust decision.
2. **Server-side retrieval from governed sources (proposed):** Improves lineage and reduces caller manipulation, but requires approved source ownership, integration contracts, latency/error handling, and consistent effective-time semantics. No endpoints are specified.
3. **Synchronous calculation response (current):** Simple request/response semantics and immediate feedback; no eventing or persistence. It is suitable for the educational calculation but does not itself create or track remediation work.
4. **Persisted decision/review workflow (future alternative):** Supports audit, history, and follow-up, but introduces data-retention, authorization, idempotency, event consistency, and operational responsibilities. Requirements do not yet mandate it.

## 16. Architecture blockers and open decisions

### Product/business blockers inherited from requirements

- Eligible collateral definition and collateral value basis, including haircuts.
- Valuation authority, effective date, and freshness.
- Currency compatibility and FX policy.
- Threshold ownership, scope, source, and effective dating.
- Rounding scale/mode and whether classification uses rounded or unrounded ratio.
- Zero/negative exposure and collateral behavior, including zero collateral.
- Whether a shortfall creates a review item, event, or notification.
- View and override authorization, including required justification.
- Authoritative source systems and data lineage requirements.
- Audit content, retention, reproducibility, and access.

### Solution Architect approvals

- Whether the caller-supplied-input API remains a demo-only boundary or is replaced by governed server-side retrieval.
- Approved data-source ownership and integration boundaries; do not approve unspecified endpoints or schemas.
- Whether persisted calculations/audit history or review workflows are required.
- Stable success/error contract, API versioning, and compatibility policy.
- Deployment topology, configuration, availability, capacity, and operational ownership.
- Integration resiliency, consistency, timeout, retry, and idempotency approach if dependencies are approved.
- SLOs, monitoring, and data retention aligned with approved business and operational needs.

### Security partner approvals

- Authentication, authorization, loan/customer entitlement model, and service identity.
- Data classification, transport/storage protection, secret management, and permitted logging.
- Audit protection, access, retention, and monitoring requirements.
- Threat model and security review for any source-system or event-platform integration.
- Override controls and separation of duties if overrides are authorized.
- Network exposure and environment boundary; demo must not connect to production data or credentials.

## 17. Recommended next gate

Keep the service scoped as a local educational calculation until Product Owner decisions resolve the business blockers and the Solution Architect and Security partner approve the architecture controls. Record each decision with an explicit owner and approval; do not infer approval from the existence of the requirements-stage gate record. No Java implementation changes are part of this architecture task.


---
## Human approval record
- Stage: architecture
- Approver: Solution Architect
- Decision: APPROVED
- Recorded at (UTC): 2026-12-06T03:23:23.659134+00:00


---
## Human approval record
- Stage: architecture
- Approver: Sanjay/Architect
- Decision: APPROVED
- Recorded at (UTC): 2026-12-08T13:48:35.396949+00:00
