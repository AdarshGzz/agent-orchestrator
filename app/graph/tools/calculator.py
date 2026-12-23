import ast
import operator


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _evaluate(node):
    if isinstance(node, ast.Constant):
        if type(node.value) not in (int, float):
            raise ValueError("Only numbers are allowed")
        return node.value

    if isinstance(node, ast.BinOp):
        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported mathematical operation")

        left = _evaluate(node.left)
        right = _evaluate(node.right)

        return operation(left, right)

    if isinstance(node, ast.UnaryOp):
        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported unary operation")

        return operation(_evaluate(node.operand))

    raise ValueError("Invalid mathematical expression")


def calculator(expression: str) -> float:
    """
    Safely evaluate basic mathematical expressions.
    """

    if not expression.strip():
        raise ValueError("Expression cannot be empty")

    try:
        tree = ast.parse(expression, mode="eval")
        return _evaluate(tree.body)

    except ZeroDivisionError:
        raise ValueError("Division by zero is not allowed")

    except SyntaxError:
        raise ValueError("Invalid mathematical expression")