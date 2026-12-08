import os
import re
import sys
from math import sqrt
from typing import NamedTuple

#-----------------------------------
# HELPER UTILS NOTE!
#
# HELPERS HAVE BEEN AI-ASSISTED FROM PAST YEARS. Look at my earlier (2025 and before) repos if you're curious on the hand-written versions - all of these were hand written then I had AI update thenm to clean up inputs/outputs/etc.
# ----------------------------------


# ---------------------------------------------------------------------------
# Vectors
#
# Immutable NamedTuples: hashing, ==, ordering, unpacking (x, y = v) and
# indexing come for free, and hashing runs in C, so there's nothing to cache.
# They hash and compare equal to plain tuples, so Vector2(1, 2) and (1, 2)
# are interchangeable as dict/set keys, and arithmetic accepts plain tuples
# on the right-hand side (v + (1, 0)).
#
# Hot methods build results with _new(Vector2, (x, y)) instead of
# Vector2(x, y): same object, but it skips NamedTuple's Python-level
# __new__, which is roughly half the cost of creating a vector.
# ---------------------------------------------------------------------------

_new = tuple.__new__


class Vector2(NamedTuple):
    x: int = 0
    y: int = 0

    def to_tuple(self):
        return (self.x, self.y)
    def to_yx_tuple(self):
        return (self.y, self.x)

    def manhattan_distance(self, other):
        return abs(self[0] - other[0]) + abs(self[1] - other[1])
    def chebyshev_distance(self, other):
        return max(abs(self[0] - other[0]), abs(self[1] - other[1]))
    def sqr_magnitude(self):
        return self.x ** 2 + self.y ** 2
    def magnitude(self):
        return sqrt(self.sqr_magnitude())
    def normalized(self):
        m = self.magnitude()
        return Vector2(self.x / m, self.y / m)
    def rounded(self):
        return Vector2(int(round(self.x)), int(round(self.y)))
    def clamped(self, lower, upper):
        return Vector2(min(max(self.x, lower), upper), min(max(self.y, lower), upper))

    # Rotations assume screen/grid coordinates (y grows downward), so
    # UP.rotate_90_right() == RIGHT.
    def rotate_90_right(self):
        return _new(Vector2, (-self[1], self[0]))
    def rotate_90_left(self):
        return _new(Vector2, (self[1], -self[0]))

    def neighbors(self, diagonal=False):
        ''' Adjacent positions with no bounds check. diagonal=True includes all 8. '''
        x, y = self
        return [_new(Vector2, (x + dx, y + dy)) for dx, dy in (ALL_DIRECTIONS if diagonal else UNIT_DIRECTIONS)]

    def __add__(self, other):
        return _new(Vector2, (self[0] + other[0], self[1] + other[1]))
    __radd__ = __add__
    def __sub__(self, other):
        return _new(Vector2, (self[0] - other[0], self[1] - other[1]))
    def __rsub__(self, other):
        return _new(Vector2, (other[0] - self[0], other[1] - self[1]))
    def __neg__(self):
        return _new(Vector2, (-self[0], -self[1]))
    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return _new(Vector2, (self[0] * other, self[1] * other))
        return _new(Vector2, (self[0] * other[0], self[1] * other[1]))
    __rmul__ = __mul__
    def __mod__(self, other):
        ''' Scalar or component-wise modulo, handy for wrap-around grids. '''
        if isinstance(other, (int, float)):
            return _new(Vector2, (self[0] % other, self[1] % other))
        return _new(Vector2, (self[0] % other[0], self[1] % other[1]))

    def __repr__(self):
        return f'Vector2({self.x}, {self.y})'
    __str__ = __repr__


