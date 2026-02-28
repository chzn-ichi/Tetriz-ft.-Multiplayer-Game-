# leaderboard.py
import pygame
import json
import os

# Initialize pygame
pygame.init()

LEADERBOARD_FILE = "leaderboard.json"

def load_leaderboard():
    """Load leaderboard data from JSON file"""
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, 'r') as f:
            return json.load(f)
    return []

def save_leaderboard(leaderboard):
    """Save leaderboard data to JSON file"""
    with open(LEADERBOARD_FILE, 'w') as f:
        json.dump(leaderboard, f)

def add_score(username, score, mode='singleplayer'):
    leaderboard = load_leaderboard()
    prev_entry = next((entry for entry in leaderboard if entry['username'] == username and entry['mode'] == mode), None)
    if prev_entry:
        if score > prev_entry['score']:
            leaderboard = [entry for entry in leaderboard if not (entry['username'] == username and entry['mode'] == mode)]
            leaderboard.append({'username': username, 'score': score, 'mode': mode})
        # else: do nothing, keep the old (higher) score
    else:
        leaderboard.append({'username': username, 'score': score, 'mode': mode})

    # Filter for this mode and sort
    mode_entries = [entry for entry in leaderboard if entry['mode'] == mode]
    mode_entries.sort(key=lambda x: x['score'], reverse=True)

    # If more than 10, keep all with score >= 10th place
    if len(mode_entries) > 10:
        cutoff_score = mode_entries[9]['score']
        mode_entries = [entry for entry in mode_entries if entry['score'] >= cutoff_score]

    # Remove all entries for this mode from leaderboard, then add back the filtered ones
    leaderboard = [entry for entry in leaderboard if entry['mode'] != mode]
    leaderboard.extend(mode_entries)
    save_leaderboard(leaderboard)

# Add to leaderboard.py or a new ui_utils.py
def draw_back_button(screen):
    back_rect = pygame.Rect(40, 40, 50, 50)
    mouse_pos = pygame.mouse.get_pos()
    is_hovered = back_rect.collidepoint(mouse_pos)
    back_color = (220, 70, 70) if is_hovered else (180, 50, 50)
    pygame.draw.rect(screen, back_color, back_rect, border_radius=10)
    arrow_color = (255, 255, 255)
    arrow = [
        (back_rect.left + 30, back_rect.top + 15),
        (back_rect.left + 20, back_rect.centery),
        (back_rect.left + 30, back_rect.bottom - 15)
    ]
    pygame.draw.polygon(screen, arrow_color, arrow)
    return back_rect


def show_leaderboard(screen, background_image, width, height):
    """Display the leaderboard screen"""
    screen.blit(background_image, (0, 0))
    
    leaderboard = load_leaderboard()
    bebas_font = pygame.font.Font("BebasNeue-Regular.ttf", 28)

    # Separate singleplayer and multiplayer entries
    singleplayer_scores = [entry for entry in leaderboard if entry.get('mode') == 'singleplayer']
    multiplayer_scores = [entry for entry in leaderboard if entry.get('mode') == 'multiplayer']

    # Sort both descending by score, apply top 10 with ties logic
    def top10_with_ties(entries):
        entries = sorted(entries, key=lambda x: x['score'], reverse=True)
        if len(entries) > 10:
            cutoff = entries[9]['score']
            entries = [e for e in entries if e['score'] >= cutoff]
        return entries

    singleplayer_scores = top10_with_ties(singleplayer_scores)
    multiplayer_scores = top10_with_ties(multiplayer_scores)

    # Colors for top 3 ranks
    rank_colors = [
        (212, 175, 55),   # Gold for 1st
        (170, 169, 173),  # Silver for 2nd
        (205, 127, 50)    # Bronze for 3rd
    ]

    # Positions and spacing
    left_x = 150
    right_x = width // 2 + 10
    start_y = 215
    line_height = 40


    # Draw singleplayer leaderboard
    for i, entry in enumerate(singleplayer_scores):
        color = rank_colors[i] if i < 3 else (255, 255, 255)
        line = f"{i+1}. {entry['username']} - {entry['score']}"
        text = bebas_font.render(line, True, color)
        screen.blit(text, (left_x, start_y + i * line_height))

    # Draw multiplayer leaderboard
    for i, entry in enumerate(multiplayer_scores):
        color = rank_colors[i] if i < 3 else (255, 255, 255)
        line = f"{i+1}. {entry['username']} - {entry['score']}"
        text = bebas_font.render(line, True, color)
        screen.blit(text, (right_x, start_y + i * line_height))

    # Back button (top-left corner)
    back_rect = pygame.Rect(40, 40, 50, 50)
    mouse_pos = pygame.mouse.get_pos()
    is_hovered = back_rect.collidepoint(mouse_pos)
    back_color = (220, 70, 70) if is_hovered else (180, 50, 50)
    pygame.draw.rect(screen, back_color, back_rect, border_radius=10)

    arrow_color = (255, 255, 255)
    arrow = [
        (back_rect.left + 30, back_rect.top + 15),
        (back_rect.left + 20, back_rect.centery),
        (back_rect.left + 30, back_rect.bottom - 15)
    ]
    pygame.draw.polygon(screen, arrow_color, arrow)

    return back_rect