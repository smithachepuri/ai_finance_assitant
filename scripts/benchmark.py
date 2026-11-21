#!/usr/bin/env python3
"""
Optional performance benchmark: runs a fixed set of queries and reports latency.
Usage: python scripts/benchmark.py
Requires: .env with a valid LLM API key, and knowledge base built.
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Sample queries covering different agents
SAMPLE_QUERIES = [
    "What is dollar-cost averaging?",
    "What is AAPL trading at?",
    "How do I save for retirement?",
    "Explain Roth IRA vs Traditional IRA",
]


def run_benchmark(num_runs: int = 2) -> None:
    """Run each sample query and report average latency."""
    try:
        from src.workflow import create_assistant
    except Exception as e:
        print(f"Cannot import assistant: {e}")
        print("Ensure .env has a valid LLM API key and dependencies are installed.")
        sys.exit(1)

    print("Creating assistant (first run may load models)...")
    start = time.perf_counter()
    assistant = create_assistant()
    init_time = time.perf_counter() - start
    print(f"  Init time: {init_time:.2f}s\n")

    print(f"Running each of {len(SAMPLE_QUERIES)} queries {num_runs} time(s)...\n")
    results = []

    for query in SAMPLE_QUERIES:
        times = []
        for i in range(num_runs):
            start = time.perf_counter()
            try:
                response = assistant.invoke(query)
                elapsed = time.perf_counter() - start
                times.append(elapsed)
                agent = response.get("agent_name", "?")
                if i == 0:
                    print(f"  [{agent}] {query[:50]}... -> {elapsed:.2f}s")
            except Exception as e:
                elapsed = time.perf_counter() - start
                print(f"  ERROR: {query[:50]}... -> {e}")
        if times:
            avg = sum(times) / len(times)
            results.append((query[:40], avg))

    if results:
        print("\n--- Summary ---")
        total_avg = sum(r[1] for r in results) / len(results)
        print(f"Average latency per query: {total_avg:.2f}s")
        print(f"Total queries: {len(SAMPLE_QUERIES) * num_runs}")


if __name__ == "__main__":
    run_benchmark(num_runs=2)
