import sys


class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("Cannot pop from an empty stack")
        return self.items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("Cannot peek at an empty stack")
        return self.items[-1]

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)


class ExpressionError(Exception):
    pass


PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "neg": 3, "^": 4}

RIGHT_ASSOCIATIVE = {"^", "neg"}


def is_number(token):
    return isinstance(token, float)


def tokenize(expression):
    tokens = []
    i = 0

    while i < len(expression):
        ch = expression[i]

        if ch == " ":
            i += 1

        elif ch.isdigit() or ch == ".":
            start = i
            while i < len(expression) and (expression[i].isdigit() or expression[i] == "."):
                i += 1
            text = expression[start:i]
            try:
                tokens.append(float(text))
            except ValueError:
                raise ExpressionError(f"Invalid number: '{text}'")

        elif ch in "+-":
            previous = tokens[-1] if tokens else None
            is_sign = previous is None or (previous != ")" and not is_number(previous))

            if not is_sign:
                tokens.append(ch)
            elif ch == "-":
                tokens.append("neg")
            i += 1

        elif ch in "*/^()":
            tokens.append(ch)
            i += 1

        else:
            raise ExpressionError(f"Invalid character: '{ch}'")

    return tokens


def infix_to_postfix(tokens):
    output = []
    operators = Stack()

    for token in tokens:
        if is_number(token):
            output.append(token)

        elif token == "(":
            operators.push(token)

        elif token == ")":
            while not operators.is_empty() and operators.peek() != "(":
                output.append(operators.pop())
            if operators.is_empty():
                raise ExpressionError("Mismatched parentheses: extra ')'")
            operators.pop()

        elif token == "neg":
            operators.push(token)

        else:
            while not operators.is_empty() and operators.peek() != "(":
                top = operators.peek()
                top_runs_first = (
                    PRECEDENCE[top] > PRECEDENCE[token]
                    or (PRECEDENCE[top] == PRECEDENCE[token]
                        and token not in RIGHT_ASSOCIATIVE)
                )
                if not top_runs_first:
                    break
                output.append(operators.pop())
            operators.push(token)

    while not operators.is_empty():
        top = operators.pop()
        if top == "(":
            raise ExpressionError("Mismatched parentheses: missing ')'")
        output.append(top)

    return output


def apply_operator(operator, left, right):
    if operator == "+":
        return left + right
    if operator == "-":
        return left - right
    if operator == "*":
        return left * right
    if operator == "/":
        if right == 0:
            raise ExpressionError("Division by zero")
        return left / right
    if operator == "^":
        try:
            result = left ** right
        except ZeroDivisionError:
            raise ExpressionError("Division by zero")
        except OverflowError:
            raise ExpressionError("Result is too large")
        if isinstance(result, complex):
            raise ExpressionError("Result is not a real number")
        return result


def evaluate_postfix(postfix):
    operands = Stack()

    for token in postfix:
        if is_number(token):
            operands.push(token)

        elif token == "neg":
            if operands.is_empty():
                raise ExpressionError("Missing operand")
            operands.push(-operands.pop())

        else:
            if operands.size() < 2:
                raise ExpressionError("Missing operand")
            right = operands.pop()
            left = operands.pop()
            operands.push(apply_operator(token, left, right))

    if operands.size() != 1:
        raise ExpressionError("Invalid expression")
    return operands.pop()


def format_number(number):
    if number == int(number) and abs(number) < 1e15:
        return str(int(number))
    return str(round(number, 10))


def postfix_to_string(postfix):
    parts = []
    for token in postfix:
        parts.append(format_number(token) if is_number(token) else token)
    return " ".join(parts)


def evaluate(expression):
    tokens = tokenize(expression)
    if not tokens:
        raise ExpressionError("Expression is empty")
    postfix = infix_to_postfix(tokens)
    return evaluate_postfix(postfix)


