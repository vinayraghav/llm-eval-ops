# LLM Eval & Regression Gate (`llm-eval-ops`)

A lightweight FastAPI service and deterministic evaluation harness designed to gate model/prompt changes inside CI/CD pipelines.

## Problem & Architecture
Model updates frequently introduce silent regressions in latency or factual constraint adherence. This service exposes a `/evaluate` endpoint that runs reproducible test cases against a target inference callable, enforces latency SLAs and keyword/constraint coverage, and returns HTTP `422` to fail CI/CD deployment gates when pass rates drop below configured thresholds.

## Stack
- **API & Validation:** Python 3.11, FastAPI, Pydantic v2
- **Testing & CI/CD:** Pytest, GitHub Actions automated workflow
- **Packaging:** Multi-step slim Dockerfile running as a non-root user

## Quickstart
```bash
pip install -r requirements.txt
pytest -v
uvicorn app.main:app --reload
