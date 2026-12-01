"""Scaffold a new day: creates NN.py from the template and an empty inp/NN.txt.

Usage:  py new_day.py        -> next unused day number
        py new_day.py 7      -> day 07
"""
import os
import sys

TEMPLATE = '''from aoc_utils import load_input

lines = load_input()

# Part A

# Part B
'''

root = os.path.dirname(os.path.abspath(__file__))

if len(sys.argv) > 1:
    day = int(sys.argv[1])
else:
    day = 1
    while os.path.exists(os.path.join(root, f'{day:02}.py')):
        day += 1

name = f'{day:02}'
py_path = os.path.join(root, f'{name}.py')
inp_path = os.path.join(root, 'inp', f'{name}.txt')
os.makedirs(os.path.dirname(inp_path), exist_ok=True)

if os.path.exists(py_path):
    print(f'{name}.py already exists, leaving it alone')
else:
    with open(py_path, 'w') as f:
        f.write(TEMPLATE)
    print(f'created {name}.py')

if not os.path.exists(inp_path):
    open(inp_path, 'w').close()
    print(f'created inp/{name}.txt (paste your input here)')
