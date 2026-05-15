from __future__ import annotations

from pet_projects.code_issue_investigator.investigator.data_loader import (
    load_code_index,
    load_issues,
    load_logs,
)


class InvestigationTools:
    def __init__(self) -> None:
        self.issues = load_issues()
        self.logs = load_logs()
        self.code_index = load_code_index()

    def get_issue(self, issue_id: str) -> dict | None:
        return next((issue for issue in self.issues if issue["id"] == issue_id), None)

    def search_logs(self, keywords: list[str], service: str | None = None) -> list[dict]:
        lowered = [keyword.lower() for keyword in keywords if keyword]
        matches = []
        for log in self.logs:
            if service and log.get("service") != service:
                continue
            haystack = " ".join(
                [
                    log.get("service", ""),
                    log.get("level", ""),
                    log.get("message", ""),
                    log.get("exception", ""),
                ]
            ).lower()
            if any(keyword in haystack for keyword in lowered):
                matches.append(log)
        return matches

    def search_code(self, keywords: list[str], service: str | None = None) -> list[dict]:
        lowered = [keyword.lower() for keyword in keywords if keyword]
        matches = []
        for entry in self.code_index:
            if service and not entry.get("path", "").startswith(f"services/{service.split('-')[0]}/"):
                continue
            haystack = " ".join(
                [
                    entry.get("path", ""),
                    entry.get("module", ""),
                    entry.get("snippet", ""),
                    " ".join(entry.get("tags", [])),
                ]
            ).lower()
            if any(keyword in haystack for keyword in lowered):
                matches.append(entry)
        return matches
