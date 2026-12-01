from aoc_utils import load_input
from math import prod

lines = list(map(int, load_input()))

# Part A
counts = [(k, lines.count(k)) for k in set(lines)]  # list of tuples of number to how many times it shows up
sorted_counts = list(sorted(counts, key=lambda i: i[1], reverse=True)) # sorted tuples 
print(prod(id for id, count in sorted_counts[:3])) # product of first 3

# Part B
sorted_counts = list(sorted(counts, key=lambda i: i[1])) # remove reverse from last one :-) 
print(prod(id for id, count in sorted_counts[:3])) # product of first 3