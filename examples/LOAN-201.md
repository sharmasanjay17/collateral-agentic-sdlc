# LOAN-201 — Collateral Coverage Monitoring

## Business context
The corporate lending portfolio team needs a consistent way to identify loans whose eligible collateral no longer sufficiently covers outstanding exposure.

## Initial user story
As a **lending portfolio analyst**, I want to calculate collateral coverage for a loan and flag loans below a minimum coverage ratio, so that I can prioritize collateral remediation reviews.

## Known example inputs
- Loan ID: `LOAN-778`
- Outstanding exposure: 800,000.00 USD
- Eligible collateral value: 1,000,000.00 USD
- Minimum coverage ratio: 1.10 (110%)
- Coverage ratio formula: eligible collateral value / outstanding exposure

## Business rules to validate with the Product Owner
1. The demo calculates ratio as `eligibleCollateralValue / outstandingExposure`.
2. If ratio is greater than or equal to the minimum, status is `ADEQUATELY_COVERED`; otherwise `REVIEW_REQUIRED`.
3. Exposure must be greater than zero; monetary values cannot be negative; threshold must be greater than zero.
4. Ratio is returned to four decimal places.
5. This demo does not calculate collateral eligibility, valuation haircuts, FX conversion, or concentration limits. Those are explicit open questions for a real implementation.

## Required agent behavior
Do not silently invent business rules. List assumptions and questions; mark unresolved decisions as blockers for business approval.
