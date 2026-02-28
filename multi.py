import pygame
import random
import time
import socket
import threading
import json
from pygame import Rect
from typing import Dict, List, Tuple, Optional, Any, Union
from enum import Enum, auto
from leaderboard import draw_back_button
from leaderboard import add_score

# Server configuration
HOST = '192.168.87.203'
PORT = 5555

pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
GRID_WIDTH = 10
GRID_HEIGHT = 20
BLOCK_SIZE = 30
GRID_OFFSET_X = 180
GRID_OFFSET_Y = 50
CHAT_WIDTH = 300
CHAT_HEIGHT = 200
CHAT_INPUT_HEIGHT = 40

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

background_image = pygame.image.load("tetris4.png").convert()
background_image = pygame.transform.scale(background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

lobby_image = pygame.image.load("tetris5.png").convert()
lobby_image = pygame.transform.scale(lobby_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

result_image = pygame.image.load("tetris2.png").convert()
result_image = pygame.transform.scale(result_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

# Colors
BLACK2 = (30, 30, 30)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
MAGENTA = (255, 0, 255)
ORANGE = (255, 165, 0)
DARK_BLUE = (0, 0, 139)
BG_COLOR = (25, 25, 50)
GRID_LINE_COLOR = (60, 60, 90)
GHOST_ALPHA = 128
OPPONENT_COLOR = (200, 0, 0)
CHAT_BG_COLOR = (20, 20, 40)
CHAT_TEXT_COLOR = (200, 200, 200)
CHAT_INPUT_COLOR = (40, 40, 80)

# Game states
class GameState(Enum):
    LOGIN = auto()
    LOBBY = auto()
    COUNTDOWN = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    RESULT = auto()

# Tetromino shapes and colors
SHAPE_COLORS = {
    'I': CYAN,
    'O': YELLOW,
    'T': MAGENTA,
    'L': ORANGE,
    'J': DARK_BLUE,
    'S': GREEN,
    'Z': RED
}

SHAPES = {
    'I': [['.....',
           '.....',
           'IIII.',
           '.....',
           '.....'],
          ['.....',
           '..I..',
           '..I..',
           '..I..',
           '..I..']],
    'O': [['.....',
           '.....',
           '.OO..',
           '.OO..',
           '.....']],
    'T': [['.....',
           '.....',
           '.TTT.',
           '..T..',
           '.....'],
          ['.....',
           '..T..',
           '.TT..',
           '..T..',
           '.....'],
          ['.....',
           '.....',
           '..T..',
           '.TTT.',
           '.....'],
          ['.....',
           '..T..',
           '..TT.',
           '..T..',
           '.....']],
    'L': [['.....',
           '.....',
           '.LLL.',
           '.L...',
           '.....'],
          ['.....',
           '..L..',
           '..L..',
           '..LL.',
           '.....'],
          ['.....',
           '.....',
           '...L.',
           '.LLL.',
           '.....'],
          ['.....',
           '.LL..',
           '..L..',
           '..L..',
           '.....']],
    'J': [['.....',
           '.....',
           '.JJJ.',
           '...J.',
           '.....'],
          ['.....',
           '..JJ.',
           '..J..',
           '..J..',
           '.....'],
          ['.....',
           '.....',
           '.J...',
           '.JJJ.',
           '.....'],
          ['.....',
           '..J..',
           '..J..',
           '.JJ..',
           '.....']],
    'S': [['.....',
           '.....',
           '..SS.',
           '.SS..',
           '.....'],
          ['.....',
           '..S..',
           '..SS.',
           '...S.',
           '.....']],
    'Z': [['.....',
           '.....',
           '.ZZ..',
           '..ZZ.',
           '.....'],
          ['.....',
           '..Z..',
           '.ZZ..',
           '.Z...',
           '.....']]
}

# Initialize pygame
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Tetris')
clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont('Arial', 25, bold=True)
title_font = pygame.font.SysFont('Arial', 40, bold=True)
popup_font = pygame.font.SysFont('Arial', 32, bold=True)
result_font = pygame.font.SysFont('Arial', 50, bold=True)
chat_font = pygame.font.SysFont('Arial', 20)

# Sound effects
try:
    move_sound = pygame.mixer.Sound('sounds/move.wav')
    rotate_sound = pygame.mixer.Sound('sounds/rotate.wav')
    drop_sound = pygame.mixer.Sound('sounds/drop.wav')
    clear_sound = pygame.mixer.Sound('sounds/clear.wav')
    game_over_sound = pygame.mixer.Sound('sounds/gameover.wav')
    level_up_sound = pygame.mixer.Sound('sounds/levelup.wav')
    victory_sound = pygame.mixer.Sound('sounds/victory.wav')
    defeat_sound = pygame.mixer.Sound('sounds/defeat.wav')
    countdown_sound = pygame.mixer.Sound('sounds/countdown.wav')
except:
    print("Warning: Sound files not found. Game will run without audio.")
    class DummySound:
        def play(self): pass
    move_sound = rotate_sound = drop_sound = clear_sound = game_over_sound = level_up_sound = victory_sound = defeat_sound = DummySound()

class ScorePopup:
    def __init__(self, x: int, y: int, value: int, color: Tuple[int, int, int] = WHITE):
        self.x = x
        self.y = y
        self.value = value
        self.color = color
        self.alpha = 255
        self.life = 1.0
        self.speed = 2
        
        if value >= 800:
            self.color = (255, 215, 0)  # Gold for Tetris
        elif value >= 500:
            self.color = (255, 140, 0)  # Orange for Triple
        elif value >= 300:
            self.color = (0, 255, 255)  # Cyan for Double
        
    def update(self, dt: float) -> bool:
        self.y -= self.speed
        self.life -= dt
        self.alpha = int(255 * (self.life / 1.0))
        return self.life > 0
    
    def draw(self, surface: pygame.Surface) -> None:
        text = f"+{self.value}"
        text_surface = popup_font.render(text, True, self.color)
        text_surface.set_alpha(self.alpha)
        surface.blit(text_surface, (self.x, self.y))

class Piece:
    def __init__(self, x: int, y: int, shape_name: str):
        self.x = x
        self.y = y
        self.shape_name = shape_name
        self.color = SHAPE_COLORS[shape_name]
        self.rotation = 0
        self.shape = SHAPES[shape_name]
    
    def get_shape_layout(self) -> List[str]:
        return self.shape[self.rotation % len(self.shape)]
    
    def get_blocks(self) -> List[Tuple[int, int]]:
        blocks = []
        shape_layout = self.get_shape_layout()
        for i, row in enumerate(shape_layout):
            for j, cell in enumerate(row):
                if cell != '.':
                    blocks.append((self.x + j, self.y + i))
        return blocks
    
    def create_copy(self) -> 'Piece':
        copy = Piece(self.x, self.y, self.shape_name)
        copy.rotation = self.rotation
        return copy

class ChatBox:
    def __init__(self, x: int, y: int, width: int, height: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.messages = []
        self.input_text = ""
        self.active = False
        self.scroll_offset = 0
        self.max_messages = 100
        
    def add_message(self, sender: str, message: str):
        self.messages.append((sender, message))
        self.scroll_offset = 0
        if len(self.messages) > self.max_messages:
            self.messages.pop(0)
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    if self.input_text.strip():
                        return self.input_text
                    self.input_text = ""
                elif event.key == pygame.K_BACKSPACE:
                    self.input_text = self.input_text[:-1]
                else:
                    self.input_text += event.unicode
            elif event.key == pygame.K_t:
                self.active = True
                self.input_text = ""
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            input_rect = pygame.Rect(self.x, self.y + self.height, self.width, CHAT_INPUT_HEIGHT)
            if input_rect.collidepoint(mouse_x, mouse_y):
                self.active = True
            else:
                self.active = False
                
        return None
        
    def draw(self, surface):
        # Draw chat background
        pygame.draw.rect(surface, CHAT_BG_COLOR, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, GRAY, (self.x, self.y, self.width, self.height), 4)
        
        # Draw messages
        visible_lines = self.height // 25
        start_idx = max(0, len(self.messages) - visible_lines + self.scroll_offset)
        
        for i, (sender, message) in enumerate(self.messages[start_idx:start_idx + visible_lines]):
            text = f"{sender}: {message}"
            if len(text) > 40:  # Limit line length
                text = text[:37] + "..."
            text_surface = chat_font.render(text, True, CHAT_TEXT_COLOR)
            surface.blit(text_surface, (self.x + 5, self.y + 5 + i * 25))
        
        # Draw input box
        input_rect = pygame.Rect(self.x, self.y + self.height, self.width, CHAT_INPUT_HEIGHT)
        pygame.draw.rect(surface, CHAT_INPUT_COLOR if self.active else CHAT_BG_COLOR, input_rect)
        pygame.draw.rect(surface, GRAY, input_rect, 4)
        
        # Draw input text
        text_surface = chat_font.render(self.input_text + ("|" if self.active and time.time() % 1 > 0.5 else ""), 
                                      True, WHITE)
        surface.blit(text_surface, (self.x + 5, self.y + self.height + 10))

class MultiplayerTetris:
    def __init__(self, screen, username, on_exit_callback):
        self.screen = screen
        self.username = username
        self.on_exit_callback = on_exit_callback  # Callback to return to menu
        self.running = True
        
        # Initialize pygame display if needed
        if not pygame.display.get_init():
            pygame.display.init()

        # Game state
        self.state = GameState.LOBBY
        self.players = []  
        self.ready = False
        self.game_result = None
        self.countdown = 3
        
        # Networking setup
        self.client_socket = None
        self.server_address = (HOST, PORT) 
        self.connected = False
        self.network_thread = None

        self.clock = pygame.time.Clock()

        # Add to MultiplayerTetris class initialization:
        self.player_game_over = False
        self.opponent_game_over = False
        self.opponent_score_on_game_over = 0
        self.last_received_opponent_score = 0  # Track the most recent score


        # Initialize game components
        self.reset_game()
        self.connect_to_server()

        
        # Tetris game variables
        self.piece_bag = []
        self.board = [[0]*GRID_WIDTH for _ in range(GRID_HEIGHT)]
        self.current_piece = None
        self.score = 0
        self.opponent_score = 0
        self.opponent_board = [[0]*GRID_WIDTH for _ in range(GRID_HEIGHT)]
        self.held_piece = None
        self.can_hold = True
        self.next_piece = None
        self.ghost_piece = None
        self.level = 1
        self.lines_cleared = 0
        self.fall_speed = 0.5
        self.fall_time = 0
        self.score_popups = []
        self.line_clear_rows = []
        self.line_clear_animation_active = False
        self.line_clear_animation_time = 0
        self.clear_animation_duration = 0.05
        self.need_new_piece = False
        
        # High score
        self.high_score = 0
        try:
            with open('high_score.txt', 'r') as f:
                self.high_score = int(f.read())
        except:
            pass
        
        # Chat system
        self.chat = ChatBox(SCREEN_WIDTH - CHAT_WIDTH - 150, SCREEN_HEIGHT - CHAT_HEIGHT - CHAT_INPUT_HEIGHT - 115, 
                           CHAT_WIDTH, CHAT_HEIGHT)

        # Input handling
        self.input_buffer = []
        self.last_input_time = 0
        self.input_delay = 0.2  # Buffer inputs for 200ms
        
        # Initialize pygame
        pygame.key.set_repeat(200, 50)  # Enable key repeat for smoother controls
        self.reset_game()

    def connect_to_server(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect(self.server_address)
            # Send username first
            self.client_socket.send(self.username.encode())
            self.connected = True
            
            # Start thread to receive server messages
            self.network_thread = threading.Thread(target=self.receive_data)
            self.network_thread.daemon = True
            self.network_thread.start()
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            return False

    def receive_data(self):
        buffer = ""
        while self.connected:
            try:
                data = self.client_socket.recv(2048)
                if not data:
                    break
                buffer += data.decode()
                while '\\n' in buffer:
                    line, buffer = buffer.split('\\n', 1)
                    if not line.strip():
                        continue
                    try:
                        msg = json.loads(line)
                        self.handle_network_message(msg)
                    except json.JSONDecodeError:
                        print("Received invalid JSON data")
            except ConnectionResetError:
                print("Connection reset by peer")
                self.connected = False
                break
            except Exception as e:
                print(f"Receive error: {e}")
                self.connected = False
                break
    
    def handle_network_message(self, msg):
        if msg['type'] == 'lobby':
            self.players = msg['players']
            self.state = GameState.LOBBY
            
        elif msg['type'] == 'chat':
            sender = msg.get('from', 'Unknown')
            message = msg.get('message', '')
            self.chat.add_message(sender, message)


        elif msg['type'] == 'paired':
            print(f"DEBUG: Received paired message with countdown: {msg['countdown']}")  # Debug line
            self.reset_multiplayer_states()  # Ensure clean state before new game
            self.opponent_name = msg['opponent']
            self.countdown = msg['countdown']
            self.state = GameState.COUNTDOWN
            self.countdown_start_time = time.time()  # Initialize countdown timer
            # Play the countdown SFX only when countdown starts (when value is 3)
            if self.countdown == 3:
                countdown_sound.play()
            self.draw()
        
        elif msg['type'] == 'start':
            self.state = GameState.PLAYING
            if self.connected:
                self.client_socket.send((json.dumps({'type': 'start'}) + '\\n').encode())
            self.reset_game()
                
        elif msg['type'] == 'score':
            self.opponent_score = msg['value']
            self.last_received_opponent_score = msg['value']  # Store the last valid score
            
        elif msg['type'] == 'board':
            self.opponent_board = [[OPPONENT_COLOR if cell else 0 for cell in row] for row in msg['board']]

        # New handler for opponent's current piece
        elif msg['type'] == 'current_piece':
            # Store opponent's current piece data
            self.opponent_current_piece_data = msg['piece']
            # Initialize opponent piece object for smooth movement if not exists
            if not hasattr(self, 'opponent_piece'):
                piece_data = msg['piece']
                self.opponent_piece = Piece(piece_data['x'], piece_data['y'], piece_data['shape_name'])
                self.opponent_piece.rotation = piece_data['rotation']
            else:
                # Update opponent piece position and rotation
                piece_data = msg['piece']
                self.opponent_piece.x = piece_data['x']
                self.opponent_piece.y = piece_data['y']
                self.opponent_piece.rotation = piece_data['rotation']
            
        elif msg['type'] == 'game_over':
            self.state = GameState.GAME_OVER
            if self.connected:
                # Reset state to lobby when game ends
                self.client_socket.send((json.dumps({'type': 'game_over', 'state': 'lobby'}) + '\\n').encode())

        # Modify the handle_network_message method:
        elif msg['type'] == 'opponent_game_over':
            self.opponent_game_over = True
            self.opponent_score_on_game_over = msg['score']
            self.opponent_board = [[0]*GRID_WIDTH for _ in range(GRID_HEIGHT)]

        elif msg['type'] == 'opponent_disconnected':
            self.opponent_game_over = True
            self.chat.add_message("System", "Your opponent has disconnected")
            # Use the last received score instead of dummy value
            self.opponent_score_on_game_over = self.last_received_opponent_score

    def send_ready_status(self):
        if self.connected:
            try:
                msg = {'type': 'ready', 'ready': self.ready}
                self.client_socket.send((json.dumps(msg) + '\\n').encode())
            except Exception as e:
                print(f"Error sending ready status: {e}")
                self.connected = False
                self.client_socket.close()


    def send_score_update(self):
        if self.connected:
            try:
                msg = {'type': 'score', 'value': self.score}  # Send actual score
                self.client_socket.send((json.dumps(msg) + '\\n').encode())
            except Exception as e:
                print(f"Error sending ready status: {e}")
                self.connected = False
                self.client_socket.close()

    def send_board_update(self):
        if self.connected:
            # Convert board to serializable format
            try:
                board_data = []
                for row in self.board:
                    board_data.append([1 if cell else 0 for cell in row])  
                msg = {'type': 'board', 'board': board_data}
                self.client_socket.send((json.dumps(msg) + '\\n').encode())
            except Exception as e:
                print(f"Error sending board update: {e}")
                self.connected = False
                self.client_socket.close()

    # New method to send current piece data
    def send_current_piece_update(self):
        # Throttle sending current piece updates to every 100ms
        current_time = time.time()
        if not hasattr(self, '_last_piece_update_time'):
            self._last_piece_update_time = 0
        if self.connected and self.current_piece and (current_time - self._last_piece_update_time) > 0.1:
            try:
                piece_data = {
                    'shape_name': self.current_piece.shape_name,
                    'x': self.current_piece.x,
                    'y': self.current_piece.y,
                    'rotation': self.current_piece.rotation
                }
                msg = {'type': 'current_piece', 'piece': piece_data}
                self.client_socket.send((json.dumps(msg) + '\\n').encode())
                self._last_piece_update_time = current_time
            except Exception as e:
                print(f"Error sending current piece update: {e}")
                self.connected = False
                self.client_socket.close()

    def send_chat_message(self, message):
        if self.connected:
            try:
                msg = {'type': 'chat', 'message': message}
                self.client_socket.send((json.dumps(msg) + '\\n').encode())
            except Exception as e:
                print(f"Error sending chat message: {e}")
                self.connected = False
                self.client_socket.close()

    def disconnect(self):
        if self.connected:
            self.connected = False
            self.client_socket.close()
            if self.network_thread:
                self.network_thread.join()

    def reset_game(self) -> None:
        """Reset all game variables for a new game"""
        self.board = [[0]*GRID_WIDTH for _ in range(GRID_HEIGHT)]
        self.opponent_board = [[0]*GRID_WIDTH for _ in range(GRID_HEIGHT)]
        self.piece_bag = []
        self.current_piece, self.piece_bag = self.new_piece()
        self.next_piece, self.piece_bag = self.new_piece()
        self.held_piece = None
        self.can_hold = True
        self.score = 0
        self.opponent_score = 0
        self.level = 1
        self.lines_cleared = 0
        self.fall_speed = 0.5
        self.fall_time = 0
        self.score_popups = []
        self.ghost_piece = None
        self.need_new_piece = False
        self.line_clear_rows = []
        self.line_clear_animation_active = False
        self.game_result = None
        self.input_buffer = []
        self.last_input_time = 0

    def reset_multiplayer_states(self):
        """Reset all multiplayer-specific states"""
        self.opponent_name = None
        self.opponent_score = 0
        self.opponent_board = [[0]*GRID_WIDTH for _ in range(GRID_HEIGHT)]
        self.player_game_over = False
        self.opponent_game_over = False
        self.opponent_score_on_game_over = 0
        self.last_received_opponent_score = 0
        self.game_result = None
        self.countdown = 3
        if hasattr(self, 'opponent_piece'):
            del self.opponent_piece
        if hasattr(self, 'opponent_current_piece_data'):
            del self.opponent_current_piece_data

        # Reset countdown timer
        if hasattr(self, 'countdown_start_time'):
            del self.countdown_start_time

    def new_piece(self) -> Tuple[Piece, List[str]]:
        if len(self.piece_bag) == 0:
            self.piece_bag = list(SHAPES.keys())
            random.shuffle(self.piece_bag)
        
        shape_name = self.piece_bag.pop()
        return Piece(GRID_WIDTH // 2 - 2, 0, shape_name), self.piece_bag

    def valid_position(self, piece: Piece, grid: List[List[int]]) -> bool:
        for (x, y) in piece.get_blocks():
            if x < 0 or x >= GRID_WIDTH or y >= GRID_HEIGHT or (y >= 0 and grid[y][x] != 0):
                return False
        return True

    def check_for_completed_rows(self) -> List[int]:
        completed_rows = []
        for i in range(GRID_HEIGHT):
            if all(cell != 0 for cell in self.board[i]):
                completed_rows.append(i)
        return completed_rows

    def start_line_clear_animation(self, rows: List[int]) -> None:
        if rows:
            self.line_clear_rows = rows
            self.line_clear_animation_active = True
            self.line_clear_animation_time = 0
            clear_sound.play()

    def update_line_clear_animation(self, dt: float) -> None:
        if self.line_clear_animation_active:
            self.line_clear_animation_time += dt
            
            if self.line_clear_animation_time >= self.clear_animation_duration:
                self.finalize_row_clearing()
                self.line_clear_animation_active = False

    def finalize_row_clearing(self) -> None:
        rows_cleared = len(self.line_clear_rows)
        
        if rows_cleared > 0:
            # Remove completed rows
            new_board = [row for i, row in enumerate(self.board) if i not in self.line_clear_rows]
            
            # Add new empty rows at the top
            for _ in range(rows_cleared):
                new_board.insert(0, [0]*GRID_WIDTH)
            
            self.board = new_board
            
            # Calculate score
            if rows_cleared == 1:
                points = 100 * self.level
            elif rows_cleared == 2:
                points = 300 * self.level
            elif rows_cleared == 3:
                points = 500 * self.level
            else:  # Tetris
                points = 800 * self.level
            
            self.score += points
            
            # Add score popup
            avg_row = sum(self.line_clear_rows) / len(self.line_clear_rows)
            popup_x = GRID_OFFSET_X + (GRID_WIDTH * BLOCK_SIZE) // 2 - 30
            popup_y = GRID_OFFSET_Y + int(avg_row * BLOCK_SIZE)
            self.score_popups.append(ScorePopup(popup_x, popup_y, points))
            
            # Update lines and level
            old_level = self.level
            self.lines_cleared += rows_cleared
            self.level = self.lines_cleared // 10 + 1
            
            if self.level > old_level:
                level_up_sound.play()
        
        self.line_clear_rows = []
        self.need_new_piece = True

    def create_ghost_piece(self) -> Piece:
        ghost = self.current_piece.create_copy()
        while self.valid_position(ghost, self.board):
            ghost.y += 1
        ghost.y -= 1
        return ghost

    def hard_drop(self) -> None:
        while self.valid_position(self.current_piece, self.board):
            self.current_piece.y += 1
        self.current_piece.y -= 1
        self.freeze()
        drop_sound.play()

    def freeze(self) -> None:
        for (x, y) in self.current_piece.get_blocks():
            if 0 <= y < GRID_HEIGHT:
                self.board[y][x] = self.current_piece.color
        
        # Check for completed rows
        completed_rows = self.check_for_completed_rows()
        if completed_rows:
            self.start_line_clear_animation(completed_rows)
        else:
            self.need_new_piece = True
            # Check for game over after freezing
            if any(cell != 0 for cell in self.board[0]):
                self.player_game_over = True
                self.state = GameState.GAME_OVER
                if self.connected:
                    self.client_socket.send(json.dumps({
                        'type': 'game_over', 
                        'score': self.score
                    }).encode())
                add_score(self.username, self.score, mode='multiplayer')


    def hold_piece(self) -> None:
        if not self.can_hold:
            return
        
        if self.held_piece is None:
            self.held_piece = Piece(0, 0, self.current_piece.shape_name)
            self.current_piece = self.next_piece
            self.next_piece, self.piece_bag = self.new_piece()
        else:
            # Swap current and held pieces
            temp_shape = self.current_piece.shape_name
            self.current_piece = Piece(GRID_WIDTH // 2 - 2, 0, self.held_piece.shape_name)
            self.held_piece = Piece(0, 0, temp_shape)
        
        self.can_hold = False
        rotate_sound.play()

    def rotate(self) -> None:
        self.current_piece.rotation += 1
        if not self.valid_position(self.current_piece, self.board):
            # Try wall kicks
            self.current_piece.x += 1
            if not self.valid_position(self.current_piece, self.board):
                self.current_piece.x -= 2
                if not self.valid_position(self.current_piece, self.board):
                    self.current_piece.x += 1
                    self.current_piece.rotation -= 1
                else:
                    rotate_sound.play()
            else:
                rotate_sound.play()
        else:
            rotate_sound.play()

    def move(self, dx: int, dy: int) -> bool:
        self.current_piece.x += dx
        self.current_piece.y += dy
        if not self.valid_position(self.current_piece, self.board):
            self.current_piece.x -= dx
            self.current_piece.y -= dy
            return False
        move_sound.play()
        return True

    def toggle_pause(self) -> None:
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            self.state = GameState.PLAYING

    def toggle_ready(self) -> None:
        self.ready = not self.ready

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return False
            
            # Handle chat input
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN and self.chat.active:
                message = self.chat.input_text.strip()
                if message:
                    self.chat.add_message(self.username, message)
                    self.send_chat_message(message)  # Send message to server
                    self.chat.input_text = ""        # Clear input after sending
                continue

            # back button
            if self.state == GameState.LOBBY:
                if event.type == pygame.MOUSEBUTTONDOWN and self.lobby_back_rect.collidepoint(event.pos):
                    self.running = False  # Or call your exit callback
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False  # Or call your exit callback

            # First let the chat handle its events
            chat_result = self.chat.handle_event(event)
            if chat_result:  # If chat handled the event (like sending a message)
                self.send_chat_message(chat_result)
                continue

            # Game over
            if self.player_game_over and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.reset_game()
                    self.reset_multiplayer_states()
                    self.state = GameState.LOBBY
                    self.ready = False
                    self.player_game_over = False
                    self.opponent_game_over = False
                    if self.connected:
                        self.client_socket.send((json.dumps({'type': 'return_to_lobby', 'reset': True}) + '\\n').encode())
            
            
            if event.type == pygame.KEYDOWN:
                # Add this block for ready status toggle
                if self.state == GameState.LOBBY and event.key == pygame.K_r and not self.chat.active:
                    self.toggle_ready()
                    self.send_ready_status()  # This sends the status to serve

                elif self.state == GameState.LOGIN:
                    if event.key == pygame.K_RETURN and self.username.strip():
                        self.state = GameState.LOBBY
                    elif event.key == pygame.K_BACKSPACE:
                        self.username = self.username[:-1]
                    elif len(self.username) < 20:
                        self.username += event.unicode
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_LEFT:
                        self.input_buffer.append((self.move, (-1, 0)))
                        self.last_input_time = time.time()
                    elif event.key == pygame.K_RIGHT:
                        self.input_buffer.append((self.move, (1, 0)))
                        self.last_input_time = time.time()
                    elif event.key == pygame.K_DOWN:
                        self.input_buffer.append((self.move, (0, 1)))
                        self.last_input_time = time.time()
                    elif event.key == pygame.K_UP:
                        self.input_buffer.append((self.rotate, ()))
                        self.last_input_time = time.time()
                    elif event.key == pygame.K_SPACE:
                        self.hard_drop()
                    elif event.key == pygame.K_c:
                        self.hold_piece()
                    elif event.key == pygame.K_p:
                        self.toggle_pause()
        
        return True

    def process_input_buffer(self):
        current_time = time.time()
        if current_time - self.last_input_time < self.input_delay and self.input_buffer:
            func, args = self.input_buffer[-1]  # Get the most recent input
            if args:
                func(*args)
            else:
                func()
            self.input_buffer = []  # Clear buffer after processing

    def update(self, dt):
        # New logic to handle transition to RESULT state when both players are game over
        if self.player_game_over and self.opponent_game_over and self.state != GameState.RESULT:
            # Determine winner
            if self.score > self.opponent_score_on_game_over:
                self.game_result = "win"
            else:
                self.game_result = "lose"
            self.state = GameState.RESULT

        if self.state == GameState.GAME_OVER:
            return  # Stop all game updates

        if self.state == GameState.COUNTDOWN:
            # Do nothing here! The server controls the countdown and sends the value.
            # The client only transitions to PLAYING when it receives the 'start' message from the server.
            pass
        
        elif self.state == GameState.PLAYING:
            # Only process game logic if not game over
            if not self.player_game_over:
                self.process_input_buffer()
                self.fall_time += dt
            
            # Send current piece update to server
            self.send_current_piece_update()
            
            if self.fall_time >= self.fall_speed:
                self.fall_time = 0
                if not self.move(0, 1):
                    self.freeze()
            
            # Update ghost piece
            if self.current_piece:
                self.ghost_piece = self.create_ghost_piece()
            
            # Update line clear animation if active
            if self.line_clear_animation_active:
                self.update_line_clear_animation(dt)
            
            # Get new piece if needed
            if self.need_new_piece and not self.line_clear_animation_active and self.current_piece:
                self.current_piece = self.next_piece
                self.next_piece, self.piece_bag = self.new_piece()
                self.can_hold = True
                self.need_new_piece = False

                # Add this game over check:
                if not self.valid_position(self.current_piece, self.board):
                    self.player_game_over = True
                    self.state = GameState.GAME_OVER 
                    if self.connected:
                        try:
                            self.client_socket.send((json.dumps({'type': 'game_over', 'score': self.score}) + '\\n').encode())
                        except Exception as e:
                            print(f"Error sending game_over message: {e}")
                            self.connected = False
                    add_score(self.username, self.score, mode='multiplayer')

            
            # Update score popups
            self.score_popups = [popup for popup in self.score_popups if popup.update(dt)]
            
            

            
            

    def draw(self):
        """Main draw method that handles all game states"""
        if self.state == GameState.LOBBY:
            self.draw_lobby(screen)
        elif self.state == GameState.COUNTDOWN:
            self.draw_countdown()
        elif self.state in [GameState.PLAYING, GameState.GAME_OVER]:
            screen.blit(background_image, (0, 0))

            big1_box_x = 160
            big1_box_y = 30

            big1_box_width = 340    
            big1_box_height = 650   

            # Fill the box with a background color (e.g., GRAY)
            pygame.draw.rect(screen, GRAY, 
                            (big1_box_x, big1_box_y, big1_box_width, big1_box_height))

            # Draw the border with a contrasting color (e.g., BLACK)
            pygame.draw.rect(screen, BLACK, 
                            (big1_box_x, big1_box_y, big1_box_width, big1_box_height), 2)  # 2 is the thickness

            # Draw player's game board
            self.draw_grid(self.screen, self.board, GRID_OFFSET_X, GRID_OFFSET_Y, self.current_piece, self.ghost_piece)

            # Draw game over overlay if client is game over
            if self.player_game_over:
                overlay = pygame.Surface((GRID_WIDTH*BLOCK_SIZE, GRID_HEIGHT*BLOCK_SIZE), pygame.SRCALPHA)
                overlay.fill((255, 0, 0, 128))  # Semi-transparent red
                self.screen.blit(overlay, (GRID_OFFSET_X, GRID_OFFSET_Y))
                # Draw game over text
                game_over_text = title_font.render("GAME OVER", True, WHITE)
                self.screen.blit(game_over_text, 
                            (GRID_OFFSET_X + (GRID_WIDTH*BLOCK_SIZE)//2 - game_over_text.get_width()//2,
                                GRID_OFFSET_Y + (GRID_HEIGHT*BLOCK_SIZE)//2 - 50))
                
                # Draw score
                score_text = font.render(f"Score: {self.score}", True, WHITE)
                self.screen.blit(score_text, 
                            (GRID_OFFSET_X + (GRID_WIDTH*BLOCK_SIZE)//2 - score_text.get_width()//2,
                                GRID_OFFSET_Y + (GRID_HEIGHT*BLOCK_SIZE)//2))
                
                # Draw instructions
                restart_text = font.render("Press ESC to return to lobby", True, WHITE)
                self.screen.blit(restart_text, 
                            (GRID_OFFSET_X + (GRID_WIDTH*BLOCK_SIZE)//2 - restart_text.get_width()//2,
                                GRID_OFFSET_Y + (GRID_HEIGHT*BLOCK_SIZE)//2 + 50))


            big2_box_x = SCREEN_WIDTH - 200 - GRID_WIDTH*BLOCK_SIZE - 20 
            big2_box_y = 30

            big2_box_width = 340    
            big2_box_height = 650   

            # Fill the box with a background color (e.g., GRAY)
            pygame.draw.rect(screen, GRAY, 
                            (big2_box_x, big2_box_y, big2_box_width, big2_box_height))

            # Draw the border with a contrasting color (e.g., BLACK)
            pygame.draw.rect(screen, BLACK, 
                            (big2_box_x, big2_box_y, big2_box_width, big2_box_height), 2)  # 2 is the thickness

            # Draw opponent's board preview
            opp_x = SCREEN_WIDTH - GRID_OFFSET_X - GRID_WIDTH*BLOCK_SIZE - 20
            self.draw_grid(self.screen, self.opponent_board, opp_x, GRID_OFFSET_Y)

            # Draw opponent's current falling piece if available
            if hasattr(self, 'opponent_piece'):
                # Draw the opponent's current piece on the opponent's board
                for (block_x, block_y) in self.opponent_piece.get_blocks():
                    draw_x = opp_x + block_x * BLOCK_SIZE
                    draw_y = GRID_OFFSET_Y + block_y * BLOCK_SIZE
                    # Draw with a distinct color or style (e.g., semi-transparent)
                    self.draw_3d_block(self.screen, draw_x, draw_y, OPPONENT_COLOR, BLOCK_SIZE, is_ghost=True)

            # Only show game over overlay if opponent has actually game over
            if self.opponent_game_over:
                overlay = pygame.Surface((GRID_WIDTH*BLOCK_SIZE, GRID_HEIGHT*BLOCK_SIZE), pygame.SRCALPHA)
                overlay.fill((255, 0, 0, 128))  # Semi-transparent red
                self.screen.blit(overlay, (opp_x, GRID_OFFSET_Y))

                # Draw game over text on opponent's board
                opp_score = self.opponent_score_on_game_over if hasattr(self, 'opponent_score_on_game_over') else self.last_received_opponent_score
                game_over_text = title_font.render("GAME OVER", True, WHITE)
                self.screen.blit(game_over_text, 
                            (opp_x + (GRID_WIDTH*BLOCK_SIZE)//2 - game_over_text.get_width()//2,
                            GRID_OFFSET_Y + (GRID_HEIGHT*BLOCK_SIZE)//2 - 30))
                
                score_text = font.render(f"Score: {opp_score}", True, WHITE)
                self.screen.blit(score_text, 
                            (opp_x + (GRID_WIDTH*BLOCK_SIZE)//2 - score_text.get_width()//2,
                            GRID_OFFSET_Y + (GRID_HEIGHT*BLOCK_SIZE)//2 + 10))

            # Draw side panels (hold, next pieces)
            self.draw_side_panels(self.screen)

            # Draw scores
            label_text = font.render("Your Score:", True, BLACK)
            score_text = font.render(str(self.score), True, BLACK)

            self.screen.blit(label_text, (535, 360))
            self.screen.blit(score_text, (570, 390))

            # Render label and score separately
            opp_label = font.render("Opponent:", True, OPPONENT_COLOR)
            opp_score = font.render(str(self.opponent_score), True, OPPONENT_COLOR)

            # Blit the label and score with vertical spacing
            self.screen.blit(opp_label, (540, 445))
            self.screen.blit(opp_score, (570, 485))  # 30px lower


            # Draw level
            level_text = font.render(f"Level: {self.level}", True, BLACK)
            self.screen.blit(level_text, (545, 300))

            # Draw score popups
            for popup in self.score_popups:
                popup.draw(self.screen)


            # Draw pause screen if paused
            if self.state == GameState.PAUSED:
                self.draw_pause_screen(self.screen)


        elif self.state == GameState.RESULT:
            self.draw_result_screen(self.screen)
            # Draw additional info for both players game over
            # Show both players' final scores and who won
        
        # Draw chat
        if self.state in [GameState.LOBBY]:
            self.chat.draw(self.screen)
        
        pygame.display.flip()


    def draw_3d_block(self, surface: pygame.Surface, x: int, y: int, color: Tuple[int, int, int], 
                     size: int = BLOCK_SIZE, is_ghost: bool = False) -> None:
        dark_color = (max(0, color[0] - 50), max(0, color[1] - 50), max(0, color[2] - 50))
        light_color = (min(255, color[0] + 50), min(255, color[1] + 50), min(255, color[2] + 50))
        
        if is_ghost:
            top = pygame.Surface((size, size), pygame.SRCALPHA)
            right = pygame.Surface((size//4, size - size//4), pygame.SRCALPHA)
            bottom = pygame.Surface((size - size//4, size//4), pygame.SRCALPHA)
            
            top.fill((*color, GHOST_ALPHA))
            right.fill((*dark_color, GHOST_ALPHA))
            bottom.fill((*light_color, GHOST_ALPHA))
            
            surface.blit(top, (x, y))
            surface.blit(right, (x + size - size//4, y + size//4))
            surface.blit(bottom, (x + size//4, y + size - size//4))
            
            pygame.draw.rect(surface, (*WHITE, GHOST_ALPHA), (x, y, size, size), 1)
        else:
            pygame.draw.rect(surface, color, (x, y, size, size))
            
            # Right side (darker)
            pygame.draw.polygon(surface, dark_color, [
                (x + size, y),
                (x + size, y + size),
                (x + size - size//4, y + size - size//4),
                (x + size - size//4, y + size//4)
            ])
            
            # Bottom side (lighter)
            pygame.draw.polygon(surface, light_color, [
                (x, y + size),
                (x + size, y + size),
                (x + size - size//4, y + size - size//4),
                (x + size//4, y + size - size//4)
            ])
            
            pygame.draw.line(surface, WHITE, (x, y), (x + size, y), 1)
            pygame.draw.line(surface, WHITE, (x, y), (x, y + size), 1)

    def draw_mini_piece(self, surface: pygame.Surface, piece: Optional[Piece], x: int, y: int, size: int = 100) -> None:
        if piece is None:
            return
            
        shape_layout = piece.shape[0]
        mini_block_size = BLOCK_SIZE - 5
        
        if piece.shape_name == 'I':
            mini_block_size = BLOCK_SIZE - 8
            if len(shape_layout[0]) > len(shape_layout):
                shape_layout = ['IIII.']
            else:
                shape_layout = ['I', 'I', 'I', 'I']
        
        piece_width = len(shape_layout[0]) * mini_block_size
        piece_height = len(shape_layout) * mini_block_size
        
        offset_x = x + (size - piece_width) // 2
        offset_y = y + (size - piece_height) // 2
        
        for i, row in enumerate(shape_layout):
            for j, cell in enumerate(row):
                if cell != '.':
                    self.draw_3d_block(surface, 
                                    offset_x + j * mini_block_size, 
                                    offset_y + i * mini_block_size, 
                                    piece.color, 
                                    mini_block_size)

    def draw_grid(self, surface: pygame.Surface, grid: List[List[int]], x: int, y: int, 
                 current_piece: Optional[Piece] = None, ghost_piece: Optional[Piece] = None,
                 is_opponent: bool = False) -> None:
        # Draw board background
        pygame.draw.rect(surface, BG_COLOR, (x, y, GRID_WIDTH*BLOCK_SIZE, GRID_HEIGHT*BLOCK_SIZE))
        
        # Draw grid lines
        for i in range(GRID_WIDTH + 1):
            pygame.draw.line(surface, GRAY, 
                           (x + i*BLOCK_SIZE, y), 
                           (x + i*BLOCK_SIZE, y + GRID_HEIGHT*BLOCK_SIZE))
        for i in range(GRID_HEIGHT + 1):
            pygame.draw.line(surface, GRAY, 
                           (x, y + i*BLOCK_SIZE), 
                           (x + GRID_WIDTH*BLOCK_SIZE, y + i*BLOCK_SIZE))
        
        # Draw placed pieces
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                if grid[row][col] != 0:
                    # For both, draw full 3D block
                    self.draw_3d_block(surface, x + col*BLOCK_SIZE, y + row*BLOCK_SIZE, grid[row][col])
        
        # Draw ghost piece
        if ghost_piece:
            for (x_pos, y_pos) in ghost_piece.get_blocks():
                self.draw_3d_block(surface, 
                                x + x_pos*BLOCK_SIZE, 
                                y + y_pos*BLOCK_SIZE, 
                                ghost_piece.color, 
                                BLOCK_SIZE, 
                                True)
        
        # Draw current piece
        if current_piece:
            for (x_pos, y_pos) in current_piece.get_blocks():
                self.draw_3d_block(surface, 
                                x + x_pos*BLOCK_SIZE, 
                                y + y_pos*BLOCK_SIZE, 
                                current_piece.color)
        
        # Draw border
        pygame.draw.rect(surface, BLACK2, (x, y, GRID_WIDTH*BLOCK_SIZE, GRID_HEIGHT*BLOCK_SIZE), 2)

    def draw_side_panels(self, surface: pygame.Surface) -> None:
        # Draw held piece

        big3_box_x = 25
        big3_box_y = 120
    
        big3_box_width = 130   
        big3_box_height = 155  
    
        # Fill the box with a background color (e.g., GRAY)
        pygame.draw.rect(surface, GRAY, 
                        (big3_box_x, big3_box_y, big3_box_width, big3_box_height))

        # Draw the border with a contrasting color (e.g., BLACK)
        pygame.draw.rect(surface, BLACK, 
                        (big3_box_x, big3_box_y, big3_box_width, big3_box_height), 2)  # 2 is the thickness
    

        hold_x = 30
        hold_y = 150
        hold_size = 120
            
        pygame.draw.rect(surface, BG_COLOR, (hold_x, hold_y, hold_size, hold_size))
        pygame.draw.rect(surface, BLACK2, (hold_x, hold_y, hold_size, hold_size), 2)
            
        hold_text = font.render("HOLD", True, WHITE)
        surface.blit(hold_text, (hold_x + (hold_size - hold_text.get_width()) // 2, hold_y - 30))
        if self.held_piece:
            self.draw_mini_piece(surface, self.held_piece, hold_x, hold_y, hold_size)

        big3_box_x = (SCREEN_WIDTH // 2) - 80
        big3_box_y = 120
    
        big3_box_width = 130   
        big3_box_height = 155  
    
        # Fill the box with a background color (e.g., GRAY)
        pygame.draw.rect(surface, GRAY, 
                        (big3_box_x, big3_box_y, big3_box_width, big3_box_height))

        # Draw the border with a contrasting color (e.g., BLACK)
        pygame.draw.rect(surface, BLACK, 
                        (big3_box_x, big3_box_y, big3_box_width, big3_box_height), 2)  # 2 is the thickness
        
        # Draw next piece
        next_x = (SCREEN_WIDTH // 2) - 75
        next_y = 150
        next_size = 120
        
        pygame.draw.rect(surface, BG_COLOR, (next_x, next_y, next_size, next_size))
        pygame.draw.rect(surface, BLACK2, (next_x, next_y, next_size, next_size), 2)
        
        next_text = font.render("NEXT", True, WHITE)
        surface.blit(next_text, (next_x + (next_size - next_text.get_width()) // 2, next_y - 30))
        
        self.draw_mini_piece(surface, self.next_piece, next_x, next_y, next_size)

    def draw_pause_screen(self, surface: pygame.Surface) -> None:
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180))
        surface.blit(s, (0, 0))
        
        pause_text = title_font.render("PAUSED", True, WHITE)
        surface.blit(pause_text, (SCREEN_WIDTH//2 - pause_text.get_width()//2, 
                                SCREEN_HEIGHT//2 - 25))
        
        continue_text = font.render("Press 'P' to continue", True, WHITE)
        surface.blit(continue_text, (SCREEN_WIDTH//2 - continue_text.get_width()//2, 
                                  SCREEN_HEIGHT//2 + 25))

    def draw_lobby(self, surface: pygame.Surface) -> None:

        # Draw lobby background
        screen.blit(lobby_image, (0, 0))
        
        big1_box_x = 200
        big1_box_y = 335
    
        big1_box_width = 440   
        big1_box_height = 260   
    
        # Fill the box with a background color (e.g., GRAY)
        pygame.draw.rect(surface, GRAY, 
                        (big1_box_x, big1_box_y, big1_box_width, big1_box_height))

        # Draw the border with a contrasting color (e.g., BLACK)
        pygame.draw.rect(surface, BLACK, 
                        (big1_box_x, big1_box_y, big1_box_width, big1_box_height), 2)  # 2 is the thickness
        
        player_box_x = 150 + GRID_WIDTH * BLOCK_SIZE - 230
        player_box_y = 355
        
        player_box_width = 400   
        player_box_height = 200

        pygame.draw.rect(surface, BLACK, 
                        (player_box_x, player_box_y, player_box_width, player_box_height))
        pygame.draw.rect(surface, BLACK, 
                        (player_box_x, player_box_y, player_box_width, player_box_height), 2)
        # Draw players list
        y_pos = 385
        for i, player in enumerate(self.players):
            status = "Ready" if player['ready'] else "Waiting"  # Fixed this line
            player_text = font.render(f"{player['name']} - {status}", True, WHITE)
            self.screen.blit(player_text, (SCREEN_WIDTH//2 - 180 - player_text.get_width()//2, y_pos + i*40))
        
        # Draw ready button
        ready_color = GREEN if self.ready else RED
        pygame.draw.rect(self.screen, ready_color, (SCREEN_WIDTH//2 - 255, SCREEN_HEIGHT - 205 , 150, 40))
        ready_text = font.render("READY" if self.ready else "NOT READY", True, WHITE)
        self.screen.blit(ready_text, (SCREEN_WIDTH//2 - ready_text.get_width()//2 - 180, SCREEN_HEIGHT - 200))
        
        # Draw instructions
        instr = font.render("Press R to toggle ready status", True, WHITE)
        self.screen.blit(instr, (SCREEN_WIDTH//2 - instr.get_width()//2 - 180, SCREEN_HEIGHT - 140))

        # draw back button
        back_rect = draw_back_button(self.screen)
        self.lobby_back_rect = back_rect  # Store for event handling

    def draw_countdown(self):
        """Draw the countdown screen before game starts"""
        screen.blit(lobby_image, (0, 0))
        
        # Draw "Get Ready!" message
        ready_text = title_font.render("GET READY!", True, BLACK)
        self.screen.blit(ready_text, (SCREEN_WIDTH//2 - ready_text.get_width()//2, SCREEN_HEIGHT//2 + 30))

        # Draw the countdown number (big and centered)
        countdown_text = result_font.render(str(self.countdown), True, BLACK)
        self.screen.blit(countdown_text, (SCREEN_WIDTH//2 - countdown_text.get_width()//2, SCREEN_HEIGHT//2 - countdown_text.get_height()//2))
        
        # Draw opponent info
        if hasattr(self, 'opponent_name'):
            opponent_text = font.render(f"Playing against: {self.opponent_name}", True, BLACK)
            self.screen.blit(opponent_text, (SCREEN_WIDTH//2 - opponent_text.get_width()//2, SCREEN_HEIGHT//2 + 100))

    def send_countdown_and_start(player1, player2):
        try:
            for i in range(3, 0, -1):
                # Get precise timestamp
                start_time = time.time()
                
                message1 = (json.dumps({
                    'type': 'paired', 
                    'opponent': player2['username'],
                    'countdown': i
                }) + '\\n').encode()
                message2 = (json.dumps({
                    'type': 'paired', 
                    'opponent': player1['username'],
                    'countdown': i
                }) + '\\n').encode()
                
                player1['conn'].send(message1)
                player2['conn'].send(message2)
                
                # Calculate remaining time to sleep
                elapsed = time.time() - start_time
                remaining = max(0, 1.0 - elapsed)  # Ensure full 1 second between counts
                time.sleep(remaining)
            
            # Final start message
            start_msg = (json.dumps({'type': 'start'}) + '\\n').encode()
            player1['conn'].send(start_msg)
            player2['conn'].send(start_msg)
        except Exception as e:
            print(f"Error during countdown/start: {e}")
            # Handle error...

    def draw_game_over(self, surface: pygame.Surface) -> None:
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180))
        surface.blit(s, (0, 0))
        
        game_over = title_font.render("GAME OVER", True, RED)
        surface.blit(game_over, (SCREEN_WIDTH//2 - game_over.get_width()//2, 100))
        
        score_text = font.render(f"Final Score: {self.score}", True, WHITE)
        surface.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, 200))
        
        restart_text = font.render("Press 'ESC' to return to lobby", True, WHITE)
        surface.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 300))


    def draw_result_screen(self, surface: pygame.Surface) -> None:
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180))
        surface.blit(s, (0, 0))

        screen.blit(result_image, (0, 0))

        big4_box_x = 360
        big4_box_y = 270
    
        big4_box_width = 480   
        big4_box_height = 260   
    
        # Fill the box with a background color (e.g., GRAY)
        pygame.draw.rect(surface, GRAY, 
                        (big4_box_x, big4_box_y, big4_box_width, big4_box_height))

        # Draw the border with a contrasting color (e.g., BLACK)
        pygame.draw.rect(surface, BLACK, 
                        (big4_box_x, big4_box_y, big4_box_width, big4_box_height), 2)  # 2 is the thickness
        
        big5_box_x = 370
        big5_box_y = 280
    
        big5_box_width = 460   
        big5_box_height = 240   
    
        # Fill the box with a background color (e.g., GRAY)
        pygame.draw.rect(surface, BLACK, 
                        (big5_box_x, big5_box_y, big5_box_width, big5_box_height))

        # Draw the border with a contrasting color (e.g., BLACK)
        pygame.draw.rect(surface, BLACK, 
                        (big5_box_x, big5_box_y, big5_box_width, big5_box_height), 2)  # 2 is the thickness

        if self.game_result == "win":
            result_text = result_font.render("VICTORY!", True, (255, 215, 0))  # Gold
        else:
            result_text = result_font.render("DEFEAT", True, RED)
        
        surface.blit(result_text, (SCREEN_WIDTH//2 - result_text.get_width()//2, 300))
        
        score_text = font.render(f"Your Score: {self.score}", True, WHITE)
        surface.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, 380))
        
        opponent_score_text = font.render(f"Opponent Score: {self.opponent_score}", True, WHITE)
        surface.blit(opponent_score_text, (SCREEN_WIDTH//2 - opponent_score_text.get_width()//2, 
                                        410))
        
        restart_text = font.render("Press 'ESC' to return to lobby", True, WHITE)
        surface.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 460))
        

    def run(self):
        while self.running:
            if not self.handle_events():
                break
                
            dt = self.clock.tick(60) / 1000  # Calculate delta time in seconds
            self.update(dt)

            # Send periodic updates to server
            if self.state == GameState.PLAYING and pygame.time.get_ticks() % 30 == 0:
                self.send_score_update()
                self.send_board_update()

            self.draw()
            pygame.display.flip()

        
        # Clean up and return to menu
        self.disconnect()
        self.on_exit_callback()