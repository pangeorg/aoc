PATTERN = "roygbv"


def get_distance(next: str, current: str):
    i = PATTERN.index(next)
    cur = PATTERN.index(current)
    if i == cur:
        return len(PATTERN)
    if i < cur:
        return len(PATTERN) - cur + i
    return i - cur


def part1():
    with open("../input/day02.txt", "r") as f:
        program = f.read().strip()
    # program = "vvvvvv"
    current = "r"

    total = 0
    for inst in program:
        dist = get_distance(inst, current)
        total += dist
        current = inst
    print(total)


def part2():
    with open("../input/day02.txt", "r") as f:
        program = f.read().strip()
    cost = {"r": 6, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}
    new_program = sorted(program, key=lambda x: cost[x], reverse=True)

    current = "r"

    total = 0
    for inst in new_program:
        dist = get_distance(inst, current)
        total += dist
        current = inst
    print(total)


part2()
