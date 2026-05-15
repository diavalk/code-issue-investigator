# Code Issue Investigator

Standalone pet project for demonstrating an agentic application.

This app takes a bug report, uses a small toolset over local issue/log/code data,
and returns:

- investigation steps
- suspected root cause
- impacted files
- recommended fix

## Run

From the backend workspace root:

```bash
source .venv/bin/activate
uvicorn pet_projects.code_issue_investigator.app:app --reload --port 8010
```

## Test

```bash
curl -X POST "http://127.0.0.1:8010/investigate" \
  -H "Content-Type: application/json" \
  -d '{"issue_id":"ISSUE-1001"}'
```

Available sample issue ids:

- `ISSUE-1001`
- `ISSUE-1002`
- `ISSUE-1003`

## Why this is agentic

The app does not just return a static answer. It:

1. inspects the issue
2. chooses which tool to run next
3. searches logs
4. searches code
5. builds a final hypothesis from gathered evidence

It uses a simple planner with explicit tool calls and step traces so the flow is easy to explain in interviews.
