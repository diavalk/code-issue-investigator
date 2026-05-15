from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from pet_projects.code_issue_investigator.investigator.agent import CodeIssueInvestigator

app = FastAPI(title="Code Issue Investigator")
investigator = CodeIssueInvestigator()


class InvestigationRequest(BaseModel):
    issue_id: str = Field(..., min_length=1)


@app.get("/")
async def root():
    return {"message": "code issue investigator is running"}


@app.post("/investigate")
async def investigate(request: InvestigationRequest):
    result = investigator.run(request.issue_id)
    if result is None:
        raise HTTPException(status_code=404, detail="issue not found")
    return result
