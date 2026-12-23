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

MAX_EXPRESSION_LENGTH = 100
MAX_ABSOLUTE_VALUE = 1_000_000_000
MAX_EXPONENT = 10


def _validate_number(value):
    if type(value) not in (int, float):
        raise ValueError("Only numbers are allowed")

    if abs(value) > MAX_ABSOLUTE_VALUE:
        raise ValueError("Number exceeds allowed limit")

    return value


def _evaluate(node):
    if isinstance(node, ast.Constant):
        return _validate_number(node.value)

    if isinstance(node, ast.BinOp):
        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported mathematical operation")

        left = _evaluate(node.left)
        right = _evaluate(node.right)

        if isinstance(node.op, ast.Pow):
            if abs(right) > MAX_EXPONENT:
                raise ValueError("Exponent exceeds allowed limit")

        result = operation(left, right)

        return _validate_number(result)

    if isinstance(node, ast.UnaryOp):
        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported unary operation")

        result = operation(_evaluate(node.operand))

        return _validate_number(result)

    raise ValueError("Invalid mathematical expression")


def calculator(expression: str) -> float:
    """
    Evaluate restricted mathematical expressions.
    """

    if not expression.strip():
        raise ValueError("Expression cannot be empty")

    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise ValueError("Expression exceeds allowed length")

    try:
        tree = ast.parse(expression, mode="eval")
        return _evaluate(tree.body)

    except ZeroDivisionError:
        raise ValueError("Division by zero is not allowed")

    except SyntaxError:
        raise ValueError("Invalid mathematical expression")

    except OverflowError:
        raise ValueError("Calculation exceeds allowed limits")