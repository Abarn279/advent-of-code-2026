"""Scaffold a new day: creates solutions/NN/NN.py from the template and an
empty solutions/NN/input.txt.

Usage:  py helpers/new_day.py        -> next unused day number
        py helpers/new_day.py 7      -> day 07
"""
import os
import sys

TEMPLATE = '''from aoc_utils import load_input

lines = load_input()

# Part A

# Part B
'''

solutions = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'solutions')

if len(sys.argv) > 1:
    day = int(sys.argv[1])
else:
    day = 1
    while os.path.exists(os.path.join(solutions, f'{day:02}')):
        day += 1

name = f'{day:02}'
day_dir = os.path.join(solutions, name)
py_path = os.path.join(day_dir, f'{name}.py')
inp_path = os.path.join(day_dir, 'input.txt')
os.makedirs(day_dir, exist_ok=True)

if os.path.exists(py_path):
    print(f'solutions/{name}/{name}.py already exists, leaving it alone')
else:
    with open(py_path, 'w') as f:
        f.write(TEMPLATE)
    print(f'created solutions/{name}/{name}.py')

if not os.path.exists(inp_path):
    open(inp_path, 'w').close()
    print(f'created solutions/{name}/input.txt (paste your input here)')
