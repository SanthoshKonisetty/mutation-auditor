import ast
import copy
import os
import shutil
from sandbox import execute_in_sandbox

CMP_SWAPS = {
    ast.Lt: ast.LtE,
    ast.LtE: ast.Lt,
    ast.Gt: ast.GtE,
    ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
}

BINOP_SWAPS = {
    ast.Add: ast.Sub,
    ast.Sub: ast.Add,
    ast.Mult: ast.Div,
    ast.Div: ast.Mult,
}

def generate_mutant_specs(tree: ast.AST) -> list[dict]:
    specs = []
    for idx, node in enumerate(ast.walk(tree)):
        if isinstance(node, ast.Compare):
            for op_i, op in enumerate(node.ops):
                if type(op) in CMP_SWAPS:
                    specs.append({
                        "idx": idx,
                        "kind": "cmp",
                        "op_i": op_i,
                        "new_cls": CMP_SWAPS[type(op)],
                        "line": getattr(node, "lineno", "?")
                    })
        elif isinstance(node, ast.BinOp) and type(node.op) in BINOP_SWAPS:
            specs.append({
                "idx": idx,
                "kind": "binop",
                "new_cls": BINOP_SWAPS[type(node.op)],
                "line": getattr(node, "lineno", "?")
            })
        elif isinstance(node, ast.BoolOp):
            new_cls = ast.Or if isinstance(node.op, ast.And) else ast.And
            specs.append({
                "idx": idx,
                "kind": "boolop",
                "new_cls": new_cls,
                "line": getattr(node, "lineno", "?")
            })
        elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
            specs.append({
                "idx": idx,
                "kind": "bool_const",
                "new_val": not node.value,
                "line": getattr(node, "lineno", "?")
            })
    return specs

def audit_mutations(target_file: str, test_file: str) -> dict:
    module_name = target_file.replace(".py", "")
    with open(target_file, "r", encoding="utf-8") as f:
        original_code = f.read()

    backup_path = target_file + ".orig.bak"
    shutil.copyfile(target_file, backup_path)

    tree = ast.parse(original_code)
    specs = generate_mutant_specs(tree)
    killed, survived = 0, 0
    survivor_details = []

    try:
        for m_id, spec in enumerate(specs, 1):
            mutated_tree = copy.deepcopy(tree)
            for idx, node in enumerate(ast.walk(mutated_tree)):
                if idx == spec["idx"]:
                    if spec["kind"] == "cmp":
                        node.ops[spec["op_i"]] = spec["new_cls"]()
                    elif spec["kind"] == "binop":
                        node.op = spec["new_cls"]()
                    elif spec["kind"] == "boolop":
                        node.op = spec["new_cls"]()
                    elif spec["kind"] == "bool_const":
                        node.value = spec["new_val"]

            with open(target_file, "w", encoding="utf-8") as f:
                f.write(ast.unparse(mutated_tree))

            res = execute_in_sandbox(module_name, test_file, timeout_sec=3)
            if not res["passed"]:
                killed += 1
            else:
                survived += 1
                survivor_details.append(f"Mutant #{m_id} ({spec['kind']} at line {spec['line']}) SURVIVED")
    finally:
        shutil.copyfile(backup_path, target_file)
        os.remove(backup_path)

    total = killed + survived
    score = round((killed / total) * 100, 2) if total > 0 else 0.0
    return {
        "total_mutants": total,
        "killed": killed,
        "survived": survived,
        "mutation_score": score,
        "survivors": survivor_details
    }

if __name__ == "__main__":
    report = audit_mutations("sample_target.py", "test_sample_target.py")
    print("=== MUTATION AUDIT REPORT ===")
    print(f"Total Mutants : {report['total_mutants']}")
    print(f"Killed        : {report['killed']}")
    print(f"Survived      : {report['survived']}")
    print(f"Mutation Score: {report['mutation_score']}%")
    for s in report["survivors"]:
        print(" ->", s)