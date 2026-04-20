import pygame, sys
from math import sin, cos, tan, pi

def auto_complete_parentheses(expr):
    """自动补全缺失的右括号"""
    balance = 0
    for char in expr:
        if char == '(':
            balance += 1
        elif char == ')':
            balance -= 1
    
    if balance > 0:
        expr += ')' * balance
    return expr

def auto_insert_multiplication(expr):
    """自动添加省略的乘号"""
    functions = ['sin(', 'cos(', 'tan(']
    result = []
    i = 0
    n = len(expr)
    
    # 用于跟踪前一个标记的类型
    prev_type = None
    
    while i < n:
        # 检查当前位置是否是函数名开始
        is_function = False
        for func in functions:
            if i + len(func) <= n and expr[i:i+len(func)] == func:
                # 这是一个函数
                # 检查前一个标记是否需要乘号
                if prev_type in ['digit', ')', 'pi']:
                    result.append('*')
                
                result.append(func)
                prev_type = 'function'
                i += len(func)
                is_function = True
                break
        
        if is_function:
            continue
        
        # 检查当前位置是否是 'pi'
        if i + 2 <= n and expr[i:i+2] == 'pi':
            # 检查前一个标记是否需要乘号
            if prev_type in ['digit', ')']:
                result.append('*')
            
            result.append('pi')
            prev_type = 'pi'
            i += 2
            continue
        
        # 普通字符
        current_char = expr[i]
        
        # 检查当前字符类型
        if current_char.isdigit():
            current_type = 'digit'
            # 检查是否需要在数字前添加乘号
            if prev_type in [')', 'pi']:
                result.append('*')
        elif current_char == ')':
            current_type = ')'
        elif current_char == '(':
            current_type = '('
            # 检查是否需要在 '(' 前添加乘号
            if prev_type in ['digit', ')', 'pi']:
                result.append('*')
        elif current_char in '+-*/':
            current_type = 'operator'
        else:
            current_type = 'other'
        
        result.append(current_char)
        prev_type = current_type
        i += 1
    
    return ''.join(result)

pygame.init()
screen = pygame.display.set_mode((500,500))
pygame.display.set_caption('Calc')
gui_font = pygame.font.Font(None, 30)
bigger_gui_font = pygame.font.Font(None, 70)
clock = pygame.time.Clock()
calc_surf = pygame.Surface((400,200))

class Button:
	def __init__(self, text, width, height, pos, elevation):
		self.pressed = False
		self.elevation = elevation
		self.dynamic_elevation = elevation
		self.original_y_position = pos[1]

		self.top_rect = pygame.Rect((pos), (width, height))
		self.top_color = '#475F77'

		self.bottom_rect = pygame.Rect(pos, (width, elevation))
		self.bottom_color = '#354B5E'

		self.text = text
		self.text_surf = gui_font.render(text, True, "#FFFFFF")
		self.text_rect = self.text_surf.get_rect(center = self.top_rect.center)

	def draw(self):
		self.top_rect.y = self.original_y_position-self.dynamic_elevation
		self.text_rect.center = self.top_rect.center

		self.bottom_rect.midtop = self.top_rect.midtop
		self.bottom_rect.height = self.top_rect.height + self.dynamic_elevation

		pygame.draw.rect(screen, self.bottom_color, self.bottom_rect, border_radius=11)
		pygame.draw.rect(screen, self.top_color, self.top_rect, border_radius=11)
		screen.blit(self.text_surf, self.text_rect)
		return self.check_click()

	def check_click(self):
		mouse_pos = pygame.mouse.get_pos()
		if self.top_rect.collidepoint(mouse_pos):
			self.top_color = '#D74B4B'
			if pygame.mouse.get_pressed()[0]:
				self.dynamic_elevation = 0
				self.pressed = True
			else:
				if self.pressed:
					self.dynamic_elevation = self.elevation
					self.pressed = False
					return self.text
		else:
			self.dynamic_elevation = self.elevation
			self.top_color = '#475F77'

lst = []
i = 200
ANS = '0'
for num, title in enumerate(['AC','ANS','sin(','tan(','cos(','pi','1','2','3','+','-','4','5','6','*','/','7','8','9','**','//','0','(',')','=']):
	i += 50 if not num%5 else 0
	lst.append(Button(title, 50, 40, ((100+(50*(num%5))+(10*(num%5))), i), 6))

eq = ''
eqd = False
veq = ''

while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			sys.exit()

	screen.fill((77, 74, 66))
	for button in lst:
		h = button.draw()
		if h:
			if eqd:
				eqd = False
				veq = ''
			if h == 'AC':
				eq = ''
				veq = ''
			elif h == '=':
				try:
					# 先添加省略的乘号，再补全括号
					processed_eq = auto_insert_multiplication(eq)
					processed_eq = auto_complete_parentheses(processed_eq)
					veq = str(eval(processed_eq))
					ANS = veq
				except Exception as e:
					veq = 'Error'
				eq = ''
				eqd = True
			elif h == 'ANS':
				veq += ANS
				eq += ANS
			else:
				eq += h
				veq += h
				if len(veq) > 12:
					veq = veq[1:]
	screen.blit(calc_surf, (50, 30))
	calc_surf.fill('white')
	text_surf = bigger_gui_font.render(veq, True, (0,0,0))
	text_rect = text_surf.get_rect(topleft = ((135, 70) if veq == 'Error' else (25,75)))
	calc_surf.blit(text_surf, text_rect)
	pygame.display.update()
	clock.tick(60)
