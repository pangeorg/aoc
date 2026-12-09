from abc import ABC
from collections import defaultdict
from dataclasses import dataclass
from enum import IntEnum
from fractions import Fraction


class ExprKind(IntEnum):
    At = 1
    Delta = 2
    Btw = 3


@dataclass
class Expression(ABC):
    pass


@dataclass
class AtExpr(Expression):
    pos: tuple[int, int]

    def hash(self, name: str):
        return f"{name} is at {self.pos}"


@dataclass
class DeltaExpr(Expression):
    pos: tuple[int, int]
    source: str

    def hash(self, name: str):
        return f"{name} is {self.pos} from {self.source}"


@dataclass
class BtwExpr(Expression):
    pos: tuple[str, str]

    def hash(self, name: str):
        return f"{name} is btw {self.pos[0]} and {self.pos[1]}"


def parse(text: str) -> dict[str, list[Expression]]:

    lines = text.strip().splitlines()
    expressions = defaultdict(list)

    for line in lines:
        tokens = line.strip().split()
        name = tokens[0]
        if "at" in tokens:
            str_pos = tokens[-1].split(",")
            pos = (int(str_pos[0]), int(str_pos[1]))
            expressions[name].append(AtExpr(pos=pos))
        elif "from" in tokens:
            str_pos = tokens[2].split(",")
            pos = (int(str_pos[0]), int(str_pos[1]))
            expressions[name].append(DeltaExpr(pos=pos, source=tokens[-1]))
        elif "between" in tokens:
            expressions[name].append(BtwExpr(pos=(tokens[-3], tokens[-1])))
    return expressions


EXAMPLE = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


def evl(
    expression: Expression,
    definitions: dict[str, list[Expression]],
    solutions: dict[str, tuple[int, int]],
    name: str,
) -> tuple[int, int]:
    if isinstance(expression, AtExpr):
        solutions[name] = expression.pos
        return expression.pos
    elif isinstance(expression, DeltaExpr):
        expressions = definitions[expression.source]
        evaluated = [
            evl(e, definitions, solutions, expression.source) for e in expressions
        ]
        pos = evaluated[0]
        result = pos[0] + expression.pos[0], pos[1] + expression.pos[1]
        solutions[name] = result
        return result
    elif isinstance(expression, BtwExpr):
        left_expressions = definitions[expression.pos[0]]
        right_expressions = definitions[expression.pos[1]]
        left_positions = [
            evl(lexpr, definitions, solutions, expression.pos[0])
            for lexpr in left_expressions
        ]
        right_positions = [
            evl(rexpr, definitions, solutions, expression.pos[0])
            for rexpr in right_expressions
        ]
        left = left_positions[0]
        right = right_positions[0]
        p = right[0] - left[0], right[1] - left[1]
        return left[0] + p[0] // 2, left[1] + p[1] // 2
    raise ValueError()


def part1():
    text = EXAMPLE
    with open("../input/day07.txt") as f:
        text = f.read()
    expressions = parse(text)
    solutions = {}
    pos = evl(expressions["SHOVEL"][0], expressions, solutions, "SHOVEL")
    print(pos)


def solve_least_squares(definitions):
    import numpy as np
    from scipy.linalg import lstsq, null_space

    names = set(definitions)
    for expressions in definitions.values():
        for expression in expressions:
            if isinstance(expression, DeltaExpr):
                names.add(expression.source)
            elif isinstance(expression, BtwExpr):
                names.update(expression.pos)

    names = sorted(names)
    indices = {name: index for index, name in enumerate(names)}
    rows = []
    values = []

    for name, expressions in definitions.items():
        for expression in expressions:
            row = np.zeros(len(names))
            if isinstance(expression, AtExpr):
                row[indices[name]] = 1
                value = expression.pos
            elif isinstance(expression, DeltaExpr):
                row[indices[name]] += 1
                row[indices[expression.source]] -= 1
                value = expression.pos
            elif isinstance(expression, BtwExpr):
                left, right = expression.pos
                row[indices[name]] += 2
                row[indices[left]] -= 1
                row[indices[right]] -= 1
                value = (0, 0)
            else:
                continue

            rows.append(row)
            values.append(value)

    if "X" not in indices:
        raise ValueError("No position constraints mention X")

    matrix = np.array(rows)
    rhs = np.array(values)
    solution, _, _, _ = lstsq(matrix, rhs)

    if not np.allclose(matrix @ solution, rhs, rtol=0, atol=1e-6):
        raise ValueError("The position constraints are inconsistent")

    nullspace = null_space(matrix)
    if nullspace.size and np.any(np.abs(nullspace[indices["X"], :]) > 1e-8):
        raise ValueError("X is not uniquely determined by the position constraints")
    return tuple(round(float(coordinate), 6) for coordinate in solution[indices["X"]])


