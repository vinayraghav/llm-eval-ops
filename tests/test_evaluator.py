from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}

def test_eval_passes_threshold():
    payload = {
        "min_pass_rate": 1.0,
        "cases": [
            {
                "case_id": "sec-01",
                "prompt": "How to harden a Docker image?",
                "expected_keywords": ["multi-stage", "non-root"],
                "max_latency_ms": 200.0
            }
        ]
    }
    res = client.post("/evaluate", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body["passed"] == 1
    assert body["pass_rate"] == 1.0

def test_eval_blocks_regression():
    payload = {
        "min_pass_rate": 1.0,
        "cases": [
            {
                "case_id": "fail-01",
                "prompt": "Explain Kubernetes scheduling",
                "expected_keywords": ["kube-scheduler", "taints"],
                "max_latency_ms": 200.0
            }
        ]
    }
    res = client.post("/evaluate", json=payload)
    assert res.status_code == 422
