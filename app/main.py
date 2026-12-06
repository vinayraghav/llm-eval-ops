from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
from app.evaluator import EvalCase, run_eval_suite

app = FastAPI(title="LLM Eval & Regression Gate", version="1.0.0")

class CaseInput(BaseModel):
    case_id: str
    prompt: str
    expected_keywords: List[str]
    max_latency_ms: float = Field(default=500.0, gt=0)

class EvalRequest(BaseModel):
    min_pass_rate: float = Field(default=1.0, ge=0.0, le=1.0)
    cases: List[CaseInput]

def deterministic_reference_model(prompt: str) -> str:
    p = prompt.lower()
    if "docker" in p:
        return "Use multi-stage builds and non-root users to minimize container attack surface."
    if "ci/cd" in p or "pipeline" in p:
        return "Run automated unit tests, linting, and deterministic evaluation gates before deployment."
    return "Reproducible execution verified."

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/evaluate")
def evaluate(payload: EvalRequest):
    cases = [EvalCase(**c.model_dump()) for c in payload.cases]
    report = run_eval_suite(cases, deterministic_reference_model)
    if report["pass_rate"] < payload.min_pass_rate:
        raise HTTPException(status_code=422, detail={"message": "Regression threshold breached", "report": report})
    return report
