# LOAN-201 - Collateral Coverage Monitoring Requirements

## Readiness status

**NOT READY FOR BUILD**

Material policy decisions remain open for Product Owner/Business SME approval. The existing Java/Spring Boot code is a demonstration implementation and must not be treated as evidence that the associated business policy is approved.

## Problem statement

The corporate lending portfolio team needs a consistent way to identify loans whose eligible collateral no longer sufficiently covers outstanding exposure. A lending portfolio analyst should be able to calculate a collateral coverage ratio for a loan and identify loans that fall below a minimum coverage ratio so that under-collateralized exposures can be prioritized for review.

## Actors

- **Lending portfolio analyst:** Requests a collateral coverage calculation and interprets the returned status.
- **Product Owner/Business SME:** Approves eligible-collateral, valuation, threshold, rounding, exception, review, and access policies.
- **System/API caller:** Supplies the loan identifier and calculation inputs to the demo API.
- **Solution/Security approver (future gate):** May approve implementation controls, data sources, audit behavior, and access controls.

## In scope

- Calculate coverage as eligible collateral value divided by outstanding exposure.
- Compare the calculated ratio with a supplied minimum coverage ratio.
- Return `ADEQUATELY_COVERED` or `REVIEW_REQUIRED`.
- Return the ratio at four decimal places in the demo implementation.
- Validate missing/null, non-positive, and negative fields according to the demo implementation.
- Return clear HTTP 400 responses for invalid demo requests.

## Out of scope

- Determining whether collateral is eligible.
- Applying valuation haircuts.
- Valuation-date/freshness checks.
- Currency identification or FX conversion.
- Concentration limits.
- Retrieving authoritative exposure or collateral values from governed systems.
- Persisting audit history or calculation history.
- Creating review work items.
- Sending review notifications or events.
- Authentication, authorization, role-based access, and override workflows.
- Production deployment.

## Glossary

- **Loan ID:** Identifier for the loan being assessed.
- **Outstanding exposure:** The amount against which collateral coverage is calculated in the demo.
- **Eligible collateral value:** The collateral amount supplied to the demo calculation.
- **Minimum coverage ratio:** The supplied threshold used to classify the result.
- **Coverage ratio:** Eligible collateral value divided by outstanding exposure.
- **ADEQUATELY_COVERED:** Demo status indicating that the calculated ratio meets or exceeds the minimum.
- **REVIEW_REQUIRED:** Demo status indicating that the calculated ratio is below the minimum.

## Confirmed story facts

These facts are stated directly in LOAN-201 or the repository's README:

- The target actor is a lending portfolio analyst.
- The intended outcome is to identify loans whose eligible collateral no longer sufficiently covers outstanding exposure.
- The demo uses loan `LOAN-778` as an example.
- The demo request data includes outstanding exposure `800000.00 USD`, eligible collateral value `1000000.00 USD`, and minimum coverage ratio `1.10`.
- The demo API is `POST /api/v1/loans/{loanId}/collateral-coverage`.
- The README demonstrates `1.25` and `ADEQUATELY_COVERED` for `LOAN-778`.
- The README demonstrates `REVIEW_REQUIRED` for a shortfall example.

## Proposed/demo rules requiring approval

The following rules appear in LOAN-201 as business rules to validate, or are implemented in the repository demo. They are **not Product Owner-confirmed requirements**:

- Coverage ratio is eligible collateral value divided by outstanding exposure.
- A ratio greater than or equal to the minimum is `ADEQUATELY_COVERED`; otherwise it is `REVIEW_REQUIRED`.
- The demo threshold comparison is inclusive.
- Outstanding exposure must be greater than zero.
- Eligible collateral value must not be negative.
- Minimum coverage ratio must be greater than zero.
- The returned ratio is scaled to four decimal places using `HALF_UP`.
- Missing/null calculation fields are invalid.
- Invalid requests receive HTTP 400 with a clear error code/message.

## Functional requirements

**FR-1** - For a supplied loan ID, outstanding exposure, eligible collateral value, and minimum coverage ratio, the system shall calculate the coverage ratio.

**FR-2** - The system shall compare the coverage ratio with the minimum coverage ratio.

**FR-3** - The system shall return `ADEQUATELY_COVERED` when the calculated result meets or exceeds the approved minimum, subject to PO approval of rounding/comparison order.

**FR-4** - The system shall return `REVIEW_REQUIRED` when the calculated result is below the approved minimum, subject to PO approval of rounding/comparison order.

**FR-5** - The system shall return the loan ID, coverage ratio, minimum coverage ratio, status, and human-readable message.