class Vector3(NamedTuple):
    x: int = 0
    y: int = 0
    z: int = 0

    def to_tuple(self):
        return (self.x, self.y, self.z)

    def manhattan_distance(self, other):
        return abs(self[0] - other[0]) + abs(self[1] - other[1]) + abs(self[2] - other[2])
    def chebyshev_distance(self, other):
        return max(abs(self[0] - other[0]), abs(self[1] - other[1]), abs(self[2] - other[2]))
    def sqr_magnitude(self):
        return self.x ** 2 + self.y ** 2 + self.z ** 2
    def magnitude(self):
        return sqrt(self.sqr_magnitude())
    def normalized(self):
        m = self.magnitude()
        return Vector3(self.x / m, self.y / m, self.z / m)
    def rounded(self):
        return Vector3(*(int(round(c)) for c in self))
    def clamped(self, lower, upper):
        return Vector3(*(min(max(c, lower), upper) for c in self))
    def dot(self, other):
        return self[0] * other[0] + self[1] * other[1] + self[2] * other[2]
    def cross(self, other):
        x, y, z = self
        ox, oy, oz = other
        return Vector3(y * oz - z * oy, z * ox - x * oz, x * oy - y * ox)

    def neighbors(self):
        ''' The 6 face-adjacent positions. '''
        x, y, z = self
        return [_new(Vector3, (x + 1, y, z)), _new(Vector3, (x - 1, y, z)),
                _new(Vector3, (x, y + 1, z)), _new(Vector3, (x, y - 1, z)),
                _new(Vector3, (x, y, z + 1)), _new(Vector3, (x, y, z - 1))]

    def __add__(self, other):
        return _new(Vector3, (self[0] + other[0], self[1] + other[1], self[2] + other[2]))
    __radd__ = __add__
    def __sub__(self, other):
        return _new(Vector3, (self[0] - other[0], self[1] - other[1], self[2] - other[2]))
    def __rsub__(self, other):
        return _new(Vector3, (other[0] - self[0], other[1] - self[1], other[2] - self[2]))
    def __neg__(self):
        return _new(Vector3, (-self[0], -self[1], -self[2]))
    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return _new(Vector3, (self[0] * other, self[1] * other, self[2] * other))
        return _new(Vector3, (self[0] * other[0], self[1] * other[1], self[2] * other[2]))
    __rmul__ = __mul__
    def __mod__(self, other):
        if isinstance(other, (int, float)):
            return _new(Vector3, (self[0] % other, self[1] % other, self[2] % other))
        return _new(Vector3, (self[0] % other[0], self[1] % other[1], self[2] % other[2]))

    def __repr__(self):
        return f'Vector3({self.x}, {self.y}, {self.z})'
    __str__ = __repr__


class Vector4(NamedTuple):
    x: int = 0
    y: int = 0
    z: int = 0
    t: int = 0

    def to_tuple(self):
        return (self.x, self.y, self.z, self.t)

    def manhattan_distance(self, other):
        return (abs(self[0] - other[0]) + abs(self[1] - other[1])
                + abs(self[2] - other[2]) + abs(self[3] - other[3]))
    def chebyshev_distance(self, other):
        return max(abs(self[0] - other[0]), abs(self[1] - other[1]),
                   abs(self[2] - other[2]), abs(self[3] - other[3]))
    def sqr_magnitude(self):
        return self.x ** 2 + self.y ** 2 + self.z ** 2 + self.t ** 2
    def magnitude(self):
        return sqrt(self.sqr_magnitude())
    def normalized(self):
        m = self.magnitude()
        return Vector4(*(c / m for c in self))
    def rounded(self):
        return Vector4(*(int(round(c)) for c in self))
    def clamped(self, lower, upper):
        return Vector4(*(min(max(c, lower), upper) for c in self))
    def dot(self, other):
        return self[0] * other[0] + self[1] * other[1] + self[2] * other[2] + self[3] * other[3]

    def __add__(self, other):
        return _new(Vector4, (self[0] + other[0], self[1] + other[1], self[2] + other[2], self[3] + other[3]))
    __radd__ = __add__
    def __sub__(self, other):
        return _new(Vector4, (self[0] - other[0], self[1] - other[1], self[2] - other[2], self[3] - other[3]))
    def __rsub__(self, other):
        return _new(Vector4, (other[0] - self[0], other[1] - self[1], other[2] - self[2], other[3] - self[3]))
    def __neg__(self):
        return _new(Vector4, (-self[0], -self[1], -self[2], -self[3]))
    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return _new(Vector4, (self[0] * other, self[1] * other, self[2] * other, self[3] * other))
        return _new(Vector4, (self[0] * other[0], self[1] * other[1], self[2] * other[2], self[3] * other[3]))
    __rmul__ = __mul__
    def __mod__(self, other):
        if isinstance(other, (int, float)):
            return _new(Vector4, tuple(c % other for c in self))
        return _new(Vector4, tuple(c % o for c, o in zip(self, other)))

    def __repr__(self):
        return f'Vector4({self.x}, {self.y}, {self.z}, {self.t})'
    __str__ = __repr__


