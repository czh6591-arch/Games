import pygame, random, sys

pygame.init()


screen_width, screen_height = 700, 350
SCORE_FONT = pygame.font.SysFont('comicsans', 40)
screen = pygame.display.set_mode((screen_width,screen_height))
pygame.display.set_caption("Dino")
clock = pygame.time.Clock()

BLACK = (0,0,0)
YELLOW = (255,212,69)
WHITE = (255,255,255)
BLUE = (0, 0, 255)

SPAWNOB = pygame.USEREVENT + 1
SPAWN_RAIN = pygame.USEREVENT + 2
pygame.time.set_timer(SPAWNOB,100)
pygame.time.set_timer(SPAWN_RAIN, 150)

player = pygame.Rect((50, screen_height-50),(30, 50))
obstacles = []
raindrops = []
in_air = False
score = 0
jumping = False
jumping_speed = 10
game = False
jump_count = 0
max_jumps = 2
player_x_speed = 5
raining = False
score_multiplier = 1

while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			sys.exit()
			pygame.quit()
		if event.type == SPAWNOB and game:
			pygame.time.set_timer(SPAWNOB,random.randint(500, 2000) if score//10 < 500 else random.randint(300,1500))
			num = random.choice([30, 50])
			
			has_air_obstacle = False
			for obs in obstacles:
				if obs.y < (screen_height - 80):
					has_air_obstacle = True
					break
			
			if score < 1500 and not has_air_obstacle and random.choice([True, False, False]):
				air_y = screen_height - random.randint(130, 150)
				air_height = random.randint(100, 130)
				air_obstacle = pygame.Rect((screen_width, air_y), (70, air_height))
				obstacles.append(air_obstacle)
			else:
				obstacles.append(pygame.Rect((screen_width, screen_height-num),(50 if num == 30 else 30, num)))
		if event.type == SPAWN_RAIN and game and raining:
			rain_x = random.randint(0, screen_width)
			raindrop = pygame.Rect((rain_x, -20), (5, 20))
			raindrops.append(raindrop)
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_SPACE and jump_count < max_jumps:
				jumping = True
				jumping_speed = 10
				jump_count += 1
				game = True
				in_air = True
	if game:
		if jumping:
			player.y -= jumping_speed
			jumping_speed -= .5
			if jumping_speed <= 0:
				jumping = False
			in_air = True
		keys_pressed = pygame.key.get_pressed()
		
		if raining:
			if keys_pressed[pygame.K_a] or keys_pressed[pygame.K_LEFT]:
				player.x = max(0, player.x - player_x_speed)
			if keys_pressed[pygame.K_d] or keys_pressed[pygame.K_RIGHT]:
				player.x = min(screen_width - player.width, player.x + player_x_speed)
		
		if keys_pressed[pygame.K_s] or keys_pressed[pygame.K_DOWN]:
			jumping = False
			if player.y < (screen_height-player.height):
				player.y += 8
			else:
				player.height = 30
				player.width = 50
				player.y = screen_height-player.height
			in_air = True
		elif not keys_pressed[pygame.K_s]:
			player.height = 50
			player.width = 30
			in_air = False

		if not jumping:
			if player.y < (screen_height-player.height):
				player.y -= jumping_speed
				jumping_speed -= .5
			else:
				jumping_speed = 10
				player.y = (screen_height-player.height)
				if not player.height == 30:
					in_air = False
					jump_count = 0
		score += score_multiplier
		
		if score >= 1500 and not raining:
			raining = True
			score_multiplier = 2

	screen.fill(WHITE)
	pygame.draw.rect(screen, YELLOW, player)
	for obstacle in obstacles:
		obstacle.x -= 6 if score//10 < 200 else (7 if score//10 < 500 else (8 if score//10 in range(1000, 1501) else 10))
		if player.colliderect(obstacle):
			print("You lost, your score:", score//10)
			pygame.quit()
			sys.exit()
		if (obstacle.x+obstacle.width) > 0:
			pygame.draw.rect(screen, BLACK, obstacle)
		else:
			obstacles.remove(obstacle)
	
	for raindrop in raindrops[:]:
		raindrop.y += 8
		rain_rect = pygame.Rect((raindrop.x, raindrop.y), (1, 20))
		pygame.draw.line(screen, BLUE, (raindrop.x, raindrop.y), (raindrop.x, raindrop.y + 20), 2)
		if player.colliderect(rain_rect):
			print("You lost, your score:", score//10)
			pygame.quit()
			sys.exit()
		if raindrop.y > screen_height:
			raindrops.remove(raindrop)
	
	score_text = SCORE_FONT.render("Score: " + str(score//10), 1, BLACK)
	screen.blit(score_text, (10, 10))
	
	if raining:
		rain_text = SCORE_FONT.render("RAINING! x2 Score", 1, BLUE)
		screen.blit(rain_text, (screen_width - 300, 10))
	
	pygame.display.update()
	clock.tick(60)
