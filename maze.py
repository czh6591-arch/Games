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

def generate_maze(rows, cols):
    maze = [['w' for _ in range(cols)] for _ in range(rows)]
    
    def is_valid(x, y):
        return 0 <= x < rows and 0 <= y < cols
    
    def get_neighbors(x, y):
        neighbors = []
        directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if is_valid(nx, ny):
                neighbors.append((nx, ny, dx//2, dy//2))
        return neighbors
    
    def dfs(x, y):
        maze[x][y] = ' '
        neighbors = get_neighbors(x, y)
        random.shuffle(neighbors)
        
        for nx, ny, dx, dy in neighbors:
            if maze[nx][ny] == 'w':
                maze[x + dx][y + dy] = ' '
                dfs(nx, ny)
    
    start_x, start_y = random.randrange(0, rows, 2), random.randrange(0, cols, 2)
    start_x = min(start_x, rows - 1)
    start_y = min(start_y, cols - 1)
    dfs(start_x, start_y)
    
    for i in range(rows):
        for j in range(cols):
            if maze[i][j] == ' ' and random.random() < 0.1:
                maze[i][j] = ' '
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    if is_valid(i + dx, j + dy):
                        if maze[i + dx][j + dy] == 'w' and random.random() < 0.15:
                            maze[i + dx][j + dy] = ' '
    
    open_cells = [(i, j) for i in range(rows) for j in range(cols) if maze[i][j] == ' ']
    
    if len(open_cells) < 2:
        for i in range(rows):
            for j in range(cols):
                if maze[i][j] == 'w':
                    maze[i][j] = ' '
                    open_cells.append((i, j))
                    if len(open_cells) >= 2:
                        break
            if len(open_cells) >= 2:
                break
    
    player_pos = random.choice(open_cells)
    open_cells.remove(player_pos)
    maze[player_pos[0]][player_pos[1]] = 'p'
    
    exit_pos = random.choice(open_cells)
    open_cells.remove(exit_pos)
    maze[exit_pos[0]][exit_pos[1]] = 'x'
    
    directions_chars = ['u', 'd', 'r', 'l']
    num_dead_bricks = random.randint(2, min(8, len(open_cells)))
    for _ in range(num_dead_bricks):
        if open_cells:
            pos = random.choice(open_cells)
            open_cells.remove(pos)
            maze[pos[0]][pos[1]] = random.choice(directions_chars)
    
    maze_str = '\n'.join([''.join(row) for row in maze])
    return maze_str

maze = generate_maze(ROWS, COLS)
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
