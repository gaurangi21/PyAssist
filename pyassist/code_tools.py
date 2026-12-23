"""Explain and check Python syntax without executing submitted code."""
import ast


def explain_code(source):
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return {"error": f"Syntax error on line {error.lineno}: {error.msg}", "steps": []}
    steps = []
    for node in tree.body:
        line = getattr(node, "lineno", 1)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = [a.arg for a in node.args.posonlyargs + node.args.args]
            desc = f"Defines the function {node.name} with parameters {', '.join(args) or 'none'}."
        elif isinstance(node, ast.ClassDef):
            desc = f"Defines a class named {node.name}."
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            desc = f"Loops over {ast.unparse(node.iter)} and assigns each item to {ast.unparse(node.target)}."
        elif isinstance(node, ast.While):
            desc = f"Repeats while {ast.unparse(node.test)} is true."
        elif isinstance(node, ast.If):
            desc = f"Checks whether {ast.unparse(node.test)} is true and chooses a branch."
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            desc = f"Assigns or updates a value with {ast.unparse(node).splitlines()[0][:110]}."
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            desc = f"Imports names using {ast.unparse(node)}."
        elif isinstance(node, ast.Return):
            desc = "Returns a value from the function."
        elif isinstance(node, ast.Expr):
            desc = f"Evaluates {ast.unparse(node.value)[:110]}."
        else:
            desc = f"Uses a {type(node).__name__} statement."
        steps.append({"line": line, "description": desc})
    return {"error": None, "steps": steps}


def debug_code(source):
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return [{"line": error.lineno or 1, "kind": "Syntax error",
                 "message": error.msg, "hint": "Check the highlighted line and the preceding line for missing punctuation or indentation."}]
    findings = []
    def add(node, kind, message, hint):
        findings.append({"line": getattr(node, "lineno", 1), "kind": kind, "message": message, "hint": hint})
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            if isinstance(node.right, ast.Constant) and type(node.right.value) in (int, float) and node.right.value == 0:
                add(node, "Division by zero", "The divisor is the literal zero.", "Check the divisor before dividing.")
        if isinstance(node, ast.Subscript) and isinstance(node.value, (ast.List, ast.Tuple)):
            index = node.slice
            if isinstance(index, ast.Constant) and type(index.value) is int:
                if not -len(node.value.elts) <= index.value < len(node.value.elts):
                    add(node, "Index error", "This index is outside the literal sequence.", "Use an index within the sequence length.")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for default in node.args.defaults + [v for v in node.args.kw_defaults if v is not None]:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    add(default, "Mutable default", "This default object is shared across calls.", "Use None as the default and create a fresh collection inside the function.")
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            add(node, "Broad exception handler", "A bare except catches every exception.", "Catch the specific exception expected by the code.")
    return sorted(findings, key=lambda f: f["line"])
