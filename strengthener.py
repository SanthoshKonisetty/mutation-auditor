import ast
import ollama
from generator import clean_code_response
from repair_agent import run_self_repair_loop
from mutator import audit_mutations


def strengthen_test_suite(
    target_file: str,
    test_file: str,
    survivors: list[str],
    model: str = "qwen2.5-coder:3b"
) -> dict:
    if not survivors:
        print("[Strengthener] 0 surviving mutants — skipping strengthening.")
        return audit_mutations(target_file, test_file)

    with open(target_file, "r", encoding="utf-8") as f:
        locked_source = f.read()
    with open(test_file, "r", encoding="utf-8") as f:
        existing_tests = f.read()

    survivor_report = "\n".join(survivors)
    prompt = f"""You are a senior Python verification engineer.
We already have passing tests in '{test_file}', but the following injected bugs (mutants) in '{target_file}' SURVIVED:

LOCKED SOURCE CODE:
{locked_source}

SURVIVING MUTANTS TO KILL:
{survivor_report}

INSTRUCTIONS:
1. 1. Write ONLY 4 to 6 DISTINCT `def test_kill_mutant_...():` functions covering BOTH functions in '{target_file}', specifically testing boundary values, invalid inputs (`pytest.raises`), and empty/edge-case strings from the surviving mutants above.
2. Do NOT repeat imports or old tests—output ONLY the new `def test_...` functions.
3. Return ONLY valid Python code.
"""
    print(f"[Strengthener] Generating targeted boundary tests for {len(survivors)} survivors...")
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        options={"repeat_penalty": 1.2},
    )
    new_tests_code = clean_code_response(response["message"]["content"])

    # Keep only valid new FunctionDef nodes and append them to existing_tests
    try:
        new_tree = ast.parse(new_tests_code)
        new_funcs = [
            ast.unparse(node) for node in new_tree.body
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        ]
    except SyntaxError:
        new_funcs = []

    if new_funcs:
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(existing_tests.rstrip() + "\n\n\n" + "\n\n".join(new_funcs) + "\n")
        run_self_repair_loop(target_file, test_file, max_retries=2, model=model)

    return audit_mutations(target_file, test_file)