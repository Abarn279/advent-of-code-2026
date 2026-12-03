from aoc_utils import load_input
from collections import defaultdict

# get input 
program = load_input()[0]

# set up map of distance from each color to each other color
roygbiv = 'roygbv'
distances = defaultdict(lambda: {})
for i in range(len(roygbiv)):
    for j in range(len(roygbiv)):
        if i == j: 
            distances[roygbiv[i]][roygbiv[j]] = 6
            continue
        distances[roygbiv[i]][roygbiv[j]] = (roygbiv.index(roygbiv[j]) - roygbiv.index(roygbiv[i])) % 6

# Part A
distance = 0
cursor = 'r'
for inst in program: 
    distance += distances[cursor][inst]
    cursor = inst
print(distance)


# Part B
distance = 0
cursor = 'r'
program = list(program)

# keep running through program until it's empty, because we're not going in order.
# ... there's probably an in-place way to do this but i'm being lazy
while len(program) != 0:
    
    # sort distance mapping for this waypoint from most to least
    for option in sorted(distances[cursor], key=distances[cursor].get, reverse=True): 
        
        # get option that's highest distance that's still in the program
        if option in program:
            distance += distances[cursor][option]
            cursor = option
            program.pop(program.index(option))
            break
    
print(distance)