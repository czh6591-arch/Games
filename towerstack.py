import pygame, random, sys

pygame.init()

screen_width, screen_height = 400, 600

SCORE_FONT = pygame.font.SysFont('comicsans', 40)
BUTTON_FONT = pygame.font.SysFont('comicsans', 30)
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Stack towers")

BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 212, 69)
WHITE = (255, 255, 255)
PINK = (255, 105, 180)
GRAY = (128, 128, 128)

colors = [RED, BLUE, GREEN, YELLOW, WHITE, PINK]

HIDDEN_BLOCK_CHANCE = 0.2
MAX_UNDO = 3

class Block:
    def __init__(self, length, y=screen_height-50, is_hidden=False, color=None):
        self.is_hidden = is_hidden
        self.color = color if color else random.choice(colors)
        self.shape = pygame.Rect((screen_width // 4, y), (length, 50))
        self.opacity = 255
        self.flicker_direction = -5

class GameState:
    def __init__(self):
        self.length = 200
        self.score = 0
        self.rectangles = []
        self.move_left = True
        self.cur_rec_y = screen_height - 350
        self.cur_rec_x = screen_width // 4
        self.last_block_color = None
        self.last_block_hidden = False

cur_rec = None
move_left = True
clock = pygame.time.Clock()
length = 200
score = 0
rectangles = [Block(200), Block(200, screen_height - 100)]
going_down = False
went_down = 0
undo_count = MAX_UNDO
history = []
game_over = False
flicker_time = 0

def create_block(length_val, y, is_hidden_override=None, color_override=None):
    is_hidden = False
    if is_hidden_override is not None:
        is_hidden = is_hidden_override
    else:
        is_hidden = random.random() < HIDDEN_BLOCK_CHANCE
    return Block(length_val, y, is_hidden, color_override)

def save_state():
    global history, undo_count, length, score, rectangles, move_left, cur_rec
    if undo_count <= 0:
        return
    
    state = GameState()
    state.length = length
    state.score = score
    state.move_left = move_left
    for block in rectangles:
        new_block = Block(block.shape.width, block.shape.y, block.is_hidden, block.color)
        new_block.shape.x = block.shape.x
        state.rectangles.append(new_block)
    if cur_rec:
        state.cur_rec_y = cur_rec.shape.y
        state.cur_rec_x = cur_rec.shape.x
        state.last_block_color = cur_rec.color
        state.last_block_hidden = cur_rec.is_hidden
    elif len(rectangles) >= 2:
        state.last_block_color = rectangles[-1].color
        state.last_block_hidden = rectangles[-1].is_hidden
    
    history.append(state)
    if len(history) > MAX_UNDO:
        history.pop(0)

def undo():
    global history, undo_count, length, score, rectangles, move_left, cur_rec, going_down, game_over
    if undo_count <= 0 or len(history) == 0:
        return False
    
    state = history.pop()
    undo_count -= 1
    length = state.length
    score = state.score
    move_left = state.move_left
    
    rectangles.clear()
    for block in state.rectangles:
        new_block = Block(block.shape.width, block.shape.y, block.is_hidden, block.color)
        new_block.shape.x = block.shape.x
        rectangles.append(new_block)
    
    if len(rectangles) > 0:
        cur_rec = rectangles[-1]
    else:
        cur_rec = None
    
    going_down = False
    game_over = False
    return True

def draw_button(text, x, y, width, height, color, hover_color):
    mouse_pos = pygame.mouse.get_pos()
    button_rect = pygame.Rect(x, y, width, height)
    is_hover = button_rect.collidepoint(mouse_pos)
    pygame.draw.rect(screen, hover_color if is_hover else color, button_rect)
    text_surf = BUTTON_FONT.render(text, 1, WHITE)
    screen.blit(text_surf, (x + width // 2 - text_surf.get_width() // 2, 
                             y + height // 2 - text_surf.get_height() // 2))
    return button_rect

def draw_block(block, is_flickering=False):
    if block.is_hidden and not is_flickering:
        return
    if block.is_hidden and is_flickering:
        global flicker_time
        flicker_time += 1
        if flicker_time % 5 == 0:
            block.opacity += block.flicker_direction
            if block.opacity <= 100 or block.opacity >= 255:
                block.flicker_direction *= -1
        
        temp_surf = pygame.Surface((block.shape.width, block.shape.height), pygame.SRCALPHA)
        temp_surf.fill((block.color[0], block.color[1], block.color[2], block.opacity))
        screen.blit(temp_surf, (block.shape.x, block.shape.y))
    else:
        pygame.draw.rect(screen, block.color, block.shape)

def game_over_screen():
    global game_over, cur_rec, going_down, rectangles, length, score, undo_count
    overlay = pygame.Surface((screen_width, screen_height))
    overlay.set_alpha(200)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))
    
    lost_text = SCORE_FONT.render("You Lost!", 1, RED)
    score_text = SCORE_FONT.render("Score: " + str(score), 1, WHITE)
    undo_text = SCORE_FONT.render("Undos Left: " + str(undo_count), 1, GREEN if undo_count > 0 else RED)
    
    screen.blit(lost_text, (screen_width // 2 - lost_text.get_width() // 2, 100))
    screen.blit(score_text, (screen_width // 2 - score_text.get_width() // 2, 160))
    screen.blit(undo_text, (screen_width // 2 - undo_text.get_width() // 2, 220))
    
    retry_btn = draw_button("Retry", 50, 350, 120, 60, GREEN, (0, 200, 0))
    quit_btn = draw_button("Quit", 230, 350, 120, 60, RED, (200, 0, 0))
    
    pygame.display.update()
    
    while game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if retry_btn.collidepoint(mouse_pos):
                    if undo_count > 0 and len(history) > 0:
                        undo()
                        game_over = False
                        return
                elif quit_btn.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q and undo_count > 0 and len(history) > 0:
                    undo()
                    game_over = False
                    return
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
        
        clock.tick(30)

def main_game_loop():
    global cur_rec, move_left, going_down, went_down, length, score, rectangles, undo_count, game_over, flicker_time
    
    while True:
        if game_over:
            game_over_screen()
            continue
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and cur_rec and not going_down:
                    h = rectangles[-2]
                    h_right = h.shape.x + h.shape.width
                    cover_right = cur_rec.shape.x + cur_rec.shape.width
                    
                    save_state()
                    
                    if cover_right != h_right:
                        if cover_right < h_right:
                            length -= h_right - cover_right
                            cur_rec.shape.x = rectangles[-2].shape.x
                        elif cover_right > h_right:
                            length -= cover_right - h_right
                            cur_rec.shape.x = h_right - length
                        
                        if length <= 0:
                            game_over = True
                            break
                        score += 1
                    
                    while not cur_rec.shape.colliderect(rectangles[-2].shape):
                        cur_rec.shape.y += 1
                    cur_rec.shape.y -= 1
                    cur_rec.shape.width = length
                    going_down = True
                    went_down = 0
                
                elif event.key == pygame.K_q and not going_down:
                    undo()
        
        if game_over:
            continue
        
        if going_down:
            went_down += 3
            for rectangle in rectangles:
                rectangle.shape.y += 3
            
            if went_down >= 48:
                going_down = False
                went_down = 0
                cur_rec = None
        
        if not cur_rec:
            last_color = None
            last_hidden = False
            if len(rectangles) >= 2:
                last_color = rectangles[-1].color
                last_hidden = rectangles[-1].is_hidden
            cur_rec = create_block(length, screen_height - 350, None, last_color)
            rectangles.append(cur_rec)
            flicker_time = 0
        
        if cur_rec and not going_down:
            if move_left:
                cur_rec.shape.x -= 3
                if cur_rec.shape.x <= 0:
                    move_left = False
            else:
                cur_rec.shape.x += 3
                if (cur_rec.shape.x + cur_rec.shape.width) >= screen_width:
                    move_left = True
        
        screen.fill(BLACK)
        
        for num, rectangle in enumerate(rectangles):
            if not rectangle.shape.y > screen_width + 200:
                if rectangle == cur_rec and not going_down:
                    draw_block(rectangle, is_flickering=True)
                else:
                    draw_block(rectangle)
        
        score_text = SCORE_FONT.render("Score: " + str(score), 1, RED)
        undo_text = SCORE_FONT.render("Undo: " + str(undo_count), 1, GREEN)
        screen.blit(score_text, (10, 10))
        screen.blit(undo_text, (screen_width - undo_text.get_width() - 10, 10))
        
        if undo_count > 0:
            hint_text = pygame.font.SysFont('comicsans', 20).render("Press Q to Undo", 1, GRAY)
            screen.blit(hint_text, (10, screen_height - 30))
        
        pygame.display.update()
        clock.tick(60)

main_game_loop()
