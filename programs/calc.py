import ast

_ALLOWED = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Add, ast.Sub,
            ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow,
            ast.USub, ast.UAdd, ast.Constant)


def _eval(expr):
    if len(expr) > 120:
        raise ValueError("too long")
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED):
            raise ValueError("bad node")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, float)):
            raise ValueError("bad constant")
        if isinstance(node, ast.Pow) and isinstance(node.right, ast.Constant):
            if isinstance(node.right.value, (int, float)) and abs(node.right.value) > 999:
                raise ValueError("power too big")
    return eval(compile(tree, "<calc>", "eval"), {"__builtins__": {}}, {})


def run(sh, arg):
    sh.print("Калькулятор PY-DOS. Операторы: + - * / // % ** ( )")
    sh.print("EXIT — выход в оболочку.")
    while True:
        try:
            expr = input("CALC> ").strip()
        except (KeyboardInterrupt, EOFError):
            sh.print("")
            return
        if not expr:
            continue
        if expr.upper() in ("EXIT", "QUIT", "Q"):
            return
        try:
            val = _eval(expr.replace(",", ".").replace("^", "**"))
            if isinstance(val, float) and val.is_integer():
                val = int(val)
            sh.print(f"= {val}")
        except ZeroDivisionError:
            sh.print("Division by zero")
        except Exception:
            sh.print("Syntax error")