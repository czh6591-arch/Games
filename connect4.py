
import pygame, sys

def get_chinese_font(size):
	"""尝试获取支持中文的字体"""
	try:
		pygame.font.init()
		font_names = ["simhei", "msyh", "simsun", "microsoftyahei", "fangsong", "STHeiti", "Arial Unicode MS"]
		for name in font_names:
			try:
				font = pygame.font.SysFont(name, size)
				test_surface = font.render("测试", True, (0, 0, 0))
				return font
			except:
				continue
		try:
			font_path = pygame.font.match_font('simhei')
			if font_path:
				return pygame.font.Font(font_path, size)
		except:
			pass
	except:
		pass
	return pygame.font.Font(None, size)


def has_won_connect4(board):
	"""Checks if game is over"""
	height = 6
	width = 7
	for x in range(height):
		for y in range(width - 3):
			if (
				board[x][y] == board[x][y + 1]
				and board[x][y] == board[x][y + 2]
				and board[x][y] == board[x][y + 3]
				and board[x][y] != " "
			):
				return True
	for x in range(height - 3):
		for y in range(width):
			if (
				board[x][y] == board[x + 1][y]
				and board[x][y] == board[x + 2][y]
				and board[x][y] == board[x + 3][y]
				and board[x][y] != " "
			):
				return True
	for x in range(height - 3):
		for y in range(width - 3):
			if (
				board[x][y] == board[x + 1][y + 1]
				and board[x][y] == board[x + 2][y + 2]
				and board[x][y] == board[x + 3][y + 3]
				and board[x][y] != " "
			):
				return True
	for x in range(height - 3):
		for y in range(3, width):
			if (
				board[x][y] == board[x + 1][y - 1]
				and board[x][y] == board[x + 2][y - 2]
				and board[x][y] == board[x + 3][y - 3]
				and board[x][y] != " "
			):
				return True
	num = 0
	for row in board:
		for column in row:
			if column != " ":
				num += 1
	if num == (len(board) * len(board[0])):
		return False
	return None

def format_board(board):
    toDisplay = ""
    for y in range(6):
        for x in range(6):
            toDisplay += board[y][x] + '|'
        toDisplay += board[y][6] + "\n"
    toDisplay += "1|2|3|4|5|6|7|"
    return toDisplay

def place_token(board, turn, x, lst):
	y = 0
	while y <= 6:
		if y == 6:
			try:
				lst.pop()
				break
			except ValueError:
				pass
		if board[5 - y][x] == " ":
			board[5 - y][x] = turn
			break
		else:
			y += 1
	return board

def swap_columns(board, col1, col2):
	"""交换棋盘上的两列"""
	for row in board:
		row[col1], row[col2] = row[col2], row[col1]
	return board

def update_tokens_positions(board, reds, blues):
	"""根据棋盘状态更新所有棋子的位置"""
	reds.clear()
	blues.clear()
	for row in range(6):
		for col in range(7):
			if board[row][col] == 'r':
				token = pygame.Rect((col*100, row*100), (100, 100))
				reds.append(token)
			elif board[row][col] == 'b':
				token = pygame.Rect((col*100, row*100), (100, 100))
				blues.append(token)

def apply_gravity(board):
	"""对棋盘应用重力，让棋子下落到底部"""
	for col in range(7):
		# 收集该列的所有非空格子
		column = [board[row][col] for row in range(6) if board[row][col] != " "]
		# 填充空格子在上方
		for row in range(6):
			if row < 6 - len(column):
				board[row][col] = " "
			else:
				board[row][col] = column[row - (6 - len(column))]
	return board

pygame.init()
screen = pygame.display.set_mode(size:=(700,750))
pygame.display.set_caption("Connect4")
clock = pygame.time.Clock()

reds = []
blues = []
rects = []

falling = False
turn = 'r'
x = False

power_ups = {
    'swap': {'used': False, 'active': False, 'selected': []},
    'delete': {'used': False, 'active': False, 'selected': None},
    'push': {'used': False, 'active': False}
}

font = get_chinese_font(36)
small_font = get_chinese_font(24)

BOARD_HEIGHT = 600
for i in range(7):
	rect = pygame.Rect((i*100,0), (100, BOARD_HEIGHT))
	rects.append(rect)

board = [[" " for _ in range(7)] for i in range(6)]

