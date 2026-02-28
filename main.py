import pygame
import sys
import json
import os
from multi import MultiplayerTetris
from single import SinglePlayerTetris
from leaderboard import show_leaderboard

pygame.init()
pygame.mixer.init()

# Colors (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (76, 187, 23)       # For Single Player
BLUE = (30, 144, 255)       # For Multiplayer
ORANGE = (255, 165, 0)      # For Leaderboard

# Screen setup
WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tetris Login")

LEADERBOARD_FILE = "leaderboard.json"
USER_FILE = "users.json"  # Add this line

# Load background image and resize
background_image = pygame.image.load("tetris1.png")
background_image = pygame.transform.scale(background_image, (WIDTH, HEIGHT))
menu_bg = pygame.image.load("tetris2.png")
menu_bg = pygame.transform.scale(menu_bg, (WIDTH, HEIGHT))
leaderboard_bg = pygame.image.load("tetris3.png")  # Using same bg as menu for now - replace with your leaderboard bg
leaderboard_bg = pygame.transform.scale(leaderboard_bg, (WIDTH, HEIGHT))

# Fonts
font = pygame.font.SysFont('Arial', 150, bold=True)
small_font = pygame.font.SysFont('Arial', 40)
input_font = pygame.font.SysFont('Arial', 32)

