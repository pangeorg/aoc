EXAMPLE = """
#######
#######
#######
#######
#######
#######
#######
"""


def get_trees(text: str):
    trees = set()
    for r, line in enumerate(text.splitlines()):
        for c, char in enumerate(line):
            if char == "#":
                trees.add((c, r))
    return trees


def count_sqares(trees: set[tuple[int, int]], rows: int, cols: int):
    sqares = set()
    for tree in trees:
        c, r = tree
        step = 1
        while True:
            right = (c + step, r)
            diag = (c + step, r + step)
            down = (c, r + step)
            step += 1
            if diag[0] >= cols or diag[1] >= rows:
                break
            if right in trees and diag in trees and down in trees:
                sqares.add((tree, right, diag, down))

    return sqares


def count_sqares_aligned(
    trees: set[tuple[int, int]],
    rows: int,
    cols: int,
):
    sqares = set()
    for tree in trees:
        c, r = tree
        for ic in range(c + 1, cols):
            for ir in range(r, rows):
                vec = (ic - c, ir - r)
                right = (c + vec[0], r + vec[1])
                diag = (right[0] - vec[1], right[1] + vec[0])
                down = (c - vec[1], r + vec[0])
                if right in trees and diag in trees and down in trees:
                    sqares.add((tree, right, diag, down))

    return sqares


def part1():
    text = EXAMPLE.strip()
    with open("../input/day03.txt") as f:
        text = f.read()
    rows = len(text.splitlines())
    cols = len(text.splitlines()[0])
    trees = get_trees(text)
    squares = count_sqares(trees, rows, cols)
    print(len(squares))


def part2():
    text = EXAMPLE.strip()
    with open("../input/day03.txt") as f:
        text = f.read()
    rows = len(text.splitlines())
    cols = len(text.splitlines()[0])
    trees = get_trees(text)
    squares = count_sqares_aligned(trees, rows, cols)
    for sq in squares:
        print(sq)
    print(len(squares))


part2()
