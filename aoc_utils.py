import os
import re
import sys
from math import sqrt
from typing import NamedTuple


# ---------------------------------------------------------------------------
# Vectors
#
# Immutable NamedTuples: hashing, ==, ordering, unpacking (x, y = v) and
# indexing come for free. They hash and compare equal to plain tuples, so
# Vector2(1, 2) and (1, 2) are interchangeable as dict/set keys, and
# arithmetic accepts plain tuples on the right-hand side (v + (1, 0)).
# ---------------------------------------------------------------------------

class Vector2(NamedTuple):
    x: int = 0
    y: int = 0

    def to_tuple(self):
        return (self.x, self.y)
    def to_yx_tuple(self):
        return (self.y, self.x)

    def manhattan_distance(self, other):
        return abs(self.x - other[0]) + abs(self.y - other[1])
    def chebyshev_distance(self, other):
        return max(abs(self.x - other[0]), abs(self.y - other[1]))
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
        return Vector2(-self.y, self.x)
    def rotate_90_left(self):
        return Vector2(self.y, -self.x)

    def neighbors(self, diagonal=False):
        ''' Adjacent positions with no bounds check. Diagonal=True includes all 8. '''
        dirs = ALL_DIRECTIONS if diagonal else UNIT_DIRECTIONS
        return [Vector2(self.x + d.x, self.y + d.y) for d in dirs]

    def __add__(self, other):
        return Vector2(self.x + other[0], self.y + other[1])
    def __radd__(self, other):
        return Vector2(self.x + other[0], self.y + other[1])
    def __sub__(self, other):
        return Vector2(self.x - other[0], self.y - other[1])
    def __rsub__(self, other):
        return Vector2(other[0] - self.x, other[1] - self.y)
    def __neg__(self):
        return Vector2(-self.x, -self.y)
    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return Vector2(self.x * other, self.y * other)
        return Vector2(self.x * other[0], self.y * other[1])
    def __rmul__(self, other):
        return self.__mul__(other)
    def __mod__(self, other):
        ''' Scalar or component-wise modulo, handy for wrap-around grids. '''
        if isinstance(other, (int, float)):
            return Vector2(self.x % other, self.y % other)
        return Vector2(self.x % other[0], self.y % other[1])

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
        return abs(self.x - other[0]) + abs(self.y - other[1]) + abs(self.z - other[2])
    def chebyshev_distance(self, other):
        return max(abs(self.x - other[0]), abs(self.y - other[1]), abs(self.z - other[2]))
    def sqr_magnitude(self):
        return self.x ** 2 + self.y ** 2 + self.z ** 2
    def magnitude(self):
        return sqrt(self.sqr_magnitude())
    def normalized(self):
        m = self.magnitude()
        return Vector3(self.x / m, self.y / m, self.z / m)
    def rounded(self):
        return Vector3(int(round(self.x)), int(round(self.y)), int(round(self.z)))
    def clamped(self, lower, upper):
        return Vector3(*(min(max(c, lower), upper) for c in self))
    def dot(self, other):
        return self.x * other[0] + self.y * other[1] + self.z * other[2]
    def cross(self, other):
        ox, oy, oz = other
        return Vector3(self.y * oz - self.z * oy, self.z * ox - self.x * oz, self.x * oy - self.y * ox)

    def neighbors(self):
        ''' The 6 face-adjacent positions. '''
        x, y, z = self
        return [Vector3(x + 1, y, z), Vector3(x - 1, y, z), Vector3(x, y + 1, z),
                Vector3(x, y - 1, z), Vector3(x, y, z + 1), Vector3(x, y, z - 1)]

    def __add__(self, other):
        return Vector3(self.x + other[0], self.y + other[1], self.z + other[2])
    def __radd__(self, other):
        return self.__add__(other)
    def __sub__(self, other):
        return Vector3(self.x - other[0], self.y - other[1], self.z - other[2])
    def __rsub__(self, other):
        return Vector3(other[0] - self.x, other[1] - self.y, other[2] - self.z)
    def __neg__(self):
        return Vector3(-self.x, -self.y, -self.z)
    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return Vector3(self.x * other, self.y * other, self.z * other)
        return Vector3(self.x * other[0], self.y * other[1], self.z * other[2])
    def __rmul__(self, other):
        return self.__mul__(other)
    def __mod__(self, other):
        if isinstance(other, (int, float)):
            return Vector3(self.x % other, self.y % other, self.z % other)
        return Vector3(self.x % other[0], self.y % other[1], self.z % other[2])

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
        return (abs(self.x - other[0]) + abs(self.y - other[1])
                + abs(self.z - other[2]) + abs(self.t - other[3]))
    def chebyshev_distance(self, other):
        return max(abs(self.x - other[0]), abs(self.y - other[1]),
                   abs(self.z - other[2]), abs(self.t - other[3]))
    def sqr_magnitude(self):
        return self.x ** 2 + self.y ** 2 + self.z ** 2 + self.t ** 2
    def magnitude(self):
        return sqrt(self.sqr_magnitude())
    def normalized(self):
        m = self.magnitude()
        return Vector4(self.x / m, self.y / m, self.z / m, self.t / m)
    def rounded(self):
        return Vector4(*(int(round(c)) for c in self))
    def clamped(self, lower, upper):
        return Vector4(*(min(max(c, lower), upper) for c in self))
    def dot(self, other):
        return self.x * other[0] + self.y * other[1] + self.z * other[2] + self.t * other[3]

    def __add__(self, other):
        return Vector4(self.x + other[0], self.y + other[1], self.z + other[2], self.t + other[3])
    def __radd__(self, other):
        return self.__add__(other)
    def __sub__(self, other):
        return Vector4(self.x - other[0], self.y - other[1], self.z - other[2], self.t - other[3])
    def __rsub__(self, other):
        return Vector4(other[0] - self.x, other[1] - self.y, other[2] - self.z, other[3] - self.t)
    def __neg__(self):
        return Vector4(-self.x, -self.y, -self.z, -self.t)
    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return Vector4(self.x * other, self.y * other, self.z * other, self.t * other)
        return Vector4(self.x * other[0], self.y * other[1], self.z * other[2], self.t * other[3])
    def __rmul__(self, other):
        return self.__mul__(other)
    def __mod__(self, other):
        if isinstance(other, (int, float)):
            return Vector4(*(c % other for c in self))
        return Vector4(*(c % o for c, o in zip(self, other)))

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

