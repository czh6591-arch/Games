
import pygame, sys, os

pygame.init()

def get_chinese_font(size):
    font_paths = [
        'C:/Windows/Fonts/msyh.ttc',
        'C:/Windows/Fonts/simhei.ttf',
        'C:/Windows/Fonts/simsun.ttc',
        'C:/Windows/Fonts/simkai.ttf',
    ]
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except:
                continue
    return pygame.font.Font(None, size)

screen = pygame.display.set_mode(screen_size:=(900,750))
pygame.display.set_caption('microsoft paint the great')
clock = pygame.time.Clock()
canvas_offset_x = 150
canvas_offset_y = 70
canvas_width = 600
canvas_height = 600
surface = pygame.Surface((canvas_width, canvas_height))
RED = ((255,0,0),(200,0,0))
GREEN = ((0,255,0),(0,200,0))
BLUE = ((0,0,255),(0,0,200))
BLACK = ((0,0,0),(50,50,50))
GREY = ((105,105,105),(128,128,128))
PINK = ((255,105,180),(255,182,193))
BROWN = ((139,69,19),(205,133,63))
PURPLE = ((75,0,130),(148,0,211))
RED2 = (0xC42847,0xDE3C4B)
GREEN2 = (0x172815,(0x3E5622))
YELLOW = (0xEC9F05, 0xF5BB00)
BLUE2 = (0x264653, 0x2A9D8F)
SOMECOL = (0xF4A261, 0xE9C46A)
WHITE = ((255,255,255),(220,220,220))

cols = [RED,GREEN,BLUE,BLACK,GREY,PINK,BROWN,PURPLE,RED2,GREEN2,YELLOW,BLUE2,SOMECOL]
distance = (screen_size[0] - 300)//len(cols)
pixels = []
lines = []
rectangles = []
ellipses = []
colors = []
mode = 0
pixel_size = 7
original_press_pos = None
current_tool = 0

class Button:
	def __init__(self, colors, width, height, pos, elevation, text='', text_color=(0,0,0), text_size=20):
		self.pressed = False
		self.elevation = elevation
		self.dynamic_elevation = elevation
		self.original_y_position = pos[1]
		self.text = text
		self.text_color = text_color
		self.text_size = text_size

		self.top_rect = pygame.Rect((pos), (width, height))
		self.top_color = colors[0]
		self.bottom_rect = pygame.Rect(pos, (width, elevation))
		self.bottom_color = colors[0]

		self.bottom_rect = pygame.Rect(pos, (width, elevation))
		self.colors = colors


	def draw(self):
		self.top_rect.y = self.original_y_position-self.dynamic_elevation

		self.bottom_rect.midtop = self.top_rect.midtop
		self.bottom_rect.height = self.top_rect.height + self.dynamic_elevation

		pygame.draw.rect(screen, self.bottom_color, self.bottom_rect, border_radius=11)
		pygame.draw.rect(screen, self.top_color, self.top_rect, border_radius=11)

		if self.text:
			font = get_chinese_font(self.text_size)
			text_surf = font.render(self.text, True, self.text_color)
			text_rect = text_surf.get_rect(center=self.top_rect.center)
			screen.blit(text_surf, text_rect)


	def check_click(self):
		mouse_pos = pygame.mouse.get_pos()
		if self.top_rect.collidepoint(mouse_pos):
			self.top_color = self.colors[1]
			if pygame.mouse.get_pressed()[0]:
				self.dynamic_elevation = 0
				self.pressed = True
			else:
				if self.pressed:
					self.dynamic_elevation = self.elevation
					self.pressed = False
					return True
		else:
			self.dynamic_elevation = self.elevation
			self.top_color = self.colors[0]
		return False

for num, tup in enumerate(cols):
	colors.append(Button(tup, 25, 25, (150 + distance*num, 20), 1))

tool_buttons = []
tool_names = ['绘制点', '绘制直线', '绘制方形', '绘制圆形']
for i, name in enumerate(tool_names):
	tool_buttons.append(Button(WHITE, 100, 40, (25, 100 + i * 60), 2, name, (0,0,0), 22))

