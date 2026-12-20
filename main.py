import argparse
import os
import shutil
import ollama
from generator import clean_code_response, generate_initial_tests
from sandbox import execute_in_sandbox
from repair_agent import run_self_repair_loop
from mutator import audit_mutations
from strengthener import strengthen_test_suite


def run_zero_shot_baseline(target_file: str, baseline_test_file: str, model: str) -> dict:
    """Condition A: Raw zero-shot prompt with NO AST pruning, NO repair loop, NO strengthening."""
    with open(target_file, "r", encoding="utf-8") as f:
        raw_code = f.read()

    module_name = os.path.splitext(os.path.basename(target_file))[0]
    prompt = (
        f"Write pytest unit tests for this Python file "
        f"(import using `from {module_name} import *`):\n\n{raw_code}"
    )
    response = ollama.chat(
    model=model,
    messages=[{"role": "user", "content": prompt}],
    options={"repeat_penalty": 1.15, "num_predict": 1024},
    )
    test_code = clean_code_response(response["message"]["content"])

    with open(baseline_test_file, "w", encoding="utf-8") as f:
        f.write(test_code + "\n")

    sandbox_res = execute_in_sandbox(module_name, baseline_test_file)
    if not sandbox_res["passed"]:
        return {"first_pass": False, "mutation_score": 0.0, "killed": 0, "total": 0}

    mut_res = audit_mutations(target_file, baseline_test_file)
    return {
        "first_pass": True,
        "mutation_score": mut_res["mutation_score"],
        "killed": mut_res["killed"],
        "total": mut_res["total_mutants"],
    }


def main():
    parser = argparse.ArgumentParser(description="AST-Guided Agentic Unit Test & Mutation Auditor")
    parser.add_argument(
        "--target",
        required=True,
        help="Path to target .py file (e.g., benchmarks/order_engine.py)",
    )
    parser.add_argument("--model", default="qwen2.5-coder:3b", help="Ollama model name")
    parser.add_argument("--retries", type=int, default=3, help="Max self-repair iterations")
    parser.add_argument("--threshold", type=float, default=75.0, help="Target mutation score percent")
    args = parser.parse_args()

    # Copy target to working directory temporarily so module imports stay clean
    base_name = os.path.basename(args.target)
    local_target = f"_audit_{base_name}"
    shutil.copyfile(args.target, local_target)

    baseline_test = f"test_baseline_{base_name}"
    pipeline_test = f"test_pipeline_{base_name}"

    try:
        print(f"\n[1/3] Running Condition A (Zero-Shot Baseline) on {args.target}...")
        base_metrics = run_zero_shot_baseline(local_target, baseline_test, args.model)

        print(f"\n[2/3] Running Condition B (AST + Self-Repair Pipeline) on {args.target}...")
        generate_initial_tests(local_target, pipeline_test, model=args.model)
        repair_res = run_self_repair_loop(
            local_target, pipeline_test, max_retries=args.retries, model=args.model
        )

        if not repair_res["success"]:
            print("Pipeline tests failed to stabilize after max retries.")
            return

        mut_res = audit_mutations(local_target, pipeline_test)
        if mut_res["mutation_score"] < args.threshold and mut_res["survivors"]:
            print(
                f"\n[3/3] Score {mut_res['mutation_score']}% < {args.threshold}%. "
                f"Triggering Survivor Strengthener..."
            )
            mut_res = strengthen_test_suite(
                local_target, pipeline_test, mut_res["survivors"], model=args.model
            )

        base_ratio = f"{base_metrics['killed']}/{base_metrics['total']}"
        pipe_ratio = f"{mut_res['killed']}/{mut_res['total_mutants']}"
        base_score = f"{base_metrics['mutation_score']}%"
        pipe_score = f"{mut_res['mutation_score']}%"

        print("\n============================================================")
        print(f" BENCHMARK COMPARISON REPORT: {args.target}")
        print("============================================================")
        print(f"{'Metric':<28} | {'Zero-Shot LLM':<15} | {'Your Pipeline':<15}")
        print("-" * 64)
        print(f"{'Tests Runnable (No Crash)':<28} | {str(base_metrics['first_pass']):<15} | {str(repair_res['success']):<15}")
        print(f"{'Repair Attempts Used':<28} | {'0 (None)':<15} | {str(repair_res['attempts_used']):<15}")
        print(f"{'Mutants Killed / Total':<28} | {base_ratio:<15} | {pipe_ratio:<15}")
        print(f"{'Final Mutation Score':<28} | {base_score:<15} | {pipe_score:<15}")
        print("============================================================\n")
    finally:
        for temp in [local_target, baseline_test]:
            if os.path.exists(temp):
                os.remove(temp)


if __name__ == "__main__":
    main()