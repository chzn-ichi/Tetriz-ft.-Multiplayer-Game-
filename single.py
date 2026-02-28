import pygame
import random
import sys
from pygame import Rect
from typing import Dict, List, Tuple, Optional, Any  # Add type hints for clarity
from leaderboard import draw_back_button
from leaderboard import add_score

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
GRID_WIDTH = 10
GRID_HEIGHT = 20
BLOCK_SIZE = 30
GRID_OFFSET_X = (SCREEN_WIDTH - GRID_WIDTH * BLOCK_SIZE) // 2
GRID_OFFSET_Y = 50

background_image = pygame.image.load("tetris4.png").convert()
background_image = pygame.transform.scale(background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

# Colors
BLACK = (30, 30, 30)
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
GHOST_ALPHA = 128  # Alpha value for ghost piece

# Shape colors
SHAPE_COLORS = {
    'I': CYAN,
    'O': YELLOW,
    'T': MAGENTA,
    'L': ORANGE,
    'J': DARK_BLUE,
    'S': GREEN,
    'Z': RED
}

# Tetromino shapes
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

# Sound effects
pygame.mixer.init()
try:
    # Load sounds
    move_sound = pygame.mixer.Sound('sounds/move.wav')
    rotate_sound = pygame.mixer.Sound('sounds/rotate.wav')
    drop_sound = pygame.mixer.Sound('sounds/drop.wav')
    clear_sound = pygame.mixer.Sound('sounds/clear.wav')
    game_over_sound = pygame.mixer.Sound('sounds/gameover.wav')
    level_up_sound = pygame.mixer.Sound('sounds/levelup.wav')
except:
    # If sounds can't be loaded, create dummy functions
    print("Warning: Sound files not found. Game will run without audio.")
    class DummySound:
        def play(self): pass
    move_sound = rotate_sound = drop_sound = clear_sound = game_over_sound = level_up_sound = DummySound()

# Set up the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Tetris')
clock = pygame.time.Clock()

# Game variables
score = 0
level = 1
lines_cleared = 0
game_over = False
paused = False
next_piece = None
held_piece = None
can_hold = True
high_score = 0  # Add high score tracking
line_clear_animation_active = False  # New variable to track line clear animation
line_clear_animation_time = 0  # New variable to track animation time
clear_animation_duration = 0.05  # Animation duration in seconds
line_clear_rows = []  # Rows that need to be cleared
need_new_piece = False  # Flag to indicate when we need a new piece

# Score effects variables
score_popups = []  # List to track active score popups

# Load high score from file
try:
    with open('high_score.txt', 'r') as f:
        high_score = int(f.read())
except:
    high_score = 0

# Game states
PLAYING = 0
GAME_OVER = 1
CLEARING_LINES = 2  # New game state for line clearing animation
game_state = PLAYING  # Start directly in playing state

# Frame rate and timing
fps = 60
fall_speed = 0.2  # Pieces fall every 0.5 seconds initially
fall_time = 0
fall_speed_per_level = 0.05  # Speed increase per level

# Font for scores and game info
font = pygame.font.SysFont('Arial', 25, bold=True)
title_font = pygame.font.SysFont('Arial', 40, bold=True)
popup_font = pygame.font.SysFont('Arial', 32, bold=True)  # Font for score popups

class ScorePopup:
    def __init__(self, x: int, y: int, value: int, color: Tuple[int, int, int] = WHITE):
        self.x = x
        self.y = y
        self.value = value
        self.color = color
        self.alpha = 255  # Start fully visible
        self.life = 1.0  # Life in seconds
        self.speed = 2  # Speed of rising animation
        
        # Choose color based on score value
        if value >= 800:
            self.color = (255, 215, 0)  # Gold for Tetris
        elif value >= 500:
            self.color = (255, 140, 0)  # Orange for Triple
        elif value >= 300:
            self.color = (0, 255, 255)  # Cyan for Double
        
    def update(self, dt: float) -> bool:
        # Move up
        self.y -= self.speed
        
        # Decrease life and alpha
        self.life -= dt
        self.alpha = int(255 * (self.life / 1.0))
        
        # Return False when the popup is dead
        return self.life > 0
    
    def draw(self, surface: pygame.Surface) -> None:
        # Create a text surface with the value
        text = f"+{self.value}"
        text_surface = popup_font.render(text, True, self.color)
        
        # Set alpha
        text_surface.set_alpha(self.alpha)
        
        # Draw at position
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
        # Create a copy of the piece for the ghost piece
        copy = Piece(self.x, self.y, self.shape_name)
        copy.rotation = self.rotation
        return copy

def draw_3d_block(surface: pygame.Surface, x: int, y: int, color: Tuple[int, int, int], 
                 size: int = BLOCK_SIZE, is_ghost: bool = False) -> None:
    """Draw a single 3D block at the specified position"""
    # Calculate darker and lighter shades for 3D effect
    dark_color = (max(0, color[0] - 50), max(0, color[1] - 50), max(0, color[2] - 50))
    light_color = (min(255, color[0] + 50), min(255, color[1] + 50), min(255, color[2] + 50))
    
    if is_ghost:
        # Create surfaces for each face with alpha
        top = pygame.Surface((size, size), pygame.SRCALPHA)
        right = pygame.Surface((size//4, size - size//4), pygame.SRCALPHA)  # Adjusted size
        bottom = pygame.Surface((size - size//4, size//4), pygame.SRCALPHA)  # Adjusted size
        
        # Fill with semi-transparent colors
        top.fill((*color, GHOST_ALPHA))
        right.fill((*dark_color, GHOST_ALPHA))
        bottom.fill((*light_color, GHOST_ALPHA))
        
        # Draw the faces with proper positioning
        surface.blit(top, (x, y))
        
        # Right side (positioned correctly)
        for i in range(size//4):
            surface.blit(right, (x + size - i - 1, y + i), 
                        (0, 0, 1, size - size//4 - i))
        
        # Bottom side (positioned correctly)
        for i in range(size//4):
            surface.blit(bottom, (x + i, y + size - i - 1), 
                        (0, 0, size - size//4 - i, 1))
        
        # Draw outline
        pygame.draw.rect(surface, (*BLACK, GHOST_ALPHA), (x, y, size, size), 1)
    else:
        # Main block face (top)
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
        
        # Outline
        pygame.draw.line(surface, BLACK, (x, y), (x + size, y), 1)
        pygame.draw.line(surface, BLACK, (x, y), (x, y + size), 1)

def create_grid(locked_positions: Dict[Tuple[int, int], Tuple[int, int, int]] = {}) -> List[List[Tuple[int, int, int]]]:
    grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            if (x, y) in locked_positions:
                grid[y][x] = locked_positions[(x, y)]
    
    return grid

def draw_grid(surface: pygame.Surface, grid: List[List[Tuple[int, int, int]]]) -> None:
    # Draw box
    big_box_x = 430
    big_box_y = 25

    big_box_width = 340    # Box width
    big_box_height = 650   # Box height

    # Fill the box with a background color (e.g., GRAY)
    pygame.draw.rect(surface, GRAY, 
                    (big_box_x, big_box_y, big_box_width, big_box_height))

    # Draw the border with a contrasting color (e.g., BLACK)
    pygame.draw.rect(surface, BLACK, 
                    (big_box_x, big_box_y, big_box_width, big_box_height), 2)  # 2 is the thickness

                   
    # Draw grid background
    pygame.draw.rect(surface, BG_COLOR, 
                    (GRID_OFFSET_X, GRID_OFFSET_Y, 
                     GRID_WIDTH * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE))
    
    # Draw grid cells
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            cell_rect = Rect(
                GRID_OFFSET_X + x * BLOCK_SIZE, 
                GRID_OFFSET_Y + y * BLOCK_SIZE,
                BLOCK_SIZE, BLOCK_SIZE
            )

            # If this row is being cleared, draw a different color with animation
            if y in line_clear_rows and line_clear_animation_active:
                # Calculate the animation progress (0.0 to 1.0)
                progress = min(1.0, line_clear_animation_time / clear_animation_duration)

                if grid[y][x] != BLACK:
                    # Calculate shrinking size
                    shrink = int(BLOCK_SIZE * progress)

                    # Create a smaller rectangle in the center
                    smaller_rect = Rect(
                        GRID_OFFSET_X + x * BLOCK_SIZE + shrink // 2, 
                        GRID_OFFSET_Y + y * BLOCK_SIZE + shrink // 2,
                        BLOCK_SIZE - shrink, 
                        BLOCK_SIZE - shrink
                    )

                    if BLOCK_SIZE - shrink > 0:
                        pygame.draw.rect(surface, grid[y][x], smaller_rect)
                        pygame.draw.rect(surface, BLACK, smaller_rect, 1)
            else:
                # Normal rendering
                if grid[y][x] != BLACK:
                    draw_3d_block(surface, 
                                 GRID_OFFSET_X + x * BLOCK_SIZE, 
                                 GRID_OFFSET_Y + y * BLOCK_SIZE, 
                                 grid[y][x])
                
                # Draw grid lines
                pygame.draw.rect(surface, GRID_LINE_COLOR, cell_rect, 1)
    
    # Draw border around the grid
    border_rect = Rect(GRID_OFFSET_X, GRID_OFFSET_Y,
                      GRID_WIDTH * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE)
    pygame.draw.rect(surface, BLACK, border_rect, 2)

def draw_piece(surface: pygame.Surface, piece: Optional[Piece], ghost: bool = False) -> None:
    if piece is None:
        return
        
    shape_layout = piece.get_shape_layout()
    
    for i, row in enumerate(shape_layout):
        for j, cell in enumerate(row):
            if cell != '.':
                draw_3d_block(surface, 
                             GRID_OFFSET_X + (piece.x + j) * BLOCK_SIZE, 
                             GRID_OFFSET_Y + (piece.y + i) * BLOCK_SIZE, 
                             piece.color, 
                             BLOCK_SIZE, 
                             ghost)

def draw_mini_piece(surface: pygame.Surface, piece: Optional[Piece], x: int, y: int, size: int = 100) -> None:
    if piece is None:
        return
        
    # Draw the actual piece
    shape_layout = piece.shape[0]  # Use first rotation
    mini_block_size = BLOCK_SIZE - 5  # Slightly smaller blocks
    
    # Special handling for the "I" piece to make it fit better
    if piece.shape_name == 'I':
        # For the "I" piece, we'll use a smaller block size to make it fit
        mini_block_size = BLOCK_SIZE - 8
        # Also adjust the shape layout to be more compact
        if len(shape_layout[0]) > len(shape_layout):  # Horizontal I
            shape_layout = ['IIII.']
        else:  # Vertical I
            shape_layout = ['I', 'I', 'I', 'I']
    
    # Calculate the width and height of the piece in blocks
    piece_width = len(shape_layout[0]) * mini_block_size
    piece_height = len(shape_layout) * mini_block_size
    
    # Calculate the offset to center the piece in the box
    offset_x = x + (size - piece_width) // 2
    offset_y = y + (size - piece_height) // 2
    
    for i, row in enumerate(shape_layout):
        for j, cell in enumerate(row):
            if cell != '.':
                draw_3d_block(surface, 
                             offset_x + j * mini_block_size, 
                             offset_y + i * mini_block_size, 
                             piece.color, 
                             mini_block_size)

def draw_next_piece(surface: pygame.Surface, piece: Optional[Piece]) -> None:
    if piece is None:
        return
    
    big1_box_x = 780
    big1_box_y = 145
    
    big1_box_width = 160   
    big1_box_height = 180   
    
    # Fill the box with a background color (e.g., GRAY)
    pygame.draw.rect(surface, GRAY, 
                    (big1_box_x, big1_box_y, big1_box_width, big1_box_height))

    # Draw the border with a contrasting color (e.g., BLACK)
    pygame.draw.rect(surface, BLACK, 
                    (big1_box_x, big1_box_y, big1_box_width, big1_box_height), 2)  # 2 is the thickness

    # Draw "Next Piece" box
    next_label = font.render("NEXT", True, BLACK)
    surface.blit(next_label, (GRID_OFFSET_X + GRID_WIDTH * BLOCK_SIZE + 80, 150))
    
    # Draw box
    next_box_x = GRID_OFFSET_X + GRID_WIDTH * BLOCK_SIZE + 50
    next_box_y = 180
    next_box_size = 120
    
    pygame.draw.rect(surface, BG_COLOR, 
                   (next_box_x, next_box_y, next_box_size, next_box_size))
    pygame.draw.rect(surface, BLACK, 
                   (next_box_x, next_box_y, next_box_size, next_box_size), 2)
    
    # Draw the piece
    draw_mini_piece(surface, piece, next_box_x, next_box_y, next_box_size)

def draw_held_piece(surface: pygame.Surface, piece: Optional[Piece]) -> None:

    big2_box_x = 260
    big2_box_y = 145
    
    big2_box_width = 160   
    big2_box_height = 180   
    
    # Fill the box with a background color (e.g., GRAY)
    pygame.draw.rect(surface, GRAY, 
                    (big2_box_x, big2_box_y, big2_box_width, big2_box_height))

    # Draw the border with a contrasting color (e.g., BLACK)
    pygame.draw.rect(surface, BLACK, 
                    (big2_box_x, big2_box_y, big2_box_width, big2_box_height), 2)  # 2 is the thickness

    # Draw "Hold" box
    hold_label = font.render("HOLD", True, BLACK)
    surface.blit(hold_label, (310, 150))
    
    # Draw box
    hold_box_x = 280
    hold_box_y = 180
    hold_box_size = 120
    
    pygame.draw.rect(surface, BG_COLOR, 
                   (hold_box_x, hold_box_y, hold_box_size, hold_box_size))
    pygame.draw.rect(surface, BLACK, 
                   (hold_box_x, hold_box_y, hold_box_size, hold_box_size), 2)
    
    # Draw the piece if there is one
    if piece:
        draw_mini_piece(surface, piece, hold_box_x, hold_box_y, hold_box_size)

def draw_info(surface: pygame.Surface) -> None:

    big3_box_x = 180
    big3_box_y = 335
    
    big3_box_width = 240   
    big3_box_height = 245 
    
    # Fill the box with a background color (e.g., GRAY)
    pygame.draw.rect(surface, GRAY, 
                    (big3_box_x, big3_box_y, big3_box_width, big3_box_height))

    # Draw the border with a contrasting color (e.g., BLACK)
    pygame.draw.rect(surface, BLACK, 
                    (big3_box_x, big3_box_y, big3_box_width, big3_box_height), 2)  # 2 is the thickness
    
    # Draw box
    stat_box_x = 200
    stat_box_y = 360
    stat_box_size = 200

    pygame.draw.rect(surface, BG_COLOR, 
                   (stat_box_x, stat_box_y, stat_box_size, stat_box_size))
    pygame.draw.rect(surface, BLACK, 
                   (stat_box_x, stat_box_y, stat_box_size, stat_box_size), 2)

    # Score
    score_text = font.render(f"Score: {score}", True, WHITE)
    surface.blit(score_text, (215, 390))
    
    # High Score
    high_score_text = font.render(f"High Score: {high_score}", True, WHITE)
    surface.blit(high_score_text, (215, 420))
    
    # Level
    level_text = font.render(f"Level: {level}", True, WHITE)
    surface.blit(level_text, (215, 450))
    
    # Lines cleared
    lines_text = font.render(f"Lines: {lines_cleared}", True, WHITE)
    surface.blit(lines_text, (215, 480))


    # Controls
    controls = [
        "Controls:",
        "← → : Move left/right",
        "↑ : Rotate",
        "↓ : Soft drop",
        "SPACE : Hard drop",
        "C : Hold piece",
        "P : Pause game",
        "R : Restart (when game over)"
    ]
    
    for i, text in enumerate(controls):
        ctrl_text = font.render(text, True, BLACK)
        surface.blit(ctrl_text, (785, 350 + i * 25))

def get_random_piece() -> Piece:
    # Use a bag randomizer to ensure fair piece distribution
    global piece_bag
    
    if len(piece_bag) == 0:
        # Refill the bag with all pieces
        piece_bag = list(SHAPES.keys())
        random.shuffle(piece_bag)
    
    # Get the next piece from the bag
    shape_name = piece_bag.pop()
    
    # Start pieces near the top of the grid but with enough room
    return Piece(GRID_WIDTH // 2 - 2, 0, shape_name)

def valid_position(piece: Optional[Piece], grid: List[List[Tuple[int, int, int]]]) -> bool:
    if piece is None:
        return False
        
    accepted_positions = [[(x, y) for x in range(GRID_WIDTH) if grid[y][x] == BLACK] for y in range(GRID_HEIGHT)]
    accepted_positions = [position for sublist in accepted_positions for position in sublist]
    
    blocks = piece.get_blocks()
    
    for block in blocks:
        if block[0] < 0 or block[0] >= GRID_WIDTH or block[1] >= GRID_HEIGHT:
            if block[1] >= 0:  # Only check if the block is actually inside the grid
                return False
        elif block[1] >= 0 and block not in accepted_positions:
            return False
    
    return True

def check_lost(locked_positions: Dict[Tuple[int, int], Tuple[int, int, int]], grid: List[List[Tuple[int, int, int]]]) -> bool:
    # First, check if any blocks are above the grid
    for pos in locked_positions:
        if pos[1] < 0:
            return True
    
    # Also check if a new piece would be able to spawn at starting position
    # This ensures the game ends when blocks reach the top
    test_piece = get_random_piece()
    if not valid_position(test_piece, grid):
        return True
        
    return False

def check_for_completed_rows(grid: List[List[Tuple[int, int, int]]]) -> List[int]:
    """Check for completed rows that should be cleared"""
    completed_rows = []
    for i in range(GRID_HEIGHT):
        if BLACK not in grid[i]:  # Row is full
            completed_rows.append(i)
    
    return completed_rows

def start_line_clear_animation(rows: List[int]) -> None:
    """Start the line clearing animation for the given rows"""
    global line_clear_animation_active, line_clear_animation_time, line_clear_rows, game_state
    
    if rows:
        line_clear_rows = rows
        line_clear_animation_active = True
        line_clear_animation_time = 0
        game_state = CLEARING_LINES
        
        # Play clear sound
        clear_sound.play()

def update_line_clear_animation(dt: float) -> None:
    """Update the line clearing animation"""
    global line_clear_animation_time, line_clear_animation_active, game_state
    
    if line_clear_animation_active:
        line_clear_animation_time += dt
        
        # If animation is complete, clear the rows
        if line_clear_animation_time >= clear_animation_duration:
            finalize_row_clearing()
            line_clear_animation_active = False
            game_state = PLAYING

def finalize_row_clearing() -> None:
    """Actually clear the rows after animation is complete"""
    global score, level, lines_cleared, high_score, line_clear_rows, need_new_piece, score_popups
    
    rows_cleared = len(line_clear_rows)
    
    if rows_cleared > 0:
        # Remove all completed rows from locked_positions
        new_locked = {}
        for pos in locked_positions:
            x, y = pos
            if y not in line_clear_rows:
                # Adjust y-value for each block based on how many rows below it were cleared
                new_y = y + len([row for row in line_clear_rows if row > y])
                new_locked[(x, new_y)] = locked_positions[pos]
        
        # Update locked_positions
        locked_positions.clear()
        locked_positions.update(new_locked)
        
        # Calculate score to add based on number of rows cleared
        points_to_add = 0
        if rows_cleared == 1:
            points_to_add = 100 * level
        elif rows_cleared == 2:
            points_to_add = 300 * level
        elif rows_cleared == 3:
            points_to_add = 500 * level
        elif rows_cleared == 4:
            points_to_add = 800 * level  # "Tetris" clear!
        
        # Calculate the position for score popup (middle of cleared rows)
        if line_clear_rows:
            avg_row = sum(line_clear_rows) / len(line_clear_rows)
            popup_x = GRID_OFFSET_X + (GRID_WIDTH * BLOCK_SIZE) // 2 - 30
            popup_y = GRID_OFFSET_Y + int(avg_row * BLOCK_SIZE)
            
            # Create the score popup
            score_popups.append(ScorePopup(popup_x, popup_y, points_to_add))
        
        # Update score
        score += points_to_add
        
        # Update high score if needed
        if score > high_score:
            high_score = score
            # Save high score to file
            try:
                with open('high_score.txt', 'w') as f:
                    f.write(str(high_score))
            except:
                pass
        
        # Update lines and level
        old_level = level
        lines_cleared += rows_cleared
        level = lines_cleared // 10 + 1
        
        # Play level up sound if level increased
        if level > old_level:
            level_up_sound.play()
    
    # Clear the list of rows to be cleared
    line_clear_rows.clear()
    
    # Now we need a new piece since clearing is done
    need_new_piece = True

def update_score_popups(dt: float) -> None:
    """Update all active score popups"""
    global score_popups
    # Update each popup and keep only the ones that are still active
    score_popups = [popup for popup in score_popups if popup.update(dt)]

def draw_score_popups(surface: pygame.Surface) -> None:
    """Draw all active score popups"""
    for popup in score_popups:
        popup.draw(surface)

def create_ghost_piece(current_piece: Piece, grid: List[List[Tuple[int, int, int]]]) -> Optional[Piece]:
    # Create a copy of the current piece
    ghost = current_piece.create_copy()
    
    # Drop it down until it hits something
    while valid_position(ghost, grid):
        ghost.y += 1
    
    # Move it back up one because we went too far
    ghost.y -= 1
    
    return ghost

def hard_drop(current_piece: Piece, grid: List[List[Tuple[int, int, int]]]) -> None:
    # Keep moving down until we hit something
    while valid_position(current_piece, grid):
        current_piece.y += 1
    
    # Move back up one because we went too far
    current_piece.y -= 1
    
    # Play drop sound
    drop_sound.play()

# Function to handle the hold piece functionality
def hold_piece(current_piece: Piece, held_piece: Optional[Piece], next_piece: Piece, can_hold: bool) -> Tuple[Piece, Optional[Piece], Piece, bool]:
    if not can_hold:
        return current_piece, held_piece, next_piece, can_hold

    if held_piece is None:
        held_piece = Piece(0, 0, current_piece.shape_name)  # Create a new piece with the same shape
        current_piece = next_piece
        next_piece = get_random_piece()  # Generate the next random piece
        can_hold = False  # Disallow holding until the piece has fallen
    else:
        # Swap current and held pieces
        temp_shape = current_piece.shape_name
        current_piece = Piece(GRID_WIDTH // 2 - 2, 0, held_piece.shape_name)
        held_piece = Piece(0, 0, temp_shape)
        can_hold = False  # Disallow holding until the piece has fallen

    return current_piece, held_piece, next_piece, can_hold

def draw_pause_screen() -> None:
    # Semi-transparent overlay
    s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    s.set_alpha(180)
    s.fill(BLACK)
    screen.blit(s, (0, 0))
    
    # Pause text
    pause_text = title_font.render("PAUSED", True, BLACK)
    screen.blit(pause_text, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 - 25))
    
    # Continue instructions
    continue_text = font.render("Press 'P' to continue", True, BLACK)
    screen.blit(continue_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 25))

    # In draw_pause_screen()
    back_rect = draw_back_button(screen)
    return back_rect
def restart_game() -> Tuple:
    # Reset game state
    global score, level, lines_cleared, game_over, next_piece, held_piece, can_hold, fall_time, fall_speed, paused, game_state
    global high_score, piece_bag, line_clear_animation_active, line_clear_animation_time, line_clear_rows, need_new_piece
    global score_popups  # Reset score popups
    
    score = 0
    level = 1
    lines_cleared = 0
    game_over = False
    paused = False
    held_piece = None
    can_hold = True
    game_state = PLAYING
    line_clear_animation_active = False
    line_clear_animation_time = 0
    line_clear_rows = []
    need_new_piece = False
    score_popups = []  # Clear all score popups
    
    locked_positions = {}
    grid = create_grid(locked_positions)
    
    # Initialize piece bag if needed
    if 'piece_bag' not in globals() or len(piece_bag) == 0:
        piece_bag = list(SHAPES.keys())
        random.shuffle(piece_bag)
    
    current_piece = get_random_piece()
    next_piece = get_random_piece()
    fall_time = 0
    
    return current_piece, next_piece, locked_positions, grid, fall_time

def SinglePlayerTetris(username: str) -> None:
    global score, level, lines_cleared, game_over, next_piece, held_piece, can_hold, fall_time, fall_speed, paused, game_state
    global high_score, piece_bag, line_clear_animation_active, line_clear_animation_time, line_clear_rows, need_new_piece
    global locked_positions, score_popups  # Make sure variables are accessible globally
    
    # Initialize piece bag for randomization
    piece_bag = list(SHAPES.keys())
    random.shuffle(piece_bag)
    
    # Initialize locked_positions as a global variable
    locked_positions = {}
    score_popups = []  # Initialize score popups list
    
    # Start game immediately in playing state
    current_piece, next_piece, locked_positions, grid, fall_time = restart_game()
    
    run = True
    change_piece = False
    
    while run:
        # Calculate fall speed based on level
        fall_speed = 0.2 - (level - 1) * fall_speed_per_level
        fall_speed = max(0.05, fall_speed)  # Don't let it get too fast
        
        # Get delta time for animations
        dt = clock.get_rawtime() / 1000
        
        grid = create_grid(locked_positions)
        
        # Check for completed rows after each piece is placed
        if game_state == PLAYING and not line_clear_animation_active:
            completed_rows = check_for_completed_rows(grid)
            if completed_rows:
                start_line_clear_animation(completed_rows)
                change_piece = False  # Reset change_piece flag
            # If we need a new piece after clearing lines
            if need_new_piece:
                current_piece = next_piece
                next_piece = get_random_piece()
                need_new_piece = False
                can_hold = True  # Reset the hold ability with a new piece
        
        # Track time for piece falling
        if not paused and game_state == PLAYING:
            fall_time += dt
            if fall_time >= fall_speed:
                fall_time = 0
                current_piece.y += 1
                if not valid_position(current_piece, grid):
                    current_piece.y -= 1
                    change_piece = True
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                pygame.quit()
                sys.exit()
            
            # After drawing pause/game over screen
            if paused or game_state == GAME_OVER:
                back_rect = draw_back_button(screen)
                # In event loop:
                if event.type == pygame.MOUSEBUTTONDOWN and back_rect.collidepoint(event.pos):
                    return  # or set a flag to exit to menu
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return


            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    # Return to main menu
                    return
            
                if event.key == pygame.K_p:
                    paused = not paused
                
                if game_state == GAME_OVER:
                    if event.key == pygame.K_r:
                        current_piece, next_piece, locked_positions, grid, fall_time = restart_game()

                if not paused and game_state == PLAYING:
                    if event.key == pygame.K_LEFT:
                        current_piece.x -= 1
                        if not valid_position(current_piece, grid):
                            current_piece.x += 1
                        else:
                            move_sound.play()
                    
                    elif event.key == pygame.K_RIGHT:
                        current_piece.x += 1
                        if not valid_position(current_piece, grid):
                            current_piece.x -= 1
                        else:
                            move_sound.play()
                    
                    elif event.key == pygame.K_DOWN:
                        current_piece.y += 1
                        if not valid_position(current_piece, grid):
                            current_piece.y -= 1
                        else:
                            move_sound.play()
                    
                    elif event.key == pygame.K_UP:
                        # Rotate
                        current_piece.rotation += 1
                        if not valid_position(current_piece, grid):
                            # Try wall kicks (left and right)
                            current_piece.x += 1
                            if not valid_position(current_piece, grid):
                                current_piece.x -= 2
                                if not valid_position(current_piece, grid):
                                    current_piece.x += 1
                                    current_piece.rotation -= 1
                                else:
                                    rotate_sound.play()
                            else:
                                rotate_sound.play()
                        else:
                            rotate_sound.play()
                    
                    elif event.key == pygame.K_SPACE:
                        # Hard drop
                        hard_drop(current_piece, grid)
                        change_piece = True
                    
                    elif event.key == pygame.K_c:
                        # Hold piece functionality
                        current_piece, held_piece, next_piece, can_hold = hold_piece(
                            current_piece, held_piece, next_piece, can_hold)
                        
                        # Play sound for hold
                        rotate_sound.play()
        
        # Update ghost piece
        ghost_piece = create_ghost_piece(current_piece, grid)
        
        # Update score popups
        update_score_popups(dt)
        
        # Update line clear animation if active
        if line_clear_animation_active:
            update_line_clear_animation(dt)
        
        # Lock the current piece if it has landed
        if change_piece and game_state == PLAYING:
            for pos in current_piece.get_blocks():
                if pos[1] >= 0:  # Only add to locked if actually in the grid
                    locked_positions[pos] = current_piece.color
            
            # Get new piece and reset variables
                        # Get new piece and reset variables
            current_piece = next_piece
            next_piece = get_random_piece()
            change_piece = False
            can_hold = True  # Enable hold again for the new piece
            
            # Check if game is lost
            if check_lost(locked_positions, grid):
                game_over = True
                game_state = GAME_OVER
                game_over_sound.play()
                add_score(username, score, mode='singleplayer')
            
            # Check for completed rows again with new piece
            completed_rows = check_for_completed_rows(grid)
            if completed_rows:
                start_line_clear_animation(completed_rows)
        
        # Draw everything
        screen.blit(background_image, (0, 0))
        
        # Draw the grid with current blocks
        draw_grid(screen, grid)
        
        # Draw ghost piece if we're playing
        if game_state == PLAYING and not paused:
            draw_piece(screen, ghost_piece, ghost=True)
        
        # Draw current piece if we're playing
        if game_state == PLAYING:
            draw_piece(screen, current_piece)
        
        # Draw UI elements
        draw_next_piece(screen, next_piece)
        draw_held_piece(screen, held_piece)
        draw_info(screen)
        
        # Draw score popups
        draw_score_popups(screen)
        
        # Draw pause screen if paused
        if paused:
            draw_pause_screen()
        
        # Draw game over screen
        if game_state == GAME_OVER:
            # Draw semi-transparent overlay
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            s.set_alpha(180)
            s.fill(BLACK)
            screen.blit(s, (0, 0))
            
            # Game over text
            game_over_text = title_font.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT // 2 - 50))
            
            # Final score
            final_score_text = font.render(f"Final Score: {score}", True, WHITE)
            screen.blit(final_score_text, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2))
            
            # High score text
            if score >= high_score:
                high_score_text = font.render("NEW HIGH SCORE!", True, (255, 215, 0))  # Gold color
                screen.blit(high_score_text, (SCREEN_WIDTH // 2 - 95, SCREEN_HEIGHT // 2 + 30))
            
            # Restart instructions
            restart_text = font.render("Press 'R' to restart", True, WHITE)
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 + 60))
        
            # Draw back button
            draw_back_button(screen)

        # Update the display
        pygame.display.update()
        
        # Frame rate control
        clock.tick(fps)
        dt = clock.get_rawtime() / 1000.0  # Delta time in seconds

if __name__ == "__main__":
    SinglePlayerTetris()