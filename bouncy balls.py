import pygame, sys, random, math
pygame.init()

screen = pygame.display.set_mode(size:=(400, 400))
pygame.display.set_caption("Bouncy balls")

class FlyingCircle:
    def __init__(self, x, y, angle_deg, circle_type, curve_dir=0):
        self.circle_type = circle_type
        self.solid = False
        self.alpha = 255
        self.curve_dir = curve_dir
        self.angle = angle_deg
        
        if circle_type == 'blue':
            self.color = (0, 0, 255)
        elif circle_type == 'yellow':
            self.color = (255, 255, 0)
        elif circle_type == 'green_solid':
            self.color = (0, 255, 0)
            self.solid = True
        elif circle_type == 'green_ghost':
            self.color = (0, 255, 0)
            self.alpha = 64
        
        self.rect = pygame.Rect((x - 10, y - 10), (20, 20))
        self.speed = 5
        self.speed_x = math.cos(math.radians(self.angle)) * self.speed
        self.speed_y = math.sin(math.radians(self.angle)) * self.speed
        
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)

    def move(self):
        if self.circle_type in ['blue', 'yellow']:
            self.rect.x += self.speed_x
            self.rect.y += self.speed_y
            
            if self.circle_type == 'blue':
                if self.rect.x < 0:
                    self.rect.x = 0
                    self.speed_x = abs(self.speed_x)
                elif (self.rect.x + self.rect.w) > size[0]:
                    self.rect.x = size[0] - self.rect.w
                    self.speed_x = -abs(self.speed_x)
                
                if self.rect.y < 0:
                    self.rect.y = 0
                    self.speed_y = abs(self.speed_y)
                elif (self.rect.y + self.rect.h) > size[1]:
                    self.rect.y = size[1] - self.rect.h
                    self.speed_y = -abs(self.speed_y)
            
            elif self.circle_type == 'yellow':
                if self.rect.x < -20:
                    self.rect.x = size[0]
                elif self.rect.x > size[0]:
                    self.rect.x = -20
                if self.rect.y < -20:
                    self.rect.y = size[1]
                elif self.rect.y > size[1]:
                    self.rect.y = -20
        
        elif self.circle_type in ['green_solid', 'green_ghost']:
            self.angle += self.curve_dir
            self.speed_x = math.cos(math.radians(self.angle)) * self.speed
            self.speed_y = math.sin(math.radians(self.angle)) * self.speed
            self.rect.x += self.speed_x
            self.rect.y += self.speed_y
        
        return self.is_off_screen()

    def is_off_screen(self):
        if self.circle_type in ['green_solid', 'green_ghost']:
            return (self.rect.right < 0 or self.rect.left > size[0] or 
                    self.rect.bottom < 0 or self.rect.top > size[1])
        return False

    def draw(self, target):
        self.image.fill((0, 0, 0, 0))
        pygame.draw.ellipse(self.image, (*self.color, self.alpha), (0, 0, 20, 20))
        pygame.draw.ellipse(self.image, (0, 0, 0, self.alpha), (0, 0, 20, 20), 1)
        target.blit(self.image, self.rect.topleft)

def spawn_ball_from_mouse(mouse_pos):
    ball_radius = 10
    while True:
        angle = random.uniform(0, math.pi * 2)
        distance = random.uniform(20, 150)
        x = mouse_pos[0] + math.cos(angle) * distance
        y = mouse_pos[1] + math.sin(angle) * distance
        
        if (ball_radius <= x <= size[0] - ball_radius and 
            ball_radius <= y <= size[1] - ball_radius):
            break
    
    base_angle = math.degrees(math.atan2(y - mouse_pos[1], x - mouse_pos[0]))
    final_angle = base_angle + random.uniform(-90, 90)
    
    circle_type = random.choice(['blue', 'yellow'])
    return FlyingCircle(x, y, final_angle, circle_type)

def spawn_green_wave():
    balls = []
    center_x = size[0] / 2
    center_y = size[1] / 2
    curve_dir = random.choice([-1, 1])
    
    for i in range(72):
        angle = i * 5
        if i % 12 == 0:
            circle_type = 'green_solid'
        else:
            circle_type = 'green_ghost'
        ball = FlyingCircle(center_x, center_y, angle, circle_type, curve_dir)
        balls.append(ball)
    
    return balls

clock = pygame.time.Clock()
font = pygame.font.Font(None, 80)

mouse_rect = pygame.Rect((0, 0), (20, 20))
flying_circles = []

GAME_DURATION = 60
WAVE_INTERVAL = 5
GREEN_START_SECOND = 30
GREEN_INTERVAL = 1

elapsed_frames = 0
game_over = False
won = False

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
    
    current_second = elapsed_frames // 60
    time_remaining = GAME_DURATION - current_second
    
    if time_remaining <= 0 and not game_over:
        print("You win!")
        game_over = True
        won = True
    
    if not game_over:
        if elapsed_frames == 0:
            mouse_pos = pygame.mouse.get_pos()
            for _ in range(3):
                flying_circles.append(spawn_ball_from_mouse(mouse_pos))
        
        if elapsed_frames > 0 and elapsed_frames % (WAVE_INTERVAL * 60) == 0:
            mouse_pos = pygame.mouse.get_pos()
            for _ in range(3):
                flying_circles.append(spawn_ball_from_mouse(mouse_pos))
        
        if current_second >= GREEN_START_SECOND:
            green_frame_offset = elapsed_frames - (GREEN_START_SECOND * 60)
            if green_frame_offset >= 0 and green_frame_offset % (GREEN_INTERVAL * 60) == 0:
                flying_circles.extend(spawn_green_wave())
    
    mouse_rect.center = pygame.mouse.get_pos()
    screen.fill((100, 100, 100))
    pygame.draw.ellipse(screen, (255, 0, 0), mouse_rect)
    
    to_remove = []
    for i, flyingcircle in enumerate(flying_circles):
        if flyingcircle.move():
            to_remove.append(i)
        else:
            flyingcircle.draw(screen)
        
        if not game_over and flyingcircle.solid:
            if flyingcircle.rect.colliderect(mouse_rect):
                print(current_second)
                game_over = True
                won = False
    
    for i in reversed(to_remove):
        del flying_circles[i]
    
    if not game_over:
        for flyingcircle in flying_circles:
            if flyingcircle.circle_type in ['blue', 'yellow']:
                if flyingcircle.rect.colliderect(mouse_rect):
                    print(current_second)
                    game_over = True
                    won = False
                    break
    
    score_surf = font.render(str(time_remaining), False, 'black')
    score_r = score_surf.get_rect(topleft=(10, 10))
    screen.blit(score_surf, score_r)
    
    pygame.display.update()
    clock.tick(60)
    
    if game_over:
        pygame.time.wait(1000)
        pygame.quit()
        sys.exit()
    
    elapsed_frames += 1
