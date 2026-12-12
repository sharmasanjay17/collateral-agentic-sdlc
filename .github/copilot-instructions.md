# Lending Platform Engineering Instructions

- This is a Java 17 / Spring Boot / Maven sample.
- Keep business logic in the domain/service layer; keep controllers thin.
- Use `BigDecimal` for monetary values and ratios; never use floating-point types for money.
- Validate all external inputs and return clear HTTP 400 responses for invalid requests.
- Do not log credentials, customer data, or full request payloads.
- Add unit tests for normal, boundary, and invalid cases.
- Do not invent business rules. Record assumptions and unresolved questions in artifacts.
- Do not bypass human approval gates or claim that an artifact was approved unless a human explicitly approved it.
- Never deploy or access production systems from this demo.
