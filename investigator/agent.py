from __future__ import annotations

from collections import Counter

from pet_projects.code_issue_investigator.investigator.tools import InvestigationTools


def _extract_keywords(issue: dict) -> list[str]:
    raw_keywords = list(issue.get("keywords", []))
    raw_keywords.extend(issue.get("title", "").replace("-", " ").split())
    return [keyword.strip().lower() for keyword in raw_keywords if keyword.strip()]


class CodeIssueInvestigator:
    def __init__(self) -> None:
        self.tools = InvestigationTools()

    def run(self, issue_id: str) -> dict | None:
        issue = self.tools.get_issue(issue_id)
        if issue is None:
            return None

        steps: list[dict] = []
        keywords = _extract_keywords(issue)

        steps.append(
            {
                "step": 1,
                "tool": "get_issue",
                "input": {"issue_id": issue_id},
                "observation": {
                    "title": issue["title"],
                    "service": issue["service"],
                    "severity": issue["severity"],
                },
            }
        )

        log_matches = self.tools.search_logs(keywords + [issue["service"]], service=issue["service"])
        steps.append(
            {
                "step": 2,
                "tool": "search_logs",
                "input": {"keywords": keywords + [issue["service"]], "service": issue["service"]},
                "observation": {
                    "matches_found": len(log_matches),
                    "top_messages": [log["message"] for log in log_matches[:3]],
                },
            }
        )

        code_keywords = keywords.copy()
        for log in log_matches[:5]:
            exception = log.get("exception", "")
            if exception:
                code_keywords.extend(exception.lower().replace(":", " ").split())

        code_matches = self.tools.search_code(code_keywords + [issue["service"]], service=issue["service"])
        steps.append(
            {
                "step": 3,
                "tool": "search_code",
                "input": {"keywords": code_keywords + [issue["service"]], "service": issue["service"]},
                "observation": {
                    "matches_found": len(code_matches),
                    "top_files": [entry["path"] for entry in code_matches[:5]],
                },
            }
        )

        suspected_files = [entry["path"] for entry in code_matches[:3]]
        common_tags = Counter(
            tag for entry in code_matches[:5] for tag in entry.get("tags", [])
        ).most_common(3)
        exceptions = [log["exception"] for log in log_matches if log.get("exception")]

        root_cause = self._build_root_cause(issue, log_matches, code_matches)
        recommendation = self._build_recommendation(issue, code_matches, log_matches)

        steps.append(
            {
                "step": 4,
                "tool": "synthesize_findings",
                "input": {"log_matches": len(log_matches), "code_matches": len(code_matches)},
                "observation": {
                    "suspected_root_cause": root_cause,
                    "recommendation": recommendation,
                },
            }
        )

        return {
            "issue_id": issue["id"],
            "summary": issue["title"],
            "service": issue["service"],
            "severity": issue["severity"],
            "root_cause_hypothesis": root_cause,
            "suspected_files": suspected_files,
            "log_exceptions": exceptions[:3],
            "common_code_tags": [{"tag": tag, "count": count} for tag, count in common_tags],
            "recommendation": recommendation,
            "steps": steps,
        }

    def _build_root_cause(self, issue: dict, log_matches: list[dict], code_matches: list[dict]) -> str:
        joined_logs = " ".join(log.get("message", "") + " " + log.get("exception", "") for log in log_matches).lower()
        joined_code = " ".join(entry.get("snippet", "") for entry in code_matches).lower()

        if "none" in joined_logs or "attributeerror" in joined_logs:
            return "A missing null check is likely causing an object access failure in the request path."
        if "permission" in joined_logs or "403" in joined_logs:
            return "Authorization logic or role mapping is likely rejecting a valid user flow."
        if "timeout" in joined_logs:
            return "A slow downstream dependency or missing timeout handling is likely causing request timeouts."
        if "cache" in joined_code:
            return "The failure likely originates in cache invalidation or stale cache reads."
        return f"The issue likely originates in the {issue['service']} code path touched by the matched files."

    def _build_recommendation(self, issue: dict, code_matches: list[dict], log_matches: list[dict]) -> str:
        if any("none" in log.get("exception", "").lower() for log in log_matches):
            return "Add input validation and null checks before dereferencing the request-dependent object."
        if any("403" in log.get("message", "") for log in log_matches):
            return "Review authorization middleware and ensure the required role is mapped before the protected action."
        if any("timeout" in log.get("message", "").lower() for log in log_matches):
            return "Add timeout guards, instrument the downstream call latency, and verify retry behavior."
        if code_matches:
            return f"Start by reviewing {code_matches[0]['path']} and add targeted tests around the failing flow."
        return f"Instrument the {issue['service']} request path and reproduce the bug with debug logs enabled."
