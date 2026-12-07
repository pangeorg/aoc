def matches(length: int, pattern: str):
    instructions = length * [""]
    for i, ch in enumerate(pattern):
        if ch == "?":
            continue
        ii = i % length
        if instructions[ii] != ch and instructions[ii] != "":
            return False
        instructions[ii] = ch
    return True


def get_min_instr(code: str):
    # the min pattern size is the number of different
    # colors in the code whereas the max is just the
    # len of the code
    entries = list(set(code) - {"?"})
    min_instr = len(entries)
    if min_instr == 0:
        return 1
    if min_instr == 1:
        return 1
    if min_instr == len(code):
        return min_instr

    # '?' at the end of the code do not matter so we can strip
    pattern = code.rstrip("?")
    while min_instr < len(pattern):
        if matches(length=min_instr, pattern=pattern):
            return min_instr
        min_instr += 1

    return min_instr


EXAMPLE = """
o??v???y
??bg?v??
???
??b?????
rgbrgbrgbr
?rv
"""


def part01():
    with open("../input/day04.txt", "r") as f:
        lines = f.readlines()
    lines = [line.strip() for line in lines]
    total = 0
    for code in lines:
        min_inst = get_min_instr(code)
        print(code, min_inst)
        total += min_inst
    print(total)


def part02():
    with open("../input/day04.txt", "r") as f:
        lines = f.readlines()
    lines = [line.strip() for line in lines]
    code = "".join(lines)
    min_inst = get_min_instr(code)
    print(code, min_inst)


part02()
