from collections import defaultdict


def parse(text: str):
    graph: dict[str, set[str]] = defaultdict(set)
    lines = text.strip().splitlines()
    for line in lines:
        light, right = line.split("-")
        connected_to = set(right.split(","))
        graph[light] = graph[light].union(connected_to)
        for c in connected_to:
            if light not in graph[c]:
                graph[c].add(light)
    return graph


EXAMPLE = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def print_grid(positions: dict[tuple[int, int], str], size: int):
    for row in range(size):
        line = [positions.get((c, row), "X") for c in range(size)]
        print(" ".join(line))


def find_node(positions: dict[tuple[int, int], str], node: str):
    for pos, n in positions.items():
        if n == node:
            return pos


def translate(grid: dict[tuple[int, int], str], size: int, dir: tuple[int, int]):
    new_grid = {}
    for row in range(size):
        for col in range(size):
            new_pos = (col + dir[0], row + dir[1])
            new_grid[new_pos] = grid[(col, row)]
    return new_grid


def rotate_right(grid: dict[tuple[int, int], str], size: int):
    """Rotate a square grid 90 degrees clockwise."""
    new_grid = {}
    for row in range(size):
        for col in range(size):
            new_pos = (size - 1 - row, col)
            new_grid[new_pos] = grid[(col, row)]
    return new_grid


def flip_horizontal(grid: dict[tuple[int, int], str], size: int):
    """Mirror a square grid from left to right."""
    new_grid = {}
    for row in range(size):
        for col in range(size):
            new_pos = (size - 1 - col, row)
            new_grid[new_pos] = grid[(col, row)]
    return new_grid


def all_transformations(grid: dict[tuple[int, int], str], size: int):
    """Return the four rotations of the grid and its horizontal mirror."""
    transformations = []
    for starting_grid in (grid, flip_horizontal(grid, size)):
        rotated_grid = dict(starting_grid)
        for _ in range(4):
            transformations.append(rotated_grid)
            rotated_grid = rotate_right(rotated_grid, size)
    return transformations


def build_grid(graph: dict[str, set[str]], start: int = 0):
    # outmost edges of the square
    edges = []
    for node, connected in graph.items():
        if len(connected) == 2:
            edges.append(node)

    size = int(len(graph) ** 0.5)

    positions = {}
    pos = (0, 0)
    positions[pos] = edges[start]
    node = edges[start]
    seen = {node}

    for col in range(1, size):
        for neighbor in graph[node]:
            next_neighbors = graph[neighbor]
            if len(next_neighbors) <= 3 and neighbor not in seen:
                node = neighbor
                positions[(col, 0)] = node
                seen.add(neighbor)
                break

    node = edges[start]
    for row in range(1, size):
        for neighbor in graph[node]:
            next_neighbors = graph[neighbor]
            if len(next_neighbors) <= 3 and neighbor not in seen:
                node = neighbor
                positions[(0, row)] = node
                seen.add(neighbor)
                break

    for row in range(1, size):
        for col in range(1, size):
            top = positions[(col, row - 1)]
            left = positions[(col - 1, row)]
            for node, neighbors in graph.items():
                if top in neighbors and left in neighbors and node not in seen:
                    positions[(col, row)] = node
                    seen.add(node)
                    break

    return positions, size


def part1():
    with open("../input/day06.txt") as f:
        text = f.read()
    # text = EXAMPLE
    graph = parse(text)
    grid, size = build_grid(graph, start=0)
    print("mid", grid[(size // 2, size // 2)])


def part2():
    with open("../input/day06.txt") as f:
        text = f.read()
    # text = EXAMPLE
    graph = parse(text)
    grid, size = build_grid(graph, start=0)
    fixed = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
    transformation = all_transformations(grid, size)
    for t in transformation:
        one = find_node(t, "1")
        assert one is not None
        d = fixed["1"][0] - one[0], fixed["1"][1] - one[1]

        translated = translate(t, size, d)

        two = find_node(translated, "2")
        three = find_node(translated, "3")
        assert two is not None
        assert three is not None

        if two == fixed["2"] and three == fixed["3"]:
            print("found", find_node(translated, "2026"))
            break
    print("argh")


part2()
