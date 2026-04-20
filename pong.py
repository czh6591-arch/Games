
import pygame, sys, random, math

# Colors
BLACK = (0,0,0)
YELLOW = (255,212,69)
WHITE = (255,255,255)
GRAY = (108, 100, 96)
LIGHT_GRAY = (200,200,200)

pygame.init()
pygame.font.init()

# h good
screen_width, screen_height = (600, 450)
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Pong!")
clock = pygame.time.Clock()
SCORE_FONT = pygame.font.SysFont('microsoftyahei', 20)

# Rectangles
player1 = pygame.Rect((10, (screen_height//2)-50),(10, 100))
player2 = pygame.Rect((screen_width-20, (screen_height//2)-50),(10, 100))
ball = pygame.Rect(((screen_width/2)-(20/2),(screen_height/2)-(20/2)),(20,20))

# Ball speed
num = random.randint(0,1)
ball_speed_y = 5 if num else -5
ball_speed_x = 5 if num else -5

# Survival time
start_time = 0
elapsed_time = 0

# View rotation
view_mode = 0
rotation_angle = 0
last_mode_change = 0
rotation_speed = 1

game = False

#Functions
def move_ball():
	global ball_speed_x, ball_speed_y, game, elapsed_time, start_time
	ball.x += ball_speed_x
	ball.y += ball_speed_y

	if ball.y <= 0:
		ball.y = 0
		ball_speed_y = abs(ball_speed_y)
	elif ball.y + ball.height >= screen_height:
		ball.y = screen_height - ball.height
		ball_speed_y = -abs(ball_speed_y)
	
	if ball.x <= 0:
		elapsed_time = (pygame.time.get_ticks() - start_time) / 1000
		print(f"游戏结束！你的得分：{elapsed_time:.2f} 秒")
		pygame.quit()
		sys.exit()
	
	if ball.x + ball.width >= screen_width:
		elapsed_time = (pygame.time.get_ticks() - start_time) / 1000
		print(f"AI 防守失败！你的得分：{elapsed_time:.2f} 秒")
		pygame.quit()
		sys.exit()

	if ball.colliderect(player1) and ball_speed_x < 0:
		if abs(player1.left - ball.right) < 30:
			ball_speed_x *= -1
		elif abs(player1.top - ball.bottom) < 30 and ball_speed_y < 0:
			ball_speed_y *= -1
		elif abs(player1.bottom - ball.top) < 30 and ball_speed_y > 0:
			ball_speed_y *= -1
	if ball.colliderect(player2) and ball_speed_x > 0:
		if abs(ball.right - player2.left) < 30:
			ball_speed_x *= -1
		elif abs(ball.bottom - player2.top) < 30 and ball_speed_y < 0:
			ball_speed_y *= -1
		elif abs(ball.top - player2.bottom) < 30 and ball_speed_y > 0:
			ball_speed_y *= -1

def move_players():
	keys_pressed = pygame.key.get_pressed()
	if keys_pressed[pygame.K_s]:
		player1.y += 5
		if player1.y+player1.height > screen_height:
			player1.y = screen_height-player1.height
	elif keys_pressed[pygame.K_w]:
		player1.y -= 5
		if player1.y < 0:
			player1.y = 0

def predict_ball_y():
	if ball_speed_x > 0:
		sim_ball_x = ball.x
		sim_ball_y = ball.y
		sim_speed_x = ball_speed_x
		sim_speed_y = ball_speed_y
		
		target_x = player2.left - ball.width
		
		while sim_ball_x < target_x:
			sim_ball_x += sim_speed_x
			sim_ball_y += sim_speed_y
			
			if sim_ball_y <= 0:
				sim_ball_y = 0
				sim_speed_y = abs(sim_speed_y)
			elif sim_ball_y + ball.height >= screen_height:
				sim_ball_y = screen_height - ball.height
				sim_speed_y = -abs(sim_speed_y)
		
		return sim_ball_y + ball.height / 2
	else:
		return ball.y + ball.height / 2

def ai_control():
	target_y = predict_ball_y()
	player2_center = player2.y + player2.height / 2
	ai_speed = 7
	
	if player2_center < target_y - 3:
		player2.y += ai_speed
		if player2.y + player2.height > screen_height:
			player2.y = screen_height - player2.height
	elif player2_center > target_y + 3:
		player2.y -= ai_speed
		if player2.y < 0:
			player2.y = 0

def draw_score():
	global elapsed_time
	if game and start_time > 0:
		elapsed_time = (pygame.time.get_ticks() - start_time) / 1000
	score_text = SCORE_FONT.render(f"时间: {elapsed_time:.1f}s", 1, WHITE)
	screen.blit(score_text, (screen_width//2 - 40, 10))


def get_surface():
	surface = pygame.Surface((screen_width, screen_height))
	surface.fill(BLACK)
	pygame.draw.rect(surface, WHITE, player1)
	pygame.draw.rect(surface, WHITE, player2)
	pygame.draw.aaline(surface, WHITE, (screen_width/2-2, 0), (screen_width/2, screen_height))
	pygame.draw.ellipse(surface, LIGHT_GRAY, ball)
	return surface

while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			sys.exit()
		if not game and event.type == pygame.KEYDOWN:
			game = True
			start_time = pygame.time.get_ticks()
			last_mode_change = start_time
			view_mode = 0
			rotation_angle = 0

	if game:
		move_ball()
		move_players()
		ai_control()
		
		current_time = pygame.time.get_ticks()
		if current_time - last_mode_change >= 10000:
			last_mode_change = current_time
			view_mode = random.randint(0, 2)
			rotation_angle = 0
		
		if view_mode == 1:
			rotation_angle -= rotation_speed
		elif view_mode == 2:
			rotation_angle += rotation_speed
		
		rotation_angle = rotation_angle % 360

	screen.fill(BLACK)
	
	if view_mode == 0 or rotation_angle == 0:
		pygame.draw.rect(screen, WHITE, player1)
		pygame.draw.rect(screen, WHITE, player2)
		pygame.draw.aaline(screen, WHITE, (screen_width/2-2, 0), (screen_width/2, screen_height))
		pygame.draw.ellipse(screen, LIGHT_GRAY, ball)
	else:
		game_surface = get_surface()
		rotated_surface = pygame.transform.rotate(game_surface, rotation_angle)
		rotated_rect = rotated_surface.get_rect(center=(screen_width//2, screen_height//2))
		screen.blit(rotated_surface, rotated_rect.topleft)
	
	draw_score()
	pygame.display.update()
	clock.tick(60)
