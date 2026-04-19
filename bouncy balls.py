import pygame, sys, random, math
pygame.init()

screen = pygame.display.set_mode(size:=(400, 400))
pygame.display.set_caption("Bouncy balls")


class FlyingCircle:
	def __init__(self, color, x, y, angle, speed=5):
		self.color = color
		self.rect = pygame.Rect((x - 10, y - 10), (20, 20))
		self.speed = speed
		self.angle = math.radians(angle)
		self.speed_x = math.cos(self.angle) * self.speed
		self.speed_y = -math.sin(self.angle) * self.speed

	def move(self):
		self.rect.x += self.speed_x
		self.rect.y += self.speed_y
		
		if self.color == 'blue':
			if self.rect.x < 0 or (self.rect.x + self.rect.w) > size[0]:
				self.speed_x *= -1
			if self.rect.y < 0 or (self.rect.y + self.rect.h) > size[1]:
				self.speed_y *= -1
		elif self.color == 'yellow':
			if self.rect.x < -self.rect.w:
				self.rect.x = size[0]
			elif self.rect.x > size[0]:
				self.rect.x = -self.rect.w
			if self.rect.y < -self.rect.h:
				self.rect.y = size[1]
			elif self.rect.y > size[1]:
				self.rect.y = -self.rect.h
		
		self.draw()

	def is_off_screen(self):
		if self.color == 'green':
			return (self.rect.x < -self.rect.w or self.rect.x > size[0] or
					self.rect.y < -self.rect.h or self.rect.y > size[1])
		return False

	def draw(self):
		if self.color == 'blue':
			color_value = (0, 0, 255)
		elif self.color == 'yellow':
			color_value = (255, 255, 0)
		elif self.color == 'green':
			color_value = (0, 255, 0)
		else:
			color_value = (255, 255, 255)
		pygame.draw.ellipse(screen, color_value, self.rect)
		pygame.draw.ellipse(screen, (0, 0, 0), self.rect, 1)

clock = pygame.time.Clock()
font = pygame.font.Font(None, 80)

mouse_rect = pygame.Rect((0, 0), (20, 20))
flying_circles = []

GAME_DURATION = 60
SPAWN_INTERVAL = 5
GREEN_SPAWN_START = 30
GREEN_SPAWN_INTERVAL = 1
BALL_SPEED = 5

start_ticks = pygame.time.get_ticks()
last_spawn_time = 0
last_green_spawn_time = 0
survived_seconds = 0

while True:
	current_ticks = pygame.time.get_ticks()
	elapsed_millis = current_ticks - start_ticks
	current_seconds = elapsed_millis // 1000
	time_left = GAME_DURATION - current_seconds

	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			sys.exit()

	if time_left <= 0:
		print("You win!")
		pygame.quit()
		sys.exit()

	if current_seconds > survived_seconds:
		survived_seconds = current_seconds

	mouse_rect.center = pygame.mouse.get_pos()

	if current_seconds >= last_spawn_time + SPAWN_INTERVAL and current_seconds < GAME_DURATION:
		last_spawn_time = current_seconds
		for _ in range(3):
			while True:
				spawn_x = random.randint(0, size[0])
				spawn_y = random.randint(0, size[1])
				dx = spawn_x - mouse_rect.centerx
				dy = spawn_y - mouse_rect.centery
				distance = math.hypot(dx, dy)
				if distance >= 20:
					break
			
			base_angle = math.degrees(math.atan2(-dy, dx))
			final_angle = base_angle + random.randint(-90, 90)
			
			ball_colors = ['blue', 'yellow']
			ball_color = random.choice(ball_colors)
			
			circle = FlyingCircle(ball_color, spawn_x, spawn_y, final_angle, BALL_SPEED)
			flying_circles.append(circle)

	if current_seconds >= GREEN_SPAWN_START and current_seconds >= last_green_spawn_time + GREEN_SPAWN_INTERVAL:
		last_green_spawn_time = current_seconds
		center_x = size[0] // 2
		center_y = size[1] // 2
		for i in range(8):
			angle = i * 45
			circle = FlyingCircle('green', center_x, center_y, angle, BALL_SPEED)
			flying_circles.append(circle)

	screen.fill((100, 100, 100))
	pygame.draw.ellipse(screen, (255, 0, 0), mouse_rect)

	circles_to_remove = []
	for i, flyingcircle in enumerate(flying_circles):
		flyingcircle.move()
		if flyingcircle.rect.colliderect(mouse_rect):
			print(survived_seconds)
			pygame.quit()
			sys.exit()
		if flyingcircle.is_off_screen():
			circles_to_remove.append(i)

	for i in reversed(circles_to_remove):
		flying_circles.pop(i)

	score_surf = font.render(str(time_left), False, 'black')
	score_r = score_surf.get_rect(topleft=(10, 10))
	screen.blit(score_surf, score_r)
	pygame.display.update()
	clock.tick(60)