# === ADDED: Loading screen function ===
def show_loading_screen(duration=3000):
    import math

    loading_start = pygame.time.get_ticks()
    bar_width = 400
    bar_height = 30
    bar_x = WIDTH // 2 - bar_width // 2
    bar_y = HEIGHT // 2 + 60

    block_width = 30
    block_height = 30
    jump_height = 25  # Max vertical jump
    
    while pygame.time.get_ticks() - loading_start < duration:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        screen.blit(background_image, (0, 0))

        # Draw loading bar background
        pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height), border_radius=10)

        # Calculate and draw progress
        elapsed = pygame.time.get_ticks() - loading_start
        progress = min(1.0, elapsed / duration)
        filled_width = int(bar_width * progress)
        pygame.draw.rect(screen, (0, 200, 0), (bar_x, bar_y, filled_width, bar_height), border_radius=10)

        # Calculate block position
        block_center_x = bar_x + filled_width
        block_center_x = max(bar_x + block_width // 2, min(block_center_x, bar_x + bar_width - block_width // 2))
        sine_wave = math.sin(progress * math.pi * 2)
        jump_offset = abs(int(jump_height * sine_wave))
        block_y = bar_y - block_height - jump_offset

        # Draw jumping block
        block_rect = pygame.Rect(0, 0, block_width, block_height)
        block_rect.centerx = block_center_x
        block_rect.y = block_y
        pygame.draw.rect(screen, (255, 255, 255), block_rect, border_radius=6)

        pygame.display.update()
        clock.tick(60)


def load_users():
    global users
    if os.path.exists(USER_FILE):
        with open(USER_FILE, 'r') as f:
            users = json.load(f)
    else:
        users = {"admin": "1234"}
        save_users()

def save_users():
    with open(USER_FILE, 'w') as f:
        json.dump(users, f)

# Input states
username = ''
password = ''
active_input = None
error_message = ''

username_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 + 50, 300, 40)
password_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 + 110, 300, 40)
login_button = pygame.Rect(WIDTH//2 - 160, HEIGHT//2 + 180, 150, 50)
signup_button = pygame.Rect(WIDTH//2 + 10, HEIGHT//2 + 180, 150, 50)

# Cursor blinking
cursor_visible = True
cursor_timer = 0
cursor_interval = 500

# State
game_state = "login"

# Load users
load_users()

# Clock
clock = pygame.time.Clock()

# === ADDED: Show loading screen before main UI ===
show_loading_screen(2000)

# Main loop
running = True
while running:
    # Handle events first
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state == "login":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if username_rect.collidepoint(event.pos):
                    active_input = 'username'
                elif password_rect.collidepoint(event.pos):
                    active_input = 'password'
                elif login_button.collidepoint(event.pos):
                    if username in users and users[username] == password:
                        show_loading_screen(2000)
                        pygame.mixer.music.load("sounds/bgm.mp3")  # Load your bgm
                        pygame.mixer.music.play(-1)  # Play in a loop
                        game_state = "menu"
                    else:
                        error_message = "Incorrect username or password."
                elif signup_button.collidepoint(event.pos):
                    if username in users:
                        error_message = "Username already taken!"
                    elif username and password:
                        users[username] = password
                        save_users()
                        error_message = "Sign up successful! You can now login."
                    else:
                        error_message = "Username and password cannot be empty."
                else:
                    active_input = None

            elif event.type == pygame.KEYDOWN:
                if active_input == 'username':
                    if event.key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    elif event.key == pygame.K_RETURN:
                        active_input = 'password'
                    else:
                        username += event.unicode
                elif active_input == 'password':
                    if event.key == pygame.K_BACKSPACE:
                        password = password[:-1]
                    elif event.key == pygame.K_RETURN:
                        if username in users and users[username] == password:
                            show_loading_screen(2000)
                            pygame.mixer.music.load("sounds/bgm.mp3")  # Load your bgm
                            pygame.mixer.music.play(-1)  # Play in a loop
                            game_state = "menu"
                        else:
                            error_message = "Incorrect username or password."
                    else:
                        password += event.unicode

        elif game_state == "menu":
            if event.type == pygame.MOUSEBUTTONDOWN:
                button_width, button_height = 300, 60
                button_x = WIDTH // 2 - button_width // 2

                start_button = pygame.Rect(button_x, HEIGHT//2 - 100, button_width, button_height)
                multiplayer_button = pygame.Rect(button_x, HEIGHT//2 - 30, button_width, button_height)
                leaderboard_button = pygame.Rect(button_x, HEIGHT//2 + 40, button_width, button_height)

                if start_button.collidepoint(event.pos):
                    SinglePlayerTetris(username)
                    game_state = "menu"
                    screen.blit(menu_bg, (0, 0))
                    pygame.display.update()
                elif multiplayer_button.collidepoint(event.pos):
                    multiplayer = MultiplayerTetris(screen, username, lambda: None)
                    multiplayer.run()
                elif leaderboard_button.collidepoint(event.pos):
                    game_state = "leaderboard"

        elif game_state == "leaderboard":
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if back_rect.collidepoint(mouse_pos):
                    game_state = "menu"

    # Then update the display
    if game_state == "login":
        screen.blit(background_image, (0, 0))
        # Render login screen elements...
        
    elif game_state == "menu":
        screen.blit(menu_bg, (0, 0))
        # Render menu screen elements...
        
    elif game_state == "leaderboard":
        back_rect = show_leaderboard(screen, leaderboard_bg, WIDTH, HEIGHT)

    # Blinking cursor timer
    cursor_timer += clock.get_time()
    if cursor_timer >= cursor_interval:
        cursor_visible = not cursor_visible
        cursor_timer = 0

    if game_state == "login":
        # Username box
        username_color = (0, 200, 0) if active_input == 'username' else (0, 0, 0)
        pygame.draw.rect(screen, (255, 255, 255), username_rect, border_radius=5)
        pygame.draw.rect(screen, username_color, username_rect, 3, border_radius=5)
        username_text = input_font.render(username, True, (0, 0, 0))
        screen.blit(username_text, (username_rect.x + 10, username_rect.y + 5))
        if active_input == 'username' and cursor_visible:
            cursor_x = username_rect.x + 10 + username_text.get_width() + 2
            pygame.draw.line(screen, (0, 0, 0), (cursor_x, username_rect.y + 5), (cursor_x, username_rect.y + 35), 2)

        # Password box
        password_color = (0, 200, 0) if active_input == 'password' else (0, 0, 0)
        pygame.draw.rect(screen, (255, 255, 255), password_rect, border_radius=5)
        pygame.draw.rect(screen, password_color, password_rect, 3, border_radius=5)
        hidden_password = '*' * len(password)
        password_text = input_font.render(hidden_password, True, (0, 0, 0))
        screen.blit(password_text, (password_rect.x + 10, password_rect.y + 5))
        if active_input == 'password' and cursor_visible:
            cursor_x = password_rect.x + 10 + password_text.get_width() + 2
            pygame.draw.line(screen, (0, 0, 0), (cursor_x, password_rect.y + 5), (cursor_x, password_rect.y + 35), 2)

        # Buttons
        pygame.draw.rect(screen, (0, 200, 0), login_button, border_radius=8)
        login_text = small_font.render("LOGIN", True, (255, 255, 255))
        screen.blit(login_text, (login_button.x + 20, login_button.y + 5))

        pygame.draw.rect(screen, (0, 120, 255), signup_button, border_radius=8)
        signup_text = small_font.render("SIGN UP", True, (255, 255, 255))
        screen.blit(signup_text, (signup_button.x + 10, signup_button.y + 5))

        # Error message
        if error_message:
            color = (255, 0, 0) if "successful" not in error_message else (0, 150, 0)
            msg_text = input_font.render(error_message, True, color)
            msg_rect = msg_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 260))
            screen.blit(msg_text, msg_rect)

    elif game_state == "menu":
        button_width, button_height = 300, 60
        button_x = WIDTH // 2 - button_width // 2

        start_button = pygame.Rect(button_x, HEIGHT//2 - 100, button_width, button_height)
        multiplayer_button = pygame.Rect(button_x, HEIGHT//2 - 30, button_width, button_height)
        leaderboard_button = pygame.Rect(button_x, HEIGHT//2 + 40, button_width, button_height)

        pygame.draw.rect(screen, GREEN, start_button, border_radius=12)
        pygame.draw.rect(screen, BLUE, multiplayer_button, border_radius=12)
        pygame.draw.rect(screen, ORANGE, leaderboard_button, border_radius=12)

        sp_text = small_font.render("Single Player", True, WHITE)
        mp_text = small_font.render("Multiplayer", True, WHITE)
        lb_text = small_font.render("Leaderboard", True, WHITE)

        screen.blit(sp_text, (start_button.centerx - sp_text.get_width() // 2, start_button.centery - sp_text.get_height() // 2))
        screen.blit(mp_text, (multiplayer_button.centerx - mp_text.get_width() // 2, multiplayer_button.centery - mp_text.get_height() // 2))
        screen.blit(lb_text, (leaderboard_button.centerx - lb_text.get_width() // 2, leaderboard_button.centery - lb_text.get_height() // 2))
        
    pygame.display.update()
    clock.tick(60)

pygame.mixer.music.stop()
pygame.quit()
sys.exit()