# ---------------------------------------------------------------------------
# Directions (grid coordinates: 0,0 is top-left, y grows downward)
# ---------------------------------------------------------------------------

UP = Vector2(0, -1)
RIGHT = Vector2(1, 0)
DOWN = Vector2(0, 1)
LEFT = Vector2(-1, 0)
UNIT_DIRECTIONS = [UP, RIGHT, DOWN, LEFT]  # clockwise
UP_RIGHT = Vector2(1, -1)
DOWN_RIGHT = Vector2(1, 1)
DOWN_LEFT = Vector2(-1, 1)
UP_LEFT = Vector2(-1, -1)
DIAGONAL_DIRECTIONS = [UP_RIGHT, DOWN_RIGHT, DOWN_LEFT, UP_LEFT]  # clockwise
ALL_DIRECTIONS = UNIT_DIRECTIONS + DIAGONAL_DIRECTIONS
ARROWS = {'^': UP, '>': RIGHT, 'v': DOWN, '<': LEFT}


# ---------------------------------------------------------------------------
# Grid
# ---------------------------------------------------------------------------

class Grid2d(dict):
    '''
    A sparse 2d grid with 0,0 at the top-left corner (y grows downward).

    It is a dict of Vector2 -> value, so lookups, `in`, len(), keys(),
    items() and iteration all run at plain-dict speed. Reading a position
    that was never set returns default_val WITHOUT storing it, so `in`,
    keys(), items() and len() only ever see cells you assigned.

    Bounds grow as cells are set with grid[pos] = val. Call recompute_bounds()
    after deleting cells to shrink them. (dict.update / setdefault bypass the
    bounds tracking, so set cells with grid[pos] = val.)
    '''

    def __init__(self, default_val=None, initial_values=None):
        super().__init__()
        self.default_val = default_val
        self.min_x = self.max_x = self.min_y = self.max_y = None

        if initial_values is not None:
            for y, row in enumerate(initial_values):
                for x, val in enumerate(row):
                    self[_new(Vector2, (x, y))] = val

    @classmethod
    def from_lines(cls, lines, default_val=None, convert=None, skip=None):
        '''
        Build a grid from a list of strings (or lists).
        convert: applied to every cell, e.g. int for digit grids.
        skip: values to leave unset, e.g. skip='.' for a sparse grid.
        '''
        grid = cls(default_val)
        for y, row in enumerate(lines):
            for x, val in enumerate(row):
                if skip is not None and val in skip:
                    continue
                grid[_new(Vector2, (x, y))] = convert(val) if convert else val
        return grid

    def copy(self):
        new = Grid2d(self.default_val)
        dict.update(new, self)
        new.min_x, new.max_x, new.min_y, new.max_y = self.min_x, self.max_x, self.min_y, self.max_y
        return new

    # --- bounds ------------------------------------------------------------

    def get_bounds(self):
        ''' (min position, max position), both inclusive. '''
        return (Vector2(self.min_x, self.min_y), Vector2(self.max_x, self.max_y))

    @property
    def width(self):
        return 0 if self.min_x is None else self.max_x - self.min_x + 1

    @property
    def height(self):
        return 0 if self.min_y is None else self.max_y - self.min_y + 1

    def is_in_bounds(self, v):
        x, y = v
        return self.min_x is not None and self.min_x <= x <= self.max_x and self.min_y <= y <= self.max_y

    def recompute_bounds(self):
        ''' Shrink bounds to the cells that are actually set. '''
        if not self:
            self.min_x = self.max_x = self.min_y = self.max_y = None
            return
        xs = [p[0] for p in self]
        ys = [p[1] for p in self]
        self.min_x, self.max_x, self.min_y, self.max_y = min(xs), max(xs), min(ys), max(ys)

    def positions(self):
        ''' Every position inside the bounds, set or not, row by row. '''
        if self.min_x is None:
            return
        for y in range(self.min_y, self.max_y + 1):
            for x in range(self.min_x, self.max_x + 1):
                yield _new(Vector2, (x, y))

    # --- lookup ------------------------------------------------------------

    def find(self, val):
        ''' First position (row by row) holding val, or None. '''
        found = self.find_all(val)
        return min(found, key=Vector2.to_yx_tuple) if found else None

    def find_all(self, val):
        return [p for p, v in self.items() if v == val]

    # --- neighbors (only positions inside the bounds) ----------------------

    def _neighbors(self, v, dirs):
        x, y = v
        min_x, max_x, min_y, max_y = self.min_x, self.max_x, self.min_y, self.max_y
        out = []
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if min_x <= nx <= max_x and min_y <= ny <= max_y:
                out.append(_new(Vector2, (nx, ny)))
        return out

    def get_cardinal_neighbors(self, v):
        return self._neighbors(v, UNIT_DIRECTIONS)

    def get_diagonal_neighbors(self, v):
        return self._neighbors(v, DIAGONAL_DIRECTIONS)

    def get_all_neighbors(self, v):
        return self._neighbors(v, ALL_DIRECTIONS)

    # --- dict hooks --------------------------------------------------------

    def __missing__(self, key):
        return self.default_val

    def __setitem__(self, pos, val):
        x, y = pos
        if type(pos) is not Vector2:
            pos = _new(Vector2, (x, y))
        dict.__setitem__(self, pos, val)
        if self.min_x is None:
            self.min_x = self.max_x = x
            self.min_y = self.max_y = y
            return
        if x < self.min_x: self.min_x = x
        elif x > self.max_x: self.max_x = x
        if y < self.min_y: self.min_y = y
        elif y > self.max_y: self.max_y = y

    def __str__(self):
        if self.min_x is None:
            return ''
        rows = []
        for y in range(self.min_y, self.max_y + 1):
            rows.append(''.join(str(self[(x, y)]) for x in range(self.min_x, self.max_x + 1)))
        return '\n'.join(rows) + '\n'

    def __repr__(self):
        return self.__str__()


