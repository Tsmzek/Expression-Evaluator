# Expression Evaluator Using Stacks in Python

CS 455 Final Project
Rahim Ajmal Ikhlas & Anthony D Quinonez

A text-based program that evaluates mathematical expressions such as
`(3 + 4) * 2 ^ 2`. It converts the expression from infix to postfix
notation and then evaluates the postfix, using a stack for both steps.

## Files

| File | Purpose |
|------|---------|
| `main.py` | The whole program |
| `README.md` | This document |

`main.py` is organised in four parts:

| Part | What it contains |
|------|------------------|
| 1. The Stack | The `Stack` class (built on a Python list): `push`, `pop`, `peek`, `is_empty`, `size` |
| 2. The Evaluator | The three steps: `tokenize`, `infix_to_postfix`, `evaluate_postfix` |
| 3. The Tests | 42 test cases (valid, invalid and postfix conversion) |
| 4. The Text Interface | The `main()` function that talks to the user |

## How to run

Requires Python 3. No extra packages are needed.

```
python main.py          # start the evaluator
python main.py test     # run only the tests
```

Inside the program, type an expression and press Enter. Type `test` to run
the tests, or `quit` to exit.

## Example

```
Enter expression: (3 + 4) * 2 ^ 2
  Postfix: 3 4 + 2 2 ^ *
  Result:  28

Enter expression: 5 / 0
  Error:   Division by zero
```

## What it supports

- Operators: `+  -  *  /  ^`
- Parentheses, including nested ones
- Decimal numbers (`1.5`, `.5`)
- Negative numbers (`-5`, `4 * -2`, `-(2 + 3)`)

## How it works

1. **Tokenize** – split the text into numbers, operators and parentheses.
   `"3 + 4 * 2"` becomes `3, +, 4, *, 2`.
2. **Infix to postfix** – the Shunting Yard algorithm. Numbers go straight
   to the output. Operators wait on a stack and are popped when an
   operator that should run later arrives. Result: `3 4 2 * +`.
3. **Evaluate postfix** – numbers are pushed on a stack. Each operator pops
   two numbers, calculates, and pushes the result. The last number left
   is the answer: `11`.

### Precedence and associativity

| Operator | Precedence | Groups |
|----------|-----------|--------|
| `^` | 4 (highest) | right to left: `2 ^ 3 ^ 2` = `2 ^ (3 ^ 2)` = 512 |
| negative sign | 3 | `-2 ^ 2` = `-(2 ^ 2)` = -4 |
| `*` `/` | 2 | left to right |
| `+` `-` | 1 | left to right |

The negative sign is shown as `neg` in the postfix output so it is not
confused with subtraction.

## Errors it detects

| Input | Message |
|-------|---------|
| `(3 + 4` | Mismatched parentheses: missing ')' |
| `3 + 4)` | Mismatched parentheses: extra ')' |
| `3 +` | Missing operand |
| `3 4` | Invalid expression |
| `5 / 0` | Division by zero |
| `2 + abc` | Invalid character: 'a' |
| `1.2.3` | Invalid number: '1.2.3' |

## Testing

Running `python main.py test` prints PASS or FAIL for each case and a total:

- 25 valid expressions (simple, precedence, parentheses, decimals, negatives, complex)
- 13 invalid expressions (each must give the correct error message)
- 4 infix-to-postfix conversions

Current result: 42 passed, 0 failed.

## Not included (possible future work)

Scientific functions, a graphical interface, variables, and user-defined
functions.