class Slider:
	def __init__(self, x, y, width, height, min_val, max_val, initial_val):
		self.x = x
		self.y = y
		self.width = width
		self.height = height
		self.min_val = min_val
		self.max_val = max_val
		self.val = initial_val
		self.dragging = False
		self.knob_height = 20
		self.knob_rect = pygame.Rect(x, y + height - (initial_val - min_val) / (max_val - min_val) * height - self.knob_height // 2, width, self.knob_height)

	def draw(self):
		pygame.draw.rect(screen, (50, 50, 50), (self.x, self.y, self.width, self.height), border_radius=5)
		pygame.draw.rect(screen, (200, 200, 200), (self.x + 2, self.y + 2, self.width - 4, self.height - 4), border_radius=3)
		pygame.draw.rect(screen, (100, 100, 200), self.knob_rect, border_radius=5)
		font = get_chinese_font(20)
		text_surf = font.render(f'大小: {self.val}', True, (255,255,255))
		text_rect = text_surf.get_rect(center=(self.x + self.width // 2, self.y - 20))
		screen.blit(text_surf, text_rect)

	def handle_event(self, event):
		mouse_pos = pygame.mouse.get_pos()
		if event.type == pygame.MOUSEBUTTONDOWN:
			if self.knob_rect.collidepoint(mouse_pos):
				self.dragging = True
			elif self.x <= mouse_pos[0] <= self.x + self.width and self.y <= mouse_pos[1] <= self.y + self.height:
				self.dragging = True
				self._update_value(mouse_pos[1])
		elif event.type == pygame.MOUSEBUTTONUP:
			self.dragging = False
		elif event.type == pygame.MOUSEMOTION:
			if self.dragging:
				self._update_value(mouse_pos[1])

	def _update_value(self, mouse_y):
		clamped_y = max(self.y, min(mouse_y, self.y + self.height))
		relative_y = self.y + self.height - clamped_y
		self.val = int(self.min_val + (relative_y / self.height) * (self.max_val - self.min_val))
		self.val = max(self.min_val, min(self.val, self.max_val))
		self.knob_rect.y = self.y + self.height - (self.val - self.min_val) / (self.max_val - self.min_val) * self.height - self.knob_height // 2

brush_slider = Slider(775, 120, 30, 400, 1, 30, pixel_size)

current_color = (0,0,0)
while True:
	pos = list(pygame.mouse.get_pos())
	pos[0] -= canvas_offset_x
	pos[1] -= canvas_offset_y
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			sys.exit()
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_TAB:
				mode += 1
				if mode > 3:
					mode = 0
		brush_slider.handle_event(event)
		pixel_size = brush_slider.val

	for i, btn in enumerate(tool_buttons):
		if btn.check_click():
			current_tool = i
			if current_tool == 0:
				mode = 0
			elif current_tool == 1:
				mode = 2
			elif current_tool == 2:
				mode = 3
			elif current_tool == 3:
				mode = 4

	if pygame.mouse.get_pressed()[0]:
		on_canvas = 0 <= pos[0] < canvas_width and 0 <= pos[1] < canvas_height
		on_tool = any(btn.top_rect.collidepoint(pygame.mouse.get_pos()) for btn in tool_buttons)
		on_color = any(c.top_rect.collidepoint(pygame.mouse.get_pos()) for c in colors)
		on_slider = brush_slider.x <= pygame.mouse.get_pos()[0] <= brush_slider.x + brush_slider.width and brush_slider.y <= pygame.mouse.get_pos()[1] <= brush_slider.y + brush_slider.height

		if on_canvas and not on_tool and not on_color and not on_slider and not brush_slider.dragging:
			if mode == 0:
				rect = pygame.Rect((pos[0]-pixel_size//2,pos[1]-pixel_size//2), (pixel_size,pixel_size))
				if not any(p['rect'] == rect for p in pixels):
					pixels.append({'rect':rect, 'col':current_color})
			elif mode == 1:
				rect = pygame.Rect((pos[0]-14, pos[1]-14), (30,30))
				for pixel in pixels[:]:
					if rect.colliderect(pixel['rect']):
						try:
							pixels.remove(pixel)
						except ValueError:
							pass
			elif mode in [2, 3, 4]:
				if not original_press_pos:
					original_press_pos = list(pygame.mouse.get_pos())
					original_press_pos[0] -= canvas_offset_x
					original_press_pos[1] -= canvas_offset_y
	else:
		if mode == 2 and original_press_pos:
			line = [(original_press_pos[0], original_press_pos[1]), (pos[0], pos[1])]
			lines.append({'line':line, 'col':current_color, 'width':pixel_size})
			original_press_pos = None
		elif mode == 3 and original_press_pos:
			rect_x = min(original_press_pos[0], pos[0])
			rect_y = min(original_press_pos[1], pos[1])
			rect_w = abs(pos[0] - original_press_pos[0])
			rect_h = abs(pos[1] - original_press_pos[1])
			rectangles.append({'rect': pygame.Rect(rect_x, rect_y, rect_w, rect_h), 'col': current_color, 'width': pixel_size})
			original_press_pos = None
		elif mode == 4 and original_press_pos:
			rect_x = min(original_press_pos[0], pos[0])
			rect_y = min(original_press_pos[1], pos[1])
			rect_w = abs(pos[0] - original_press_pos[0])
			rect_h = abs(pos[1] - original_press_pos[1])
			ellipses.append({'rect': pygame.Rect(rect_x, rect_y, rect_w, rect_h), 'col': current_color, 'width': pixel_size})
			original_press_pos = None

	screen.fill((77, 74, 66))
	screen.blit(surface, (canvas_offset_x, canvas_offset_y))
	surface.fill((255, 255, 255))

	for pixel in pixels:
		pygame.draw.rect(surface, pixel['col'], pixel['rect'])
	for line in lines:
		pygame.draw.line(surface, line['col'], line['line'][0], line['line'][1], line.get('width', 4))
	for rect_obj in rectangles:
		pygame.draw.rect(surface, rect_obj['col'], rect_obj['rect'], rect_obj.get('width', 4))
	for ell in ellipses:
		if ell['rect'].width > 0 and ell['rect'].height > 0:
			pygame.draw.ellipse(surface, ell['col'], ell['rect'], ell.get('width', 4))

	on_canvas = 0 <= pos[0] < canvas_width and 0 <= pos[1] < canvas_height
	if mode == 0:
		rect = pygame.Rect((pos[0]-pixel_size//2,pos[1]-pixel_size//2), (pixel_size,pixel_size))
		if on_canvas:
			pygame.draw.rect(surface, current_color, rect)
	elif mode == 1:
		rect = pygame.Rect((pos[0]-14, pos[1]-14), (30,30))
		if on_canvas:
			pygame.draw.rect(surface, (0,0,0), rect, 1)
	elif mode == 2 and pygame.mouse.get_pressed()[0] and original_press_pos:
		if on_canvas:
			pygame.draw.aaline(surface, current_color, (original_press_pos[0], original_press_pos[1]), (pos[0], pos[1]))
	elif mode == 3 and pygame.mouse.get_pressed()[0] and original_press_pos:
		if on_canvas:
			rect_x = min(original_press_pos[0], pos[0])
			rect_y = min(original_press_pos[1], pos[1])
			rect_w = abs(pos[0] - original_press_pos[0])
			rect_h = abs(pos[1] - original_press_pos[1])
			pygame.draw.rect(surface, current_color, pygame.Rect(rect_x, rect_y, rect_w, rect_h), pixel_size)
	elif mode == 4 and pygame.mouse.get_pressed()[0] and original_press_pos:
		if on_canvas:
			rect_x = min(original_press_pos[0], pos[0])
			rect_y = min(original_press_pos[1], pos[1])
			rect_w = abs(pos[0] - original_press_pos[0])
			rect_h = abs(pos[1] - original_press_pos[1])
			if rect_w > 0 and rect_h > 0:
				pygame.draw.ellipse(surface, current_color, pygame.Rect(rect_x, rect_y, rect_w, rect_h), pixel_size)

	for i, btn in enumerate(tool_buttons):
		if i == current_tool:
			btn.top_color = (150, 150, 255)
		else:
			btn.top_color = btn.colors[0]
		btn.draw()
		btn.check_click()

	for button in colors:
		button.draw()
		col = button.check_click()
		if col:
			current_color = col

	brush_slider.draw()

	pygame.draw.rect(screen, (0,0,0), (canvas_offset_x-2, canvas_offset_y-2, canvas_width+4, canvas_height+4), 2)

	font = get_chinese_font(22)
	tool_texts = ['点', '直线', '方形', '圆形']
	status_text = f'当前工具: {tool_texts[current_tool]} | 颜色: RGB{current_color} | 画笔大小: {pixel_size}'
	status_surf = font.render(status_text, True, (255,255,255))
	screen.blit(status_surf, (10, screen_size[1] - 30))

	pygame.display.update()
	clock.tick(60)
