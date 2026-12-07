EXAMPLE = """
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def parse_input():
    with open("../input/day01.txt") as f:
        lines = f.readlines()
    return lines


def part1():
    from collections import Counter
    from functools import reduce

    # text = EXAMPLE.strip().splitlines()
    text = parse_input()
    cnt = Counter([int(t) for t in text])
    most_common = [x[0] for x in cnt.most_common(3)]
    print(most_common)
    print(reduce(lambda x, y: x * y, most_common, 1))


def part2():
    from collections import Counter
    from functools import reduce

    # text = EXAMPLE.strip().splitlines()
    text = parse_input()
    cnt = Counter([int(t) for t in text])
    least_common = sorted(((v, k) for k, v in cnt.items()), reverse=False)
    least_common = [x[1] for x in least_common]
    print(reduce(lambda x, y: x * y, least_common[:3], 1))


part2()
