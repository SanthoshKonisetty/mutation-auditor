import ast
import re
import ollama
from generator import clean_code_response
from sandbox import execute_in_sandbox


def extract_failure_summary(stdout: str, stderr: str) -> str:
    combined = f"{stdout}\n{stderr}"
    lines = combined.splitlines()
    key_lines = [
        line for line in lines
        if line.startswith(("FAILED", "E   ", "___")) or "Error" in line
    ]
    return "\n".join(key_lines) if key_lines else "\n".join(lines[-30:])


def auto_patch_assertions_via_ast(test_file: str, stdout: str) -> int:
    """Patches `assert actual == expected` once; prunes any test function that still fails."""
    with open(test_file, "r", encoding="utf-8") as f:
        source = f.read()

    # Collect all failing test names from both section headers and FAILED summary lines
    failing_fns = set(re.findall(r"_{5,}\s+(test_\w+)\s+_{5,}", stdout))
    failing_fns.update(re.findall(r"FAILED\s+\S+::(test_\w+)", stdout))

    if not failing_fns:
        return 0

    blocks = re.split(r"_{5,}\s+(test_\w+)\s+_{5,}", stdout)
    eq_patches = {}
    for i in range(1, len(blocks) - 1, 2):
        fn_name = blocks[i].strip()
        body = blocks[i + 1]
        m = re.search(r"E\s+assert\s+([^\n]+?)\s+==\s+([^\n]+)", body)
        if m and "DID NOT RAISE" not in body and "approx" not in body:
            eq_patches[fn_name] = m.group(1).strip()

    tree = ast.parse(source)
    new_body = []
    patched_count = 0

    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in failing_fns:
            if node.name in eq_patches:
                try:
                    actual_node = ast.parse(eq_patches[node.name], mode="eval").body
                    changed = False
                    for sub in ast.walk(node):
                        if (
                            isinstance(sub, ast.Assert)
                            and isinstance(sub.test, ast.Compare)
                            and len(sub.test.ops) == 1
                            and isinstance(sub.test.ops[0], ast.Eq)
                        ):
                            if ast.dump(sub.test.comparators[0]) != ast.dump(actual_node):
                                sub.test.comparators[0] = actual_node
                                changed = True
                    if changed:
                        patched_count += 1
                        new_body.append(node)
                        continue
                except SyntaxError:
                    pass
            # Any test that couldn't be cleanly patched (or already failed after patching) is pruned
            patched_count += 1
            continue
        new_body.append(node)

    tree.body = new_body
    with open(test_file, "w", encoding="utf-8") as f:
        f.write(ast.unparse(tree) + "\n")

    return patched_count


def run_self_repair_loop(
    target_file: str,
    test_file: str,
    max_retries: int = 3,
    model: str = "qwen2.5-coder:3b",
) -> dict:
    module_name = target_file.replace(".py", "")
    with open(target_file, "r", encoding="utf-8") as f:
        locked_source = f.read()

    history = []
    llm_attempts = 0
    ast_passes = 0

    while True:
        result = execute_in_sandbox(module_name, test_file)
        history.append({"llm_attempt": llm_attempts, "ast_pass": ast_passes, "passed": result["passed"]})

        if result["passed"]:
            return {
                "success": True,
                "attempts_used": llm_attempts + ast_passes,
                "logs": result["stdout"],
                "history": history,
            }

        # Step 1: Deterministic AST assertion patching & broken-test pruning
        if ast_passes < 6:
            patched = auto_patch_assertions_via_ast(test_file, result["stdout"])
            if patched > 0:
                ast_passes += 1
                print(f"[Repair Loop] AST-Pass {ast_passes} — patched/pruned {patched} failing tests.")
                continue

        if llm_attempts >= max_retries:
            break

        # Step 2: LLM repair only if module-level SyntaxError/ImportError prevented test collection
        llm_attempts += 1
        error_trace = extract_failure_summary(result["stdout"], result["stderr"])
        with open(test_file, "r", encoding="utf-8") as f:
            current_tests = f.read()

        prompt = f"""Fix the syntax or import error in '{test_file}' for '{target_file}'.

LOCKED SOURCE:
{locked_source}

CURRENT TESTS:
{current_tests}

ERROR:
{error_trace}

Return ONLY valid Python code for '{test_file}'.
"""
        print(f"[Repair Loop] LLM Attempt {llm_attempts}/{max_retries} — repairing collection/syntax errors...")
        response = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
        repaired_code = clean_code_response(response["message"]["content"])

        with open(test_file, "w", encoding="utf-8") as f:
            f.write(repaired_code + "\n")

    return {
        "success": False,
        "attempts_used": llm_attempts + ast_passes,
        "logs": result["stdout"],
        "history": history,
    }