while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			sys.exit()
		
		# 键盘事件处理 - 道具激活
		if event.type == pygame.KEYDOWN:
			# Q键 - 交换列道具
			if event.key == pygame.K_q and not power_ups['swap']['used'] and not falling:
				if power_ups['swap']['active']:
					# 再次按下Q键，执行交换
					if len(power_ups['swap']['selected']) == 2:
						col1, col2 = power_ups['swap']['selected']
						board = swap_columns(board, col1, col2)
						board = apply_gravity(board)
						update_tokens_positions(board, reds, blues)
						power_ups['swap']['used'] = True
					power_ups['swap']['active'] = False
					power_ups['swap']['selected'] = []
				else:
					# 第一次按下Q键，激活交换模式
					power_ups['swap']['active'] = True
					power_ups['swap']['selected'] = []
					# 关闭其他道具
					power_ups['delete']['active'] = False
					power_ups['delete']['selected'] = None
			
			# W键 - 删除列道具
			elif event.key == pygame.K_w and not power_ups['delete']['used'] and not falling:
				if power_ups['delete']['active']:
					# 再次按下W键，执行删除
					if power_ups['delete']['selected'] is not None:
						col = power_ups['delete']['selected']
						for row in range(6):
							board[row][col] = " "
						board = apply_gravity(board)
						update_tokens_positions(board, reds, blues)
						power_ups['delete']['used'] = True
					power_ups['delete']['active'] = False
					power_ups['delete']['selected'] = None
				else:
					# 第一次按下W键，激活删除模式
					power_ups['delete']['active'] = True
					power_ups['delete']['selected'] = None
					# 关闭其他道具
					power_ups['swap']['active'] = False
					power_ups['swap']['selected'] = []
			
			# E键 - 大力推动道具
			elif event.key == pygame.K_e and not power_ups['push']['used'] and not falling:
				# 从右往左遍历所有棋子，推动到最右侧
				for row in range(6):
					# 收集该行的所有非空格子
					row_tokens = [board[row][col] for col in range(7) if board[row][col] != " "]
					# 将棋子推到最右侧
					for col in range(7):
						if col < 7 - len(row_tokens):
							board[row][col] = " "
						else:
							board[row][col] = row_tokens[col - (7 - len(row_tokens))]
				# 应用重力
				board = apply_gravity(board)
				update_tokens_positions(board, reds, blues)
				power_ups['push']['used'] = True
		
		# 鼠标事件处理
		if event.type == pygame.MOUSEBUTTONDOWN and not falling:
			# 交换模式下的鼠标点击
			if power_ups['swap']['active']:
				for i, rect in enumerate(rects):
					if rect.collidepoint(event.pos):
						# 左键点击 - 选择列
						if event.button == 1:
							# 最多选择2列
							if len(power_ups['swap']['selected']) < 2 and i not in power_ups['swap']['selected']:
								power_ups['swap']['selected'].append(i)
						# 右键点击 - 取消选择
						elif event.button == 3:
							if i in power_ups['swap']['selected']:
								power_ups['swap']['selected'].remove(i)
						break
			
			# 删除模式下的鼠标点击
			elif power_ups['delete']['active']:
				for i, rect in enumerate(rects):
					if rect.collidepoint(event.pos):
						# 左键点击 - 选择列
						if event.button == 1:
							power_ups['delete']['selected'] = i
						# 右键点击 - 取消选择
						elif event.button == 3:
							power_ups['delete']['selected'] = None
						break
			
			# 正常游戏模式
			else:
				for rect in rects:
					if rect.collidepoint(event.pos):
						token = pygame.Rect((rect.x, -100), (100, 100))
						if turn == 'r':
							reds.append(token)
						else:
							blues.append(token)
						falling = token
						x = rect.x//100
						turn = 'b' if turn == 'r' else 'r'
						break


	screen.fill((255,255,255))
	
	# 绘制选中列的高亮
	if power_ups['swap']['active']:
		for col in power_ups['swap']['selected']:
			highlight_rect = pygame.Rect((col*100, 0), (100, 600))
			pygame.draw.rect(screen, (255, 255, 0), highlight_rect, 3)
	elif power_ups['delete']['active'] and power_ups['delete']['selected'] is not None:
		col = power_ups['delete']['selected']
		highlight_rect = pygame.Rect((col*100, 0), (100, 600))
		pygame.draw.rect(screen, (255, 100, 100), highlight_rect, 3)
	
	for red in reds:
		if red == falling:
			red.y += 10
			if (red.y+red.h) >= BOARD_HEIGHT:
				falling = False
				board = place_token(board, 'b' if turn == 'r' else 'r', x, reds)
				x = False
			elif red.collidelist([i for i in reds if i != red]) != -1:
				red.y -= 10
				falling = False
				board = place_token(board, 'b' if turn == 'r' else 'r', x, reds)
				x = False
			elif red.collidelist(blues) != -1:
				red.y -= 10
				falling = False
				board = place_token(board, 'b' if turn == 'r' else 'r', x, reds)
				x = False
		pygame.draw.ellipse(screen, (255,0,0), red)
		pygame.draw.ellipse(screen, (0,0,0), red, 1)
	for blue in blues:
		if blue == falling:
			blue.y += 10
			if (blue.y+blue.h) >= BOARD_HEIGHT:
				falling = False
				board = place_token(board, 'b' if turn == 'r' else 'r', x, blues)
				x = False
			elif blue.collidelist([i for i in blues if i != blue]) != -1:
				blue.y -= 10
				falling = False
				board = place_token(board, 'b' if turn == 'r' else 'r', x, blues)
				x = False
			elif blue.collidelist(reds) != -1:
				blue.y -= 10
				falling = False
				board = place_token(board, 'b' if turn == 'r' else 'r', x, blues)
				x = False
		pygame.draw.ellipse(screen, (0,0,255), blue)
		pygame.draw.ellipse(screen, (0,0,0), blue, 1)
	for rect in rects:
		pygame.draw.rect(screen, (0,0,0), rect, 1)
	
	# 绘制道具状态面板（高度从100增加到150）
	panel_rect = pygame.Rect((0, 600), (700, 150))
	pygame.draw.rect(screen, (240, 240, 240), panel_rect)
	pygame.draw.line(screen, (0,0,0), (0, 600), (700, 600), 2)
	
	# 第一行：道具状态（均匀分布，确保不重叠）
	# 计算每个道具的文本宽度
	swap_text = f"Q: 交换{'(已用)' if power_ups['swap']['used'] else ''}"
	swap_color = (150, 150, 150) if power_ups['swap']['used'] else (0, 0, 0)
	if power_ups['swap']['active']:
		swap_color = (255, 150, 0)
	swap_surface = small_font.render(swap_text, True, swap_color)
	swap_width = swap_surface.get_width()
	
	delete_text = f"W: 删除{'(已用)' if power_ups['delete']['used'] else ''}"
	delete_color = (150, 150, 150) if power_ups['delete']['used'] else (0, 0, 0)
	if power_ups['delete']['active']:
		delete_color = (255, 150, 0)
	delete_surface = small_font.render(delete_text, True, delete_color)
	delete_width = delete_surface.get_width()
	
	push_text = f"E: 推动{'(已用)' if power_ups['push']['used'] else ''}"
	push_color = (150, 150, 150) if power_ups['push']['used'] else (0, 0, 0)
	push_surface = small_font.render(push_text, True, push_color)
	push_width = push_surface.get_width()
	
	# 第一行：三个道具提示均匀分布（整行，不与回合提示冲突）
	# 计算间距：总宽度660像素，分成4个间隔
	# 位置：20, 20 + 220, 20 + 440 (均匀分布)
	screen.blit(swap_surface, (20, 605))
	screen.blit(delete_surface, (240, 605))
	screen.blit(push_surface, (460, 605))
	
	# 第二行：当前回合（右对齐，单独一行）
	turn_text = f"回合: {'红方' if turn == 'r' else '蓝方'}"
	turn_surface = small_font.render(turn_text, True, (255, 0, 0) if turn == 'r' else (0, 0, 255))
	turn_width = turn_surface.get_width()
	screen.blit(turn_surface, (680 - turn_width, 635))
	
	# 第三行：模式状态（与回合提示在同一行，但左对齐）
	if power_ups['swap']['active']:
		line1 = f"交换模式: 已选择 {len(power_ups['swap']['selected'])}/2 列"
		if power_ups['swap']['selected']:
			cols = ", ".join([str(c+1) for c in power_ups['swap']['selected']])
			line1 += f" (列 {cols})"
		line1_surface = small_font.render(line1, True, (255, 150, 0))
		screen.blit(line1_surface, (20, 655))
		
		# 第四行：操作提示
		line2 = "操作: 左键选择列, 右键取消, 再按Q执行"
		line2_surface = small_font.render(line2, True, (100, 100, 100))
		screen.blit(line2_surface, (20, 680))
		
		# 第五行：提示
		line3 = "提示: 需选择2列才能交换"
		line3_surface = small_font.render(line3, True, (100, 100, 100))
		screen.blit(line3_surface, (20, 705))
		
	elif power_ups['delete']['active']:
		selected_info = f" (已选列 {power_ups['delete']['selected'] + 1})" if power_ups['delete']['selected'] is not None else ""
		line1 = f"删除模式: 左键选择要删除的列{selected_info}"
		line1_surface = small_font.render(line1, True, (255, 150, 0))
		screen.blit(line1_surface, (20, 655))
		
		line2 = "操作: 左键选择列, 右键取消, 再按W执行"
		line2_surface = small_font.render(line2, True, (100, 100, 100))
		screen.blit(line2_surface, (20, 680))
		
		line3 = "警告: 删除后该列所有棋子消失"
		line3_surface = small_font.render(line3, True, (200, 50, 50))
		screen.blit(line3_surface, (20, 705))
		
	else:
		line1 = "正常模式: 点击任意列放置棋子"
		line1_surface = small_font.render(line1, True, (0, 100, 0))
		screen.blit(line1_surface, (20, 655))
		
		line2 = "按Q交换 | 按W删除 | 按E推动"
		line2_surface = small_font.render(line2, True, (100, 100, 100))
		screen.blit(line2_surface, (20, 680))
		
		line3 = "每种道具单局只能用一次"
		line3_surface = small_font.render(line3, True, (100, 100, 100))
		screen.blit(line3_surface, (20, 705))
	
	if has_won_connect4(board):
		print(('blue' if turn == 'r' else 'red') + ' has won connect4')
		pygame.quit()
		sys.exit()
	pygame.display.update()
	clock.tick(60)