VALID_TESTS = [
    ("3 + 4", 7),
    ("10 - 6", 4),
    ("6 * 7", 42),
    ("20 / 4", 5),
    ("2 ^ 3", 8),
    ("3 + 4 * 2", 11),
    ("10 - 4 - 3", 3),
    ("100 / 10 / 2", 5),
    ("2 ^ 3 ^ 2", 512),
    ("2 * 3 ^ 2", 18),
    ("(3 + 4) * 2", 14),
    ("((2 + 3) * (4 - 1)) / 5", 3),
    ("2 * (3 + (4 - 1)) ^ 2", 72),
    ("1.5 + 2.25", 3.75),
    ("0.1 * 3", 0.3),
    (".5 + .5", 1),
    ("-5 + 3", -2),
    ("4 * -2", -8),
    ("-(2 + 3)", -5),
    ("2 ^ -1", 0.5),
    ("-2 ^ 2", -4),
    ("(-2) ^ 2", 4),
    ("3 - -2", 5),
    ("3 + 4 * 2 / (1 - 5) ^ 2", 3.5),
    ("(1.5 + 2.5) * -3 + 10 / 4", -9.5),
]

INVALID_TESTS = [
    ("", "empty"),
    ("(3 + 4", "Mismatched parentheses"),
    ("3 + 4)", "Mismatched parentheses"),
    ("3 +", "Missing operand"),
    ("* 3", "Missing operand"),
    ("3 + * 4", "Missing operand"),
    ("3 4", "Invalid expression"),
    ("()", "Invalid expression"),
    ("5 / 0", "Division by zero"),
    ("5 / (2 - 2)", "Division by zero"),
    ("2 + abc", "Invalid character"),
    ("3 $ 4", "Invalid character"),
    ("1.2.3 + 1", "Invalid number"),
]

POSTFIX_TESTS = [
    ("3 + 4 * 2", "3 4 2 * +"),
    ("(3 + 4) * 2", "3 4 + 2 *"),
    ("2 ^ 3 ^ 2", "2 3 2 ^ ^"),
    ("10 - 4 - 3", "10 4 - 3 -"),
]


def run_tests():
    passed = 0
    failed = 0

    print("VALID EXPRESSIONS")
    for expression, expected in VALID_TESTS:
        try:
            result = evaluate(expression)
            ok = abs(result - expected) < 1e-9
            shown = format_number(result)
        except ExpressionError as error:
            ok = False
            shown = f"Error: {error}"
        print(f"  {'PASS' if ok else 'FAIL'}  {expression:<28} = {shown}")
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)

    print("\nINVALID EXPRESSIONS (an error is the correct result)")
    for expression, expected_message in INVALID_TESTS:
        try:
            result = evaluate(expression)
            ok = False
            shown = f"no error, got {format_number(result)}"
        except ExpressionError as error:
            ok = expected_message.lower() in str(error).lower()
            shown = str(error)
        print(f"  {'PASS' if ok else 'FAIL'}  {expression!r:<28} -> {shown}")
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)

    print("\nINFIX TO POSTFIX")
    for expression, expected in POSTFIX_TESTS:
        postfix = postfix_to_string(infix_to_postfix(tokenize(expression)))
        ok = postfix == expected
        print(f"  {'PASS' if ok else 'FAIL'}  {expression:<28} -> {postfix}")
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)

    print(f"\n{passed} passed, {failed} failed, {passed + failed} total")
    return failed == 0


def main():
    print("=" * 45)
    print("   EXPRESSION EVALUATOR USING STACKS")
    print("=" * 45)
    print("Operators:  +  -  *  /  ^  and ( )")
    print("Example:    (3 + 4) * 2 ^ 2")
    print("Type 'test' to run the tests, 'quit' to exit.\n")

    while True:
        expression = input("Enter expression: ").strip()

        if expression.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if expression == "":
            continue

        if expression.lower() == "test":
            run_tests()
            print()
            continue

        try:
            tokens = tokenize(expression)
            postfix = infix_to_postfix(tokens)
            result = evaluate_postfix(postfix)

            print("  Postfix:", postfix_to_string(postfix))
            print("  Result: ", format_number(result))
        except ExpressionError as error:
            print("  Error:  ", error)

        print()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        run_tests()
    else:
        main()
