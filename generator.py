import ast
import re
import ollama
from extractor import extract_functions

def clean_code_response(raw_text: str) -> str:
    match = re.search(r"```(?:python)?\n(.*?)```", raw_text, re.DOTALL)
    return match.group(1).strip() if match else raw_text.strip()

def is_valid_python(code_str: str) -> tuple[bool, str]:
    try:
        ast.parse(code_str)
        return True, ""
    except SyntaxError as e:
        return False, f"SyntaxError at line {e.lineno}: {e.msg}"

def generate_initial_tests(target_file: str, output_test_file: str, model: str = "qwen2.5-coder:3b") -> str:
    functions = extract_functions(target_file)
    module_name = target_file.replace(".py", "")

    blueprints = "\n\n".join(
        f"Function: {fn['signature']}\nDocstring: {fn['docstring']}\nImplementation:\n{fn['code']}"
        for fn in functions
    )

    prompt = f"""You are a senior Python QA & Verification Engineer.
Write an exhaustive pytest unit test suite for '{module_name}.py'.

Target Functions:
{blueprints}

Requirements:
1. Start with: import pytest and from {module_name} import *
2. For every function, write separate test functions (def test_...) covering:
   - Standard happy-path inputs
   - Exact boundary conditions (e.g., 0, 100, empty strings, single characters)
   - Invalid inputs that raise exceptions (use `with pytest.raises(...):`)
3. Every test MUST contain concrete `assert` statements checking exact return values.
4. Output ONLY valid Python code. No explanations outside code blocks.
"""
    response = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
    test_code = clean_code_response(response["message"]["content"])

    with open(output_test_file, "w", encoding="utf-8") as f:
        f.write(test_code + "\n")
    return test_code

if __name__ == "__main__":
    generate_initial_tests("sample_target.py", "test_sample_target.py")
    print("Generated test_sample_target.py. Run `pytest -v` to inspect.")