**FR-6** - The system shall reject invalid external inputs with a clear HTTP 400 response.

**FR-7** - The system shall not derive eligible collateral, haircuts, valuation freshness, FX amounts, or concentration results until those policies and sources are approved.

## Numbered acceptance criteria

### AC-1 - Adequate coverage

**Given** loan `LOAN-778`, exposure `800000`, collateral `1000000`, and threshold `1.10`  
**When** the coverage calculation is requested  
**Then** the returned ratio is `1.2500`  
**And** the status is `ADEQUATELY_COVERED`  
**And** the returned minimum ratio is `1.10`

*Policy status:* Proposed/demo behavior; PO approval required for comparison and status semantics.

### AC-2 - Shortfall

**Given** loan `LOAN-778`, exposure `900000`, collateral `800000`, and threshold `1.10`  
**When** the coverage calculation is requested  
**Then** the status is `REVIEW_REQUIRED`

*Policy status:* Proposed/demo behavior; PO approval required.

### AC-3 - Threshold is inclusive

**Given** exposure `100`, collateral `110`, and threshold `1.10`  
**When** the coverage calculation is requested  
**Then** the status is `ADEQUATELY_COVERED`

*Policy status:* Proposed/demo behavior; PO approval required.

### AC-4 - Zero exposure

**Given** a calculation request with outstanding exposure `0`  
**When** the calculation is requested  
**Then** the request is rejected  
**And** the response is HTTP 400 with a clear invalid-request error

*Policy status:* Zero/negative exposure handling requires PO approval.

### AC-5 - Negative exposure

**Given** a calculation request with negative outstanding exposure  
**When** the calculation is requested  
**Then** the request is rejected  
**And** the response is HTTP 400 with a clear invalid-request error

*Policy status:* PO approval required.

### AC-6 - Negative collateral

**Given** a calculation request with negative eligible collateral value  
**When** the calculation is requested  
**Then** the request is rejected  
**And** the response is HTTP 400 with a clear invalid-request error

*Policy status:* Demo behavior; PO approval required for the meaning of negative or default collateral values.

### AC-7 - Non-positive threshold

**Given** a threshold of `0` or a negative value  
**When** the calculation is requested  
**Then** the request is rejected  
**And** the response is HTTP 400 with a clear invalid-request error

*Policy status:* Proposed/demo behavior; PO approval required.

### AC-8 - Missing values

**Given** a request with any required field missing or null  
**When** the calculation is requested  
**Then** the request is rejected  
**And** the response is HTTP 400

### AC-9 - Ratio precision

**Given** a ratio that does not terminate within four decimal places  
**When** the calculation is requested  
**Then** the returned ratio is rounded according to the approved rounding policy

*Policy status:* The demo currently uses four decimal places and `HALF_UP`, but PO confirmation is required.

### AC-10 - Blank loan ID

**Given** a blank or missing loan ID path value  
**When** the coverage endpoint is called  
**Then** the request is rejected  
**And** the response is HTTP 400

### AC-11 - Calculation response

**Given** a valid accepted demo calculation  
**When** the response is returned  
**Then** it contains `loanId`, `coverageRatio`, `minimumCoverageRatio`, `status`, and `message`

## Validation and boundary cases

- Outstanding exposure: demo rejects `null`, zero, and negative values.
- Eligible collateral: demo rejects `null` and negative values; PO must define whether zero is valid and whether missing values are review, error, or not eligible.
- Minimum threshold: demo rejects `null`, zero, and negative values.
- Ratio precision: demo calculates at four decimal places using `HALF_UP`; PO must approve scale, mode, and whether status is based on the rounded or unrounded ratio.
- Threshold equality: demo uses inclusive `>=`; PO approval required.
- Loan ID: demo rejects blank/null path values.
- Currency: no currency field or conversion is implemented.
- Valuation: no valuation date or freshness is implemented.
- Very large/small values: no approved limits or overflow policy currently exists.
- Zero/negative exposure: PO must decide whether to reject, default, classify, or route for review.

## Non-functional requirements

- **NFR-1 Runtime:** The implemented demo is a Java 17/Spring Boot Maven service.
- **NFR-2 API behavior:** The calculation is synchronous and exposed through a REST POST operation.
- **NFR-3 Validation:** External inputs return clear HTTP 400 responses.
- **NFR-4 Monetary precision:** Monetary values and ratios use `BigDecimal`; floating-point types are not used for money in the demo.
- **NFR-5 Determinism:** A calculation with the same inputs produces the same result using the approved rounding rule.
- **NFR-6 Security:** Production access control, encryption, and secret handling are outside the demo and require security approval.
- **NFR-7 Observability:** Production audit and operational logging requirements are not established.
- **NFR-8 Availability/latency:** No production targets are currently approved.
- **NFR-9 Scalability:** No production volume or throughput targets are currently approved.
- **NFR-10 Audit:** No production retention or traceability requirement is established.

