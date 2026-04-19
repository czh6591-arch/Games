import pygame, random, sys
pygame.init()

screen = pygame.display.set_mode(screen_size:=(500,500))
pygame.display.set_caption('Maze Game')
color = (255,255,255)
screen.fill(color)
clock = pygame.time.Clock()

direction = None

ROWS = 14
COLS = 15

LEFT_DIR = (0, -1)
RIGHT_DIR = (0, 1)
UP_DIR = (-1, 0)
DOWN_DIR = (1, 0)

def slide_move(maze, start_pos, direction, rows, cols):
    x, y = start_pos
    dx, dy = direction
    
    while True:
        nx, ny = x + dx, y + dy
        
        if nx < 0 or nx >= rows or ny < 0 or ny >= cols:
            return None, 'out_of_bounds'
        
        cell = maze[nx][ny]
        
        if cell == 'w':
            return (x, y), 'wall'
        
        if cell == 'x':
            return (nx, ny), 'exit'
        
        if cell in ['u', 'd', 'r', 'l']:
            return None, 'dead_brick'
        
        x, y = nx, ny

def find_slide_path(maze, start_pos, exit_pos, rows, cols):
    from collections import deque
    
    directions = [UP_DIR, DOWN_DIR, LEFT_DIR, RIGHT_DIR]
    
    queue = deque([(start_pos, [])])
    visited = set()
    visited.add(start_pos)
    
    while queue:
        current_pos, path = queue.popleft()
        
        for dir in directions:
            result_pos, result_type = slide_move(maze, current_pos, dir, rows, cols)
            
            if result_type == 'exit':
                return path + [(current_pos, dir, result_pos)]
            
            if result_type == 'wall' and result_pos is not None:
                if result_pos not in visited:
                    visited.add(result_pos)
                    new_path = path + [(current_pos, dir, result_pos)]
                    queue.append((result_pos, new_path))
    
    return None

