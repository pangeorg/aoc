import math
from abc import ABC
from dataclasses import dataclass
from enum import Enum
from typing import cast

EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"


class ButtonKind(Enum):
    Number = 1
    Mul = 2
    Div = 3
    Replace = 5
    Oct = 6
    Bksp = 7


class Button(ABC):
    kind: ButtonKind


@dataclass
class NumberButton(Button):
    value: int
    kind: ButtonKind = ButtonKind.Number

    def __repr__(self):
        return f"[{self.value}]"

    def __str__(self) -> str:
        return self.__repr__()


@dataclass
class MulButton(Button):
    value: int
    kind: ButtonKind = ButtonKind.Mul

    def __repr__(self):
        return f"[*{self.value}]"

    def __str__(self) -> str:
        return self.__repr__()


@dataclass
class DivButton(Button):
    value: int
    kind: ButtonKind = ButtonKind.Div

    def __repr__(self):
        return f"[/{self.value}]"

    def __str__(self) -> str:
        return self.__repr__()


@dataclass
class ReplaceButton(Button):
    value_from: int
    value_to: int
    kind: ButtonKind = ButtonKind.Replace

    def __repr__(self):
        return f"[{self.value_from}->{self.value_to}]"

    def __str__(self) -> str:
        return self.__repr__()


@dataclass
class OctButton(Button):
    kind: ButtonKind = ButtonKind.Oct

    def __repr__(self):
        return "[oct]"

    def __str__(self) -> str:
        return self.__repr__()


@dataclass
class BackspaceButton(Button):
    kind: ButtonKind = ButtonKind.Bksp

    def __repr__(self):
        return "[bksp]"

    def __str__(self) -> str:
        return self.__repr__()


def parse(text: str) -> list[Button]:
    buttons = []
    for b in text.split():
        if b == "[oct]":
            button = OctButton()
        elif b == "[bksp]":
            button = BackspaceButton()
        elif "/" in b:
            value = int(b[2:-1])
            button = DivButton(value=value)
        elif "*" in b:
            value = int(b[2:-1])
            button = MulButton(value=value)
        elif "->" in b:
            hyphen_index = b.index("-")
            value_from = int(b[1:hyphen_index])
            value_to = int(b[hyphen_index + 2 : -1])
            button = ReplaceButton(value_from=value_from, value_to=value_to)
        else:
            value = int(b[1:-1])
            button = NumberButton(value=value)
        buttons.append(button)
    return buttons


def press_button(value: int, button: Button):
    match button.kind:
        case ButtonKind.Number:
            button = cast(NumberButton, button)
            if value == 0:
                value = button.value
            else:
                value = int(str(value) + str(button.value))
        case ButtonKind.Bksp:
            value = math.floor(value / 10)
        case ButtonKind.Oct:
            value = int(oct(value)[2:])
        case ButtonKind.Mul:
            button = cast(MulButton, button)
            value = value * button.value
        case ButtonKind.Div:
            button = cast(DivButton, button)
            value = math.floor(value / button.value)
        case ButtonKind.Replace:
            button = cast(ReplaceButton, button)
            value = int(
                str(value).replace(str(button.value_from), str(button.value_to))
            )
        case _:
            raise NotImplementedError(button.kind)
    return value


def press_buttons(buttons: tuple[Button, ...]):
    value = 0
    for button in buttons:
        value = press_button(value, button)
    return value


def search(buttons: tuple[Button, ...]):
    seen = {0}
    stack = [0]

    while stack:
        value = stack.pop()
        for button in buttons:
            next_value = press_button(value, button)
            if 0 <= next_value <= 9999 and next_value not in seen:
                seen.add(next_value)
                stack.append(next_value)

    return sum(seen)


def generate(buttons: list[Button], repeat=3):
    import itertools

    seen = set()
    for perm in itertools.product(buttons, repeat=repeat):
        value = press_buttons(perm)
        seen.add(value)
        print([str(b) for b in perm], value)
    for k in sorted(seen):
        print(k)
    print(sum(seen))


def part1():
    with open("../input/day05.txt", "r") as f:
        text = f.read().strip()
    buttons = parse(text)
    generate(buttons)


def part2():
    with open("../input/day05.txt", "r") as f:
        text = f.read().strip()
    # text = EXAMPLE
    buttons = tuple(parse(text))
    print(search(buttons))


part2()