class Grid2d:
    '''
    A sparse 2d grid with 0,0 at the top-left corner (y grows downward).

    Reading a position that was never set returns default_val WITHOUT storing
    it, so `in`, keys(), items() and len() only ever see cells you assigned.
    Bounds grow as cells are set; call recompute_bounds() after deleting cells
    to shrink them.
    '''

    def __init__(self, default_val=None, initial_values=None):
        self._grid = {}
        self.default_val = default_val
        self.min_x = self.max_x = self.min_y = self.max_y = None

        if initial_values is not None:
            for y, row in enumerate(initial_values):
                for x, val in enumerate(row):
                    self[Vector2(x, y)] = val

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
                grid[Vector2(x, y)] = convert(val) if convert else val
        return grid

    def copy(self):
        new = Grid2d(self.default_val)
        new._grid = self._grid.copy()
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
        if not self._grid:
            self.min_x = self.max_x = self.min_y = self.max_y = None
            return
        xs = [p[0] for p in self._grid]
        ys = [p[1] for p in self._grid]
        self.min_x, self.max_x, self.min_y, self.max_y = min(xs), max(xs), min(ys), max(ys)

    def positions(self):
        ''' Every position inside the bounds, set or not, row by row. '''
        if self.min_x is None:
            return
        for y in range(self.min_y, self.max_y + 1):
            for x in range(self.min_x, self.max_x + 1):
                yield Vector2(x, y)

    # --- lookup ------------------------------------------------------------

    def get(self, pos, default=None):
        return self._grid.get(pos, default)

    def find(self, val):
        ''' First position (row by row) holding val, or None. '''
        found = self.find_all(val)
        return min(found, key=Vector2.to_yx_tuple) if found else None

    def find_all(self, val):
        return [p for p, v in self._grid.items() if v == val]

    def keys(self):
        return self._grid.keys()

    def values(self):
        return self._grid.values()

    def items(self):
        return self._grid.items()

    # --- neighbors (only positions inside the bounds) ----------------------

    def _neighbors(self, v, dirs):
        x, y = v
        out = []
        for d in dirs:
            nx, ny = x + d.x, y + d.y
            if self.min_x <= nx <= self.max_x and self.min_y <= ny <= self.max_y:
                out.append(Vector2(nx, ny))
        return out

    def get_cardinal_neighbors(self, v):
        return self._neighbors(v, UNIT_DIRECTIONS)

    def get_diagonal_neighbors(self, v):
        return self._neighbors(v, DIAGONAL_DIRECTIONS)

    def get_all_neighbors(self, v):
        return self._neighbors(v, ALL_DIRECTIONS)

    # --- dunder ------------------------------------------------------------

    def __contains__(self, key):
        return key in self._grid

    def __getitem__(self, key):
        return self._grid.get(key, self.default_val)

    def __setitem__(self, pos, val):
        x, y = pos
        if not isinstance(pos, Vector2):
            pos = Vector2(x, y)
        self._grid[pos] = val
        if self.min_x is None:
            self.min_x = self.max_x = x
            self.min_y = self.max_y = y
            return
        if x < self.min_x: self.min_x = x
        elif x > self.max_x: self.max_x = x
        if y < self.min_y: self.min_y = y
        elif y > self.max_y: self.max_y = y

    def __delitem__(self, key):
        del self._grid[key]

    def __len__(self):
        return len(self._grid)

    def __iter__(self):
        return iter(self._grid)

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
# With no filename, these read inp/<day>.txt next to the calling script
# (01.py -> inp/01.txt), no matter what the working directory is.
# A relative filename is also resolved from the calling script's folder,
# e.g. load_input('inp/01_example.txt').
# ---------------------------------------------------------------------------

def _input_path(filename, caller_file):
    base = os.path.dirname(os.path.abspath(caller_file))
    if filename is None:
        day = os.path.basename(caller_file).split('.')[0]
        filename = os.path.join('inp', f'{day}.txt')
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
