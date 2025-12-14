example = """
0:
###
##.
##.

1:
###
##.
.##

2:
.##
###
##.

3:
##.
###
##.

4:
###
#..
###

5:
###
.#.
###

4x4: 0 0 0 0 2 0
12x5: 1 0 1 0 2 2
12x5: 1 0 1 0 3 2
""".strip()

def part1():
    with open("../data/day12.txt", "r") as f:
        data = f.read()
    # data = example
    parts = data.split("\n\n")
    grids, placements = parts[:-1], parts[-1]
    grid_areas = []
    for grid in grids:
        lines = grid.split("\n")
        area = "".join(lines[1:]).count("#")
        print(grid, area)
        grid_areas.append(area)

    possible = 0
    for placement in placements.splitlines():
        definitions = placement.split(": ")
        grid_size = definitions[0]
        l, w = map(int, grid_size.split("x"))
        counts = list(map(int, definitions[1].split(" ")))
        total_area = l * w
        min_area = 0
        for c, ga in zip(counts, grid_areas):
            min_area += ga*c
        print(l, w, list(counts), min_area, total_area)
        if min_area <= total_area:
            possible += 1
    print(possible)

part1()
