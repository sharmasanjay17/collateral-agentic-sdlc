#!/usr/bin/env python3
"""Human-supervised workflow orchestrator for the Collateral Coverage demo.

This coordinates work performed by GitHub Copilot custom agents in the IDE.
It does not call a model, push code, merge PRs, or deploy infrastructure.
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_DIR = ROOT / ".agentic"
STATE_FILE = STATE_DIR / "state.json"
STAGES = [
    {"id": "requirements", "agent": "requirements-agent", "artifact": "artifacts/requirements.md", "gate": "Product Owner / Business SME approval", "prompt": ".github/prompts/01-clarify-requirements.prompt.md", "human": "Confirm eligible collateral definition, valuation freshness/haircuts, threshold ownership, rounding and exception policy."},
    {"id": "architecture", "agent": "architecture-agent", "artifact": "artifacts/architecture.md", "gate": "Solution Architect + Security approval", "prompt": ".github/prompts/02-design-architecture.prompt.md", "human": "Approve API/domain boundaries, source of truth, controls, resiliency, audit and integration decisions."},
    {"id": "coding", "agent": "java-coding-agent", "artifact": "artifacts/implementation-notes.md", "gate": "Developer / Tech Lead code review", "prompt": ".github/prompts/03-implement-feature.prompt.md", "human": "Inspect git diff, check correctness/security, run tests and own the commit/PR."},
    {"id": "testing", "agent": "qa-testing-agent", "artifact": "artifacts/test-report.md", "gate": "QA Lead + Business SME acceptance", "prompt": ".github/prompts/04-test-feature.prompt.md", "human": "Review actual test evidence, edge cases, business outcomes and unresolved defects."},
    {"id": "security", "agent": "security-review-agent", "artifact": "artifacts/security-review.md", "gate": "Security / Technology Risk disposition", "prompt": ".github/prompts/05-security-review.prompt.md", "human": "Resolve findings or record explicit risk-owner acceptance; an agent cannot accept risk."},
    {"id": "release", "agent": "release-readiness-agent", "artifact": "artifacts/release-checklist.md", "gate": "Release Manager Go / No-Go", "prompt": ".github/prompts/06-release-readiness.prompt.md", "human": "Confirm approvals, CI, rollback, monitoring and change record. This demo never deploys."},
]

def now(): return datetime.now(timezone.utc).isoformat()
def load_state():
    if not STATE_FILE.exists():
        raise SystemExit("Workflow not initialized. Run: python orchestrator/orchestrator.py init --story examples/LOAN-201.md")
    return json.loads(STATE_FILE.read_text())
def save_state(s):
    STATE_DIR.mkdir(exist_ok=True)
    s["updated_at"] = now()
    STATE_FILE.write_text(json.dumps(s, indent=2) + "\n")
def stage_for(name):
    for x in STAGES:
        if x["id"] == name: return x
    raise SystemExit(f"Unknown stage '{name}'. Valid stages: {', '.join(x['id'] for x in STAGES)}")
def is_approved(s, stage): return bool(s["stages"].get(stage, {}).get("approved_at"))
def cmd_init(args):
    story = (ROOT / args.story).resolve()
    if not story.exists(): raise SystemExit(f"Story file not found: {story}")
    STATE_DIR.mkdir(exist_ok=True)
    (ROOT / "artifacts").mkdir(exist_ok=True)
    state = {"issue": args.issue or story.stem, "story": str(story.relative_to(ROOT)), "created_at": now(), "updated_at": now(), "stages": {x['id']: {"status": "pending", "approved_at": None, "approved_by": None} for x in STAGES}}
    save_state(state)
    print(f"Initialized workflow for {state['issue']} using {state['story']}")
    print("Next: python orchestrator/orchestrator.py next")
def cmd_status(_):
    s = load_state(); print(f"Issue: {s['issue']} | Story: {s['story']} | Updated: {s['updated_at']}")
    for x in STAGES:
        st = s['stages'][x['id']]
        exists = (ROOT / x['artifact']).exists()
        status = "APPROVED" if st.get('approved_at') else ("ARTIFACT READY - approval pending" if exists else st['status'].upper())
        print(f"{x['id']:<14} {status:<30} artifact={x['artifact']}")
def cmd_next(_):
    s = load_state()
    for i, x in enumerate(STAGES):
        if not is_approved(s, x['id']):
            if i and not is_approved(s, STAGES[i-1]['id']):
                print(f"BLOCKED: complete and approve {STAGES[i-1]['id']} first."); return
            print(f"NEXT STAGE: {x['id']} | Invoke Copilot agent: {x['agent']}")
            print(f"Prompt file: {x['prompt']}")
            print(f"Expected artifact: {x['artifact']}")
            print(f"Human gate: {x['gate']}")
            print(f"Human must verify: {x['human']}")
            print("After the agent finishes, save the artifact at the exact path and run:")
            print(f"  python orchestrator/orchestrator.py complete {x['id']} --approver \"Your Name / Role\"")
            return
    print("All stages approved. Review release-checklist.md and follow your organization's change process.")
def cmd_complete(args):
    s = load_state(); x = stage_for(args.stage)
    idx = STAGES.index(x)
    if idx and not is_approved(s, STAGES[idx-1]['id']):
        raise SystemExit(f"Cannot complete {x['id']}: {STAGES[idx-1]['id']} is not approved.")
    artifact = ROOT / x['artifact']
    if not artifact.exists() or artifact.stat().st_size < 40:
        raise SystemExit(f"Expected a substantive artifact at {x['artifact']}. Ask the Copilot agent to create it first.")
    artifact_text = artifact.read_text(encoding="utf-8")
    if "TEMPLATE — Replace this content" in artifact_text:
        raise SystemExit(f"{x['artifact']} is still an untouched starter template. Ask the Copilot agent to replace it with actual analysis/evidence before approval.")
    if x['id'] == 'testing':
        raise SystemExit("Run 'python orchestrator/orchestrator.py test' first. Testing stage can be approved only after Maven succeeds.")
    if x['id'] == 'release':
        raise SystemExit("Use 'release-check' to verify all preceding approvals and produce final Go/No-Go gate.")
    phrase = f"APPROVE {x['id'].upper()} {s['issue']}"
    print(f"Human gate: {x['gate']}")
    print(f"Review: {artifact.relative_to(ROOT)}")
    print(f"To record approval, type exactly: {phrase}")
    entered = input("> ").strip()
    if entered != phrase: raise SystemExit("Approval not recorded. Workflow remains at this gate.")
    approved_at = now()
    s['stages'][x['id']] = {"status": "approved", "approved_at": approved_at, "approved_by": args.approver}
    with artifact.open("a", encoding="utf-8") as handle:
        handle.write(f"\n\n---\n## Human approval record\n- Stage: {x['id']}\n- Approver: {args.approver}\n- Decision: APPROVED\n- Recorded at (UTC): {approved_at}\n")
    save_state(s); print(f"Recorded {x['id']} approval by {args.approver} and appended it to {x['artifact']}.")
    print("Next: python orchestrator/orchestrator.py next")
def cmd_test(_):
    s = load_state()
    if not is_approved(s, 'coding'): raise SystemExit("Coding gate must be approved before test execution.")
    print("Running Maven tests...")
    result = subprocess.run(["mvn", "--batch-mode", "--no-transfer-progress", "test"], cwd=ROOT)
    s['test_run'] = {"at": now(), "command": "mvn --batch-mode --no-transfer-progress test", "exit_code": result.returncode}
    save_state(s)
    if result.returncode: raise SystemExit("Maven tests FAILED. Route failures to the developer; fix and rerun.")
    print("Maven tests PASSED. QA agent must still write artifacts/test-report.md; human QA acceptance remains mandatory.")
def cmd_release_check(_):
    s = load_state()
    required = ['requirements','architecture','coding','testing','security']
    missing = [x for x in required if not is_approved(s, x)]
    if missing: raise SystemExit("Release gate BLOCKED. Missing approvals: " + ", ".join(missing))
    if s.get('test_run', {}).get('exit_code') != 0: raise SystemExit("Release gate BLOCKED: latest Maven test run is not green.")
    x = stage_for('release'); artifact = ROOT / x['artifact']
    if not artifact.exists(): raise SystemExit("Ask release-readiness-agent to create artifacts/release-checklist.md first.")
    print("All workflow approvals and test evidence are present.")
    print(f"Review {x['artifact']} and verify all checklist items. This command does not authorize deployment.")
    phrase = f"GO {s['issue']}" 
    print(f"Release Manager must type exactly '{phrase}' to record a GO decision; any other response records NO-GO.")
    entered = input("> ").strip()
    s['stages']['release'] = {"status": "go" if entered == phrase else "no-go", "approved_at": now(), "approved_by": "Release Manager", "decision": "GO" if entered == phrase else "NO-GO"}
    save_state(s)
    print(f"Recorded {s['stages']['release']['decision']}. No deployment was performed.")
def cmd_reset(_):
    if STATE_FILE.exists(): STATE_FILE.unlink()
    try: STATE_DIR.rmdir()
    except OSError: pass
    print("Workflow state reset. Source files and artifacts were not deleted.")
def main():
    p=argparse.ArgumentParser(description="Human-supervised Copilot SDLC orchestrator")
    sub=p.add_subparsers(dest='cmd', required=True)
    q=sub.add_parser('init'); q.add_argument('--story', default='examples/LOAN-201.md'); q.add_argument('--issue', default=None); q.set_defaults(func=cmd_init)
    q=sub.add_parser('status'); q.set_defaults(func=cmd_status)
    q=sub.add_parser('next'); q.set_defaults(func=cmd_next)
    q=sub.add_parser('complete'); q.add_argument('stage'); q.add_argument('--approver', default='Human reviewer'); q.set_defaults(func=cmd_complete)
    q=sub.add_parser('test'); q.set_defaults(func=cmd_test)
    q=sub.add_parser('release-check'); q.set_defaults(func=cmd_release_check)
    q=sub.add_parser('reset'); q.set_defaults(func=cmd_reset)
    args=p.parse_args(); args.func(args)
if __name__ == '__main__': main()