# ---------------------------------------------------------------------------
# Input
#
# With no filename, these read input.txt in the calling script's folder
# (solutions/01/01.py -> solutions/01/input.txt), no matter what the
# working directory is. A relative filename is also resolved from the
# calling script's folder, e.g. load_input('example.txt').
# ---------------------------------------------------------------------------

def _input_path(filename, caller_file):
    base = os.path.dirname(os.path.abspath(caller_file))
    if filename is None:
        filename = 'input.txt'
    return filename if os.path.isabs(filename) else os.path.join(base, filename)


def _read(path):
    with open(path, 'r') as f:
        return f.read()


def load_text(filename=None):
    ''' The whole input file as one string, with trailing newlines removed. '''
    return _read(_input_path(filename, sys._getframe(1).f_code.co_filename)).rstrip('\n')


def load_input(filename=None, strip=True):
    '''
    The input as a list of lines. Blank lines in the middle are kept (they
    often separate sections); trailing blank lines are dropped.
    strip=True strips surrounding whitespace from each line.
    '''
    text = _read(_input_path(filename, sys._getframe(1).f_code.co_filename)).rstrip('\n')
    if not text:
        return []
    lines = text.split('\n')
    return [line.strip() for line in lines] if strip else [line.rstrip('\r') for line in lines]


def load_blocks(filename=None, strip=True):
    ''' The input split on blank lines: a list of blocks, each a list of lines. '''
    text = _read(_input_path(filename, sys._getframe(1).f_code.co_filename)).strip('\n')
    if not text:
        return []
    blocks = re.split(r'\n[ \t]*\n', text)
    return [[line.strip() if strip else line for line in block.split('\n')] for block in blocks]


def ints(s):
    ''' Every integer in a string, including negatives: ints("p=3,-4") == [3, -4] '''
    return [int(n) for n in re.findall(r'-?\d+', s)]
