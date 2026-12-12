# Collateral Coverage Monitoring — Agentic SDLC Demo

A small Java/Spring Boot lending feature plus repository-level GitHub Copilot custom agents and a Python workflow orchestrator.

## What this demonstrates

Business story `LOAN-201`: as a lending portfolio analyst, I want the platform to calculate collateral coverage for a loan and flag loans below a configured minimum coverage ratio so that I can review under-collateralized exposures.

The workflow is intentionally **human-supervised**:

1. Requirements Agent drafts clarified requirements and acceptance criteria.
2. Human (Product Owner / Business SME) approves the business rules.
3. Architecture Agent proposes API, domain model, data flow, controls and NFRs.
4. Human (Solution Architect / Security) approves the design.
5. Coding Agent implements the feature in Java/Spring Boot.
6. Developer reviews the diff and owns the commit/PR.
7. Testing Agent adds/executes tests; the orchestrator runs Maven tests.
8. QA and business owner accept evidence; Security Reviewer checks risks.
9. Release Manager approves or rejects release. The demo does **not** deploy to production.

Copilot custom agents are prompt/persona definitions, not autonomous processes. The Python orchestrator coordinates stages and gates; a human invokes the Copilot agents in VS Code and confirms when each stage is complete. This separation is deliberate and makes the workflow usable without a Copilot API key or unattended agent permissions.

## Prerequisites

- Java 17+
- Maven 3.9+
- Python 3.10+
- Git and a GitHub repository
- VS Code with GitHub Copilot Chat / Agent mode and repository custom-agent support

## Run the Java service

```bash
mvn test
mvn spring-boot:run
```

Example request:

```bash
curl -X POST http://localhost:8080/api/v1/loans/LOAN-778/collateral-coverage \
  -H 'Content-Type: application/json' \
  -d '{"outstandingExposure":800000,"eligibleCollateralValue":1000000,"minimumCoverageRatio":1.10}'
```

Expected result: coverage ratio `1.25`, status `ADEQUATELY_COVERED`.

Try a shortfall:

```bash
curl -X POST http://localhost:8080/api/v1/loans/LOAN-778/collateral-coverage \
  -H 'Content-Type: application/json' \
  -d '{"outstandingExposure":900000,"eligibleCollateralValue":800000,"minimumCoverageRatio":1.10}'
```

Expected status: `REVIEW_REQUIRED`.

## Run the orchestrator

From the repository root:

```bash
python orchestrator/orchestrator.py init --story examples/LOAN-201.md
python orchestrator/orchestrator.py status
python orchestrator/orchestrator.py next
```

`next` tells you which Copilot agent to invoke and the expected artifact. In Copilot Chat, select the named agent from the Agent picker, then paste the corresponding prompt from `.github/prompts/`. When the agent finishes, save its output at the exact path shown by the orchestrator. Then run:

```bash
python orchestrator/orchestrator.py complete requirements
python orchestrator/orchestrator.py complete architecture
python orchestrator/orchestrator.py complete coding
python orchestrator/orchestrator.py test
python orchestrator/orchestrator.py complete testing
python orchestrator/orchestrator.py complete security
python orchestrator/orchestrator.py release-check
```

Each `complete` command pauses for a human approval phrase. The `test` command runs `mvn test` and records the result. You can inspect state with `status`. The workflow state is stored in `.agentic/state.json`.

For a clean repeat, run `python orchestrator/orchestrator.py reset` (this removes only `.agentic/` workflow state, not source files or generated artifacts).

## Agent roster

| Agent | Responsibility | Main output |
|---|---|---|
| `pod-orchestrator` | Stage coordination, dependencies, status, gate enforcement | `.agentic/state.json`, workflow guidance |
| `requirements-agent` | Clarify story, assumptions, acceptance criteria, NFRs, open questions | `artifacts/requirements.md` |
| `architecture-agent` | Domain model, API contract, sequence/data flow, integration and controls | `artifacts/architecture.md` |
| `java-coding-agent` | Implement Spring Boot feature and unit tests | Java source + `artifacts/implementation-notes.md` |
| `qa-testing-agent` | Test strategy, edge cases, automated tests, evidence | `artifacts/test-report.md` |
| `security-review-agent` | Threat/control review, data handling, auth, audit, dependency risks | `artifacts/security-review.md` |
| `release-readiness-agent` | Consolidate evidence and produce release checklist | `artifacts/release-checklist.md` |

## Human-in-the-loop gates

| Gate | Human owner | What must be checked |
|---|---|---|
| Requirements | PO / Business SME | Meaning of eligible collateral, valuation source, threshold, rounding, exceptions |
| Architecture | Solution Architect + Security | API compatibility, source of truth, eventing, resiliency, audit, access controls |
| Code | Developer / Tech Lead | Correctness, maintainability, no secrets, code diff, peer review |
| Test acceptance | QA Lead + Business SME | Positive/negative/boundary tests, evidence, expected business outcome |
| Security | Security / Risk partner | Authentication/authorization, PII/confidential data, audit, threat findings |
| Release | Release Manager / Change approver | CI green, approvals, rollback, monitoring, change record |

## GitHub setup

1. Create a new empty GitHub repository.
2. Unzip this project into the repository root.
3. Commit and push the files.
4. Open the repository in VS Code. Copilot should discover the custom agents under `.github/agents/`.
5. If agents do not appear, update VS Code and GitHub Copilot extensions, reload the window, and check that custom agents are enabled for your Copilot client/organization.
6. Use `@workspace` or the named agent and the prompt files in `.github/prompts/`.

The included GitHub Actions workflow runs Maven tests on pushes and pull requests. It does not deploy. Configure branch protection and required reviews in GitHub repository settings before using this pattern in a real team.

## Important production caveats

This is an educational reference implementation, not a bank-ready service. The sample accepts collateral value and thresholds in the request to keep the example small. A real platform must retrieve authoritative exposure and eligible collateral values from governed systems, enforce entitlement checks, validate valuation freshness/haircuts/currency, persist audit history, use idempotency, emit controlled events, apply maker-checker where required, and pass model/data/security/architecture approvals. Never connect an agent directly to production data or credentials for this demo.


### Artifact templates

The `artifacts/` directory includes starter Markdown templates for all six workflow stages: `requirements.md`, `architecture.md`, `implementation-notes.md`, `test-report.md`, `security-review.md`, and `release-checklist.md`. Ask the corresponding Copilot agent to replace each template with actual analysis and evidence. The orchestrator rejects an untouched template at approval time so placeholders cannot be mistaken for completed work.