def solve_exact(definitions):
    names = set(definitions)
    for expressions in definitions.values():
        for expression in expressions:
            if isinstance(expression, DeltaExpr):
                names.add(expression.source)
            elif isinstance(expression, BtwExpr):
                names.update(expression.pos)

    names = sorted(names)
    indices = {name: index for index, name in enumerate(names)}
    if "X" not in indices:
        raise ValueError("No position constraints mention X")

    variable_count = len(names)
    rows = []

    def add_coefficient(row, column, value):
        updated = row.get(column, Fraction(0)) + Fraction(value)
        if updated:
            row[column] = updated
        else:
            row.pop(column, None)

    for name, expressions in definitions.items():
        for expression in expressions:
            row = {}
            if isinstance(expression, AtExpr):
                add_coefficient(row, indices[name], 1)
                rhs = expression.pos
            elif isinstance(expression, DeltaExpr):
                add_coefficient(row, indices[name], 1)
                add_coefficient(row, indices[expression.source], -1)
                rhs = expression.pos
            elif isinstance(expression, BtwExpr):
                left, right = expression.pos
                add_coefficient(row, indices[name], 2)
                add_coefficient(row, indices[left], -1)
                add_coefficient(row, indices[right], -1)
                rhs = (0, 0)
            else:
                continue

            add_coefficient(row, variable_count, rhs[0])
            add_coefficient(row, variable_count + 1, rhs[1])
            rows.append(row)

    pivot_columns = []
    pivot_row = 0
    for column in range(variable_count):
        candidates = [
            index
            for index in range(pivot_row, len(rows))
            if rows[index].get(column, Fraction(0))
        ]
        if not candidates:
            continue

        selected = min(
            candidates,
            key=lambda index: sum(key < variable_count for key in rows[index]),
        )
        rows[pivot_row], rows[selected] = rows[selected], rows[pivot_row]

        pivot = rows[pivot_row]
        divisor = pivot[column]
        for key in list(pivot):
            pivot[key] /= divisor

        for index in range(pivot_row + 1, len(rows)):
            factor = rows[index].get(column, Fraction(0))
            if not factor:
                continue
            for key, value in pivot.items():
                add_coefficient(rows[index], key, -factor * value)

        pivot_columns.append(column)
        pivot_row += 1

    for row in rows[pivot_row:]:
        if not any(row.get(column, Fraction(0)) for column in range(variable_count)):
            if row.get(variable_count, Fraction(0)) or row.get(
                variable_count + 1, Fraction(0)
            ):
                raise ValueError("The position constraints are inconsistent")

    for row_index in range(len(pivot_columns) - 1, -1, -1):
        column = pivot_columns[row_index]
        pivot = rows[row_index]
        for index in range(row_index):
            factor = rows[index].get(column, Fraction(0))
            if not factor:
                continue
            for key, value in pivot.items():
                add_coefficient(rows[index], key, -factor * value)

    target_column = indices["X"]
    if target_column not in pivot_columns:
        raise ValueError("X is not uniquely determined by the position constraints")

    target_row = rows[pivot_columns.index(target_column)]
    free_columns = set(range(variable_count)) - set(pivot_columns)
    if any(target_row.get(column, Fraction(0)) for column in free_columns):
        raise ValueError("X is not uniquely determined by the position constraints")

    return (
        target_row.get(variable_count, Fraction(0)),
        target_row.get(variable_count + 1, Fraction(0)),
    )


def solve_propagation(definitions):
    positions = {}

    def assign(name, position):
        position = tuple(Fraction(coordinate) for coordinate in position)
        if name in positions:
            if positions[name] != position:
                raise ValueError(f"Inconsistent position constraints for {name}")
            return False
        positions[name] = position
        return True

    def add(left, right):
        return tuple(a + b for a, b in zip(left, right))

    def subtract(left, right):
        return tuple(a - b for a, b in zip(left, right))

    for name, expressions in definitions.items():
        for expression in expressions:
            if isinstance(expression, AtExpr):
                assign(name, expression.pos)

    changed = True
    while changed:
        changed = False
        for name, expressions in definitions.items():
            for expression in expressions:
                if isinstance(expression, DeltaExpr):
                    offset = tuple(Fraction(value) for value in expression.pos)
                    if expression.source in positions:
                        changed |= assign(
                            name, add(positions[expression.source], offset)
                        )
                    if name in positions:
                        changed |= assign(
                            expression.source, subtract(positions[name], offset)
                        )
                elif isinstance(expression, BtwExpr):
                    left, right = expression.pos
                    if left in positions and right in positions:
                        midpoint = tuple(
                            (a + b) / 2
                            for a, b in zip(positions[left], positions[right])
                        )
                        changed |= assign(name, midpoint)
                    if name in positions and left in positions:
                        other = tuple(
                            2 * p - a for p, a in zip(positions[name], positions[left])
                        )
                        changed |= assign(right, other)
                    if name in positions and right in positions:
                        other = tuple(
                            2 * p - b for p, b in zip(positions[name], positions[right])
                        )
                        changed |= assign(left, other)

    return positions


def part2():

    with open("../input/day07.txt") as f:
        text = f.read()
    definitions = parse(text)
    print(solve_least_squares(definitions))


def part2_exact():
    with open("../input/day07.txt") as f:
        text = f.read()
    definitions = parse(text)
    print(solve_exact(definitions))


def part2_propagation():
    with open("../input/day07.txt") as f:
        text = f.read()
    definitions = parse(text)
    positions = solve_propagation(definitions)

    if "X" in positions:
        print(positions["X"])
        return

    names = set(definitions)
    for expressions in definitions.values():
        for expression in expressions:
            if isinstance(expression, DeltaExpr):
                names.add(expression.source)
            elif isinstance(expression, BtwExpr):
                names.update(expression.pos)
    unresolved = sorted(names - positions.keys())
    print(
        f"Propagation stalled: X is unresolved; {len(unresolved)} names remain unknown"
    )


part2_exact()