## Data lineage and source-of-truth questions

The following data sources and lineage controls have not been established and require PO/Solution/Security decisions:

- Authoritative source of outstanding exposure.
- Authoritative source of collateral records.
- Rules used to classify eligible collateral.
- Authoritative collateral valuation source.
- Valuation date and freshness source.
- Currency of each exposure/collateral amount.
- FX source, effective date, and conversion policy.
- Authoritative threshold source.
- Whether threshold is product-, facility-, borrower-, or loan-specific.
- Whether requested values are accepted directly or retrieved server-side.
- Required calculation/audit identity and timestamp fields.
- Required data retention, lineage, and reproducibility fields.

## Audit and security requirements

- **No demo audit persistence:** The current service does not persist the calculation or input values.
- **No demo authorization:** The current endpoint does not enforce authentication or role-based authorization.
- **No demo override:** The current service has no override role or override action.
- **Sensitive data:** Customer/loan details must not be logged or exposed beyond approved entitlements.
- **Audit requirement pending:** If production use is approved, define who/what initiated each calculation, input source and values, threshold used, valuation context, resulting status, timestamp, and optional review/override identity.
- **Override requirement pending:** Define whether overrides exist, who may approve/use them, reason requirements, and audit treatment.

## Assumptions

1. The values supplied in the demo request represent the eligible collateral value and outstanding exposure already in one common unit or currency.
2. The demo's `HALF_UP` and four-decimal behavior is implementation behavior for illustration, not an approved policy.
3. The demo's inclusive threshold comparison is implementation behavior for illustration, not an approved policy.
4. The API caller is a trusted demo caller; this is not a production authorization model.
5. The service may calculate a ratio without writing an event or review record in the demo.
6. Monetary values are exact decimal values rather than floating-point values.

## Open questions requiring Product Owner approval

1. **Eligible collateral:** What collateral types, statuses, encumbrances, limits, or agreements qualify as eligible collateral?
2. **Collateral value basis:** Is collateral value gross, or should it be haircut-adjusted and, if so, by what valuation/haircut policy?
3. **Valuation date/freshness:** Which valuation date applies, and how old is too old for a usable valuation?
4. **Currency conversion:** What currencies are supported, what FX source/rate date applies, and how is conversion handled?
5. **Threshold scope:** Is the minimum coverage ratio loan-, facility-, product-, borrower-, or portfolio-specific? What is the authoritative configuration source?
6. **Rounding policy:** What scale should be used, what rounding mode applies, and should classification use rounded or unrounded values?
7. **Zero/negative handling:** May exposure or collateral be zero or negative? What status, validation, exception, or review route applies?
8. **Review action:** Is a review event or notification required when a result is `REVIEW_REQUIRED`? If so, what system, recipients, timing, and deduplication rules apply?
9. **View access:** Who may view coverage results and which loan/customer populations may they access?
10. **Override authority:** May a result be overridden? If so, who can override, what evidence/reason is required, and how is it recorded?
11. **Threshold updates:** Who owns threshold changes, and are effective dates or approval workflows required?
12. **Shortfall calculation:** Should the response include a coverage shortfall amount or amount-to-remedy, and how should it be rounded?

## Dependency list

- LOAN-201 story and PO/Business SME approval.
- Approved collateral eligibility policy.
- Approved valuation/haircut policy.
- Approved valuation freshness policy.
- Approved currency/FX policy.
- Approved threshold configuration and ownership.
- Approved rounding and zero/negative handling.
- Approved review/event/notification workflow.
- Approved access-control model.
- Approved audit requirements and authoritative data sources.
- Architecture approval before implementation of production integrations or controls.

## Readiness recommendation

**Do not begin build implementation.**

The story is suitable for requirements clarification, but the eligible-collateral definition, value basis, valuation freshness, currency conversion, threshold scope, rounding, zero/negative handling, review behavior, and access/override policy are unresolved. These decisions must be recorded and approved by the Product Owner/Business SME before business rules can be considered build-ready.


---
## Human approval record
- Stage: requirements
- Approver: PO / Business SME
- Decision: APPROVED
- Recorded at (UTC): 2026-12-06T03:20:46.153845+00:00


---
## Human approval record
- Stage: requirements
- Approver: Sanjay/Product Owner
- Decision: APPROVED
- Recorded at (UTC): 2026-12-08T13:47:22.850085+00:00
