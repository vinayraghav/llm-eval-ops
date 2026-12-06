from dataclasses import dataclass
from typing import Callable, List
import time

@dataclass(frozen=True)
class EvalCase:
    case_id: str
    prompt: str
    expected_keywords: List[str]
    max_latency_ms: float

@dataclass
class EvalResult:
    case_id: str
    passed: bool
    score: float
    latency_ms: float
    missing_keywords: List[str]

def run_eval_suite(cases: List[EvalCase], model_fn: Callable[[str], str]) -> dict:
    results: List[EvalResult] = []
    for case in cases:
        start = time.perf_counter()
        output = model_fn(case.prompt)
        latency_ms = (time.perf_counter() - start) * 1000.0

        normalized = output.lower()
        missing = [kw for kw in case.expected_keywords if kw.lower() not in normalized]
        keyword_score = (len(case.expected_keywords) - len(missing)) / max(len(case.expected_keywords), 1)
        passed = (len(missing) == 0) and (latency_ms <= case.max_latency_ms)

        results.append(
            EvalResult(
                case_id=case.case_id,
                passed=passed,
                score=round(keyword_score, 3),
                latency_ms=round(latency_ms, 2),
                missing_keywords=missing,
            )
        )

    pass_rate = sum(1 for r in results if r.passed) / max(len(results), 1)
    return {
        "total": len(results),
        "passed": sum(1 for r in results if r.passed),
        "pass_rate": round(pass_rate, 3),
        "results": [r.__dict__ for r in results],
    }