def generate_slide_maze(rows, cols, max_attempts=100):
    for attempt in range(max_attempts):
        maze = [['w' for _ in range(cols)] for _ in range(rows)]
        
        def is_valid(x, y):
            return 0 <= x < rows and 0 <= y < cols
        
        def can_carve(x, y):
            if not is_valid(x, y):
                return False
            return maze[x][y] == 'w'
        
        open_cells = []
        
        main_x = random.randint(1, rows - 2)
        main_y = random.randint(1, cols - 2)
        maze[main_x][main_y] = ' '
        open_cells.append((main_x, main_y))
        
        num_passages = random.randint(15, 30)
        for _ in range(num_passages):
            if not open_cells:
                break
            
            start = random.choice(open_cells)
            direction = random.choice([UP_DIR, DOWN_DIR, LEFT_DIR, RIGHT_DIR])
            
            length = random.randint(2, min(rows, cols) // 2)
            current = start
            
            for __ in range(length):
                nx, ny = current[0] + direction[0], current[1] + direction[1]
                
                if not is_valid(nx, ny):
                    break
                
                if maze[nx][ny] == ' ' and (nx, ny) in open_cells:
                    current = (nx, ny)
                    continue
                
                if can_carve(nx, ny):
                    maze[nx][ny] = ' '
                    open_cells.append((nx, ny))
                    current = (nx, ny)
                else:
                    break
        
        junction_cells = []
        for (x, y) in open_cells:
            wall_count = 0
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if not is_valid(nx, ny) or maze[nx][ny] == 'w':
                    wall_count += 1
            if wall_count <= 2:
                junction_cells.append((x, y))
        
        if len(junction_cells) < 2:
            continue
        
        player_pos = random.choice(junction_cells)
        maze[player_pos[0]][player_pos[1]] = 'p'
        
        remaining_junctions = [pos for pos in junction_cells if pos != player_pos]
        if not remaining_junctions:
            remaining = [pos for pos in open_cells if pos != player_pos]
            if not remaining:
                continue
            exit_pos = random.choice(remaining)
        else:
            exit_pos = random.choice(remaining_junctions)
        maze[exit_pos[0]][exit_pos[1]] = 'x'
        
        temp_maze = [row[:] for row in maze]
        temp_maze[player_pos[0]][player_pos[1]] = ' '
        
        path = find_slide_path(temp_maze, player_pos, exit_pos, rows, cols)
        
        if path is None:
            continue
        
        available_for_dead = []
        for (x, y) in open_cells:
            if maze[x][y] == ' ':
                on_path = False
                for step in path:
                    start_p, dir_p, end_p = step
                    px, py = start_p
                    dx, dy = dir_p
                    
                    while (px, py) != end_p:
                        if (px, py) == (x, y):
                            on_path = True
                            break
                        px += dx
                        py += dy
                    if on_path:
                        break
                
                if not on_path:
                    available_for_dead.append((x, y))
        
        directions_chars = ['u', 'd', 'r', 'l']
        num_dead = random.randint(0, min(5, len(available_for_dead)))
        
        for _ in range(num_dead):
            if available_for_dead:
                pos = random.choice(available_for_dead)
                available_for_dead.remove(pos)
                maze[pos[0]][pos[1]] = random.choice(directions_chars)
        
        maze_str = '\n'.join([''.join(row) for row in maze])
        return maze_str, path, player_pos, exit_pos
    
    return generate_simple_maze(rows, cols)

def generate_simple_maze(rows, cols):
    maze = [['w' for _ in range(cols)] for _ in range(rows)]
    
    for i in range(1, rows - 1):
        for j in range(1, cols - 1):
            maze[i][j] = ' '
    
    for _ in range(random.randint(10, 20)):
        x = random.randint(1, rows - 2)
        y = random.randint(1, cols - 2)
        maze[x][y] = 'w'
    
    player_pos = (1, 1)
    exit_pos = (rows - 2, cols - 2)
    
    maze[player_pos[0]][player_pos[1]] = 'p'
    maze[exit_pos[0]][exit_pos[1]] = 'x'
    
    maze_str = '\n'.join([''.join(row) for row in maze])
    return maze_str, None, player_pos, exit_pos

maze, solution_path, player_start, exit_loc = generate_slide_maze(ROWS, COLS)
print(f"玩家起始位置: {player_start}")
print(f"出口位置: {exit_loc}")
if solution_path:
    print(f"找到路径! 步骤数: {len(solution_path)}")
    for i, step in enumerate(solution_path):
        start, direction, end = step
        dir_name = {UP_DIR: '上', DOWN_DIR: '下', LEFT_DIR: '左', RIGHT_DIR: '右'}[direction]
        print(f"  步骤{i+1}: {start} -> 向{dir_name}滑动 -> {end}")
else:
    print("使用简单迷宫")
class Wall:
	def __init__(self, size, location):
		self.color = (0,0,0)
		self.rect = pygame.Rect(size,location)

class Player:
	def __init__(self, size, location):
		self.color = (255,212,69)
		self.rect = pygame.Rect(size,location)

class Exit:
	def __init__(self, size, location):
		self.color = (255,0,0)
		self.rect = pygame.Rect(size,location)

class Direction:
	def __init__(self, size, location, direction):
		self.color = (0,0,255)
		self.rect = pygame.Rect(size,location)
		self.direction = direction

class Ghost:
	def __init__(self, size, location):
		self.color = (25,25,25)
		self.rect = pygame.Rect(size,location)

walls = []
block_width = screen_size[0]//len(maze.split('\n')[0])
block_hieght = screen_size[1]//len(maze.split('\n'))
p = None

LEFT = (-block_width, 0)
RIGHT = (block_width, 0)
UP = (0, -block_hieght)
DOWN = (0, block_hieght)
for row, line in enumerate(maze.split('\n')):
	for column, char in enumerate(line):
		if char == 'w':
			walls.append(Wall((block_width*column, block_hieght*row), (block_width,block_hieght)))
		elif char == 'p':
			p = Player((block_width*column, block_hieght*row), (block_width,block_hieght))
		elif char == 'x':
			walls.append(Exit((block_width*column, block_hieght*row), (block_width,block_hieght)))
		elif char == 'u':
			walls.append(Direction((block_width*column, block_hieght*row), (block_width,block_hieght), UP))
		elif char == 'd':
			walls.append(Direction((block_width*column, block_hieght*row), (block_width,block_hieght), DOWN))
		elif char == 'r':
			walls.append(Direction((block_width*column, block_hieght*row), (block_width,block_hieght), RIGHT))
		elif char == 'l':
			walls.append(Direction((block_width*column, block_hieght*row), (block_width,block_hieght), LEFT))
		elif char == 'g':
			walls.append(Ghost((block_width*column, block_hieght*row), (block_width,block_hieght)))
i = 0
while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			sys.exit()
		if event.type == pygame.KEYDOWN and not direction:
			if event.key == pygame.K_LEFT:
				direction = LEFT
			if event.key == pygame.K_RIGHT:
				direction = RIGHT
			if event.key == pygame.K_UP:
				direction = UP
			if event.key == pygame.K_DOWN:
				direction = DOWN
	if direction:
		p.rect.x += direction[0]
		p.rect.y += direction[1]
		for block in walls:
			if p.rect.colliderect(block.rect):
				if block.color == (0,0,0):
					p.rect.x -= direction[0]
					p.rect.y -= direction[1]
					direction = None
				elif block.color == (255,0,0):
					print("You won!!!")
					pygame.quit()
					sys.exit()
				elif block.color == (0,0,255):
					p.rect.x -= direction[0]
					p.rect.y -= direction[1]
					direction = block.direction
				elif block.color == (25,25,25):
					p.rect.x -= direction[0]
					p.rect.y -= direction[1]
					direction = None
					try:
						walls.remove(block)
					except ValueError:
						pass
		if p.rect.x < 0 or p.rect.y < 0 or (p.rect.x+p.rect.width) > screen_size[0] or (p.rect.y+p.rect.height) > screen_size[1]:
			print("You lost!!!")
			pygame.quit()
			sys.exit()
	screen.fill(color)
	pygame.draw.rect(screen, (255,212,69), p.rect)
	for block in walls:
		pygame.draw.rect(screen, block.color, block.rect)
	clock.tick(45)
	pygame.display.update()
