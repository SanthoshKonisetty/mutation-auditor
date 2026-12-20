import ast

def extract_functions(file_path: str) -> list[dict]:
    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    tree = ast.parse(source)
    functions = []

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            args = [arg.arg for arg in node.args.args]
            signature = f"def {node.name}({', '.join(args)}):"
            docstring = ast.get_docstring(node) or "No docstring."
            raw_code = ast.get_source_segment(source, node)

            functions.append({
                "name": node.name,
                "signature": signature,
                "docstring": docstring,
                "code": raw_code
            })

    return functions

if __name__ == "__main__":
    extracted = extract_functions("sample_target.py")
    for fn in extracted:
        print("FOUND:", fn["signature"], "| DOC:", fn["docstring"])