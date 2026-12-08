from aoc_utils import load_input, Grid2d, Vector2

grid = Grid2d.from_lines(load_input(), default_val='.')
max_x, max_y = grid.get_bounds()[1]

# Part A

squares = 0

# iterate through all x and y values that could make a square - last row/col couldn't (python top end range isn't inclusive)
for y in range(0, max_y):
    for x in range(0, max_x):
        
        # max distance is how big of a square you could make from this starting point without going off the edge 
        max_distance = max_x - x
        for size in range(1, max_distance + 1):
            
            # check if there's a square with the 4 given points
            if grid[Vector2(x, y)] == '#' and grid[Vector2(x + size, y)] == '#' and grid[Vector2(x, y + size)] == '#' and grid[Vector2(x + size, y + size)] == '#':
                squares += 1

print(squares)
        
# Part B

squares = 0

# iterate through all x and y values that could make a square - last row/col couldn't (python top end range isn't inclusive)
for y in range(0, max_y):
    for x in range(0, max_x):
        
        if grid[Vector2(x, y)] != '#': continue
        
        # max distance is how big of a square you could make from this starting point without going off the edge 
        max_distance_x = max_x - x
        max_distance_y = max_y - y
        
        point = Vector2(x ,y)
        # iterate through all possible squares from here to end of grid
        for v_x in range(1, max_distance_x + 1):
            for v_y in range(0, max_distance_y + 1):
                
                # next point
                direction = Vector2(v_x, v_y)
                is_square = True
                
                next_point = point
                # there will be 3 other points from this vector
                for i in range(3):
                    next_point = next_point + direction
                    
                    if grid[next_point] != '#':
                        is_square = False
                        break
                    
                    direction = direction.rotate_90_right()
                    
                if is_square:
                    squares += 1

print(squares)