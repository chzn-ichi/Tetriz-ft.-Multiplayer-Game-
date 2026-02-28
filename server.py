import socket
import threading
import json
import time
import os

HOST = '0.0.0.0'
PORT = 5555

clients = []  # List of connected clients
ready_status = {}  # Tracks whether each player is ready
lock = threading.Lock()  # Thread safety for shared data

#for leaderboard
LEADERBOARD_FILE = "leaderboard.json"

def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, 'r') as f:
            return json.load(f)
    return []

def save_leaderboard(leaderboard):
    with open(LEADERBOARD_FILE, 'w') as f:
        json.dump(leaderboard, f)

def add_score(username, score, mode='multiplayer'):
    leaderboard = load_leaderboard()
    leaderboard = [entry for entry in leaderboard if not (entry['username'] == username and entry['mode'] == mode)]
    leaderboard.append({'username': username, 'score': score, 'mode': mode})
    mode_entries = [entry for entry in leaderboard if entry['mode'] == mode]
    mode_entries.sort(key=lambda x: x['score'], reverse=True)
    if len(mode_entries) > 10:
        cutoff_score = mode_entries[9]['score']
        mode_entries = [entry for entry in mode_entries if entry['score'] >= cutoff_score]
    leaderboard = [entry for entry in leaderboard if entry['mode'] != mode]
    leaderboard.extend(mode_entries)
    save_leaderboard(leaderboard)


# Broadcast a message to all clients except the sender (if specified)
def broadcast(message, sender_conn=None):
    with lock:
        for client in clients:
            conn = client['conn']
            if conn != sender_conn:
                try:
                    conn.send((json.dumps(message) + '\\n').encode())
                except:
                    pass

# Handle a connected client
def handle_client(conn, addr):
    try:
        username = conn.recv(1024).decode()
        with lock:
            # Remove any existing client with same username
            clients[:] = [c for c in clients if c['username'] != username]
            clients.append({'conn': conn, 'addr': addr, 'username': username, 'paired': False, 'opponent': None, 'state': 'lobby'})
            ready_status[username] = False
        update_lobby()

        buffer = ""
        while True:
            data = conn.recv(2048)
            if not data:
                break
            buffer += data.decode()
            while '\\n' in buffer:
                line, buffer = buffer.split('\\n', 1)
                if not line.strip():
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError as e:
                    print(f"JSON decode error from {addr}: {e}")
                    continue

                if msg['type'] == 'ready':
                    with lock:
                        ready_status[username] = msg['ready']
                    update_lobby()
                    check_pairings()

                elif msg['type'] == 'chat':
                    # Broadcast chat message to all in lobby
                    chat_msg = {
                        'type': 'chat',
                        'from': username,
                        'message': msg['message']
                    }
                    # Send to all clients regardless of state
                    broadcast(chat_msg, conn)  # Send to everyone except sender

                elif msg['type'] == 'start':
                    # Update player state to 'playing'
                    with lock:
                        for client in clients:
                            if client['username'] == username:
                                client['state'] = 'playing'
                                break

                elif msg['type'] == 'game_over':
                    # Update player state to 'lobby'
                    with lock:
                        for client in clients:
                            if client['username'] == username:
                                client['state'] = 'game_over'
                                # Notify opponent
                                if client['opponent']:
                                    opponent_name = client['opponent']
                                    for opponent in clients:
                                        if opponent['username'] == opponent_name:
                                            try:
                                                opponent['conn'].send((json.dumps({
                                                    'type': 'opponent_game_over',
                                                    'username': username,
                                                    'score': msg.get('score', 0)
                                                }) + '\\n').encode())
                                            except:
                                                pass
                                            break
                            
                                break
                elif msg['type'] == 'return_to_lobby':
                    # Reset player state to lobby and ready status
                    with lock:
                        for client in clients:
                            if client['username'] == username:
                                client['state'] = 'lobby'
                                client['paired'] = False
                                client['opponent'] = None
                                ready_status[username] = False  # Ensure player is marked not ready
                                break
                    update_lobby()
                    check_pairings()

                elif msg['type'] == 'submit_score':
                    username = msg['username']
                    score = msg['score']
                    mode = msg.get('mode', 'multiplayer')
                    add_score(username, score, mode)

                elif msg['type'] == 'get_leaderboard':
                    mode = msg.get('mode', 'multiplayer')
                    leaderboard = load_leaderboard()
                    mode_entries = [entry for entry in leaderboard if entry['mode'] == mode]
                    mode_entries.sort(key=lambda x: x['score'], reverse=True)
                    conn.send((json.dumps({'type': 'leaderboard', 'entries': mode_entries}) + '\n').encode())

                elif msg['type'] == 'score':
                    # Find the opponent
                    with lock:
                        opponent_conn = None
                        for client in clients:
                            if client['username'] == username:
                                if client['opponent']:  # Only send if paired
                                    opponent_name = client['opponent']
                                    for opponent in clients:
                                        if opponent['username'] == opponent_name:
                                            opponent_conn = opponent['conn']
                                            break
                                    break
                    
                    if opponent_conn:
                        try:
                            opponent_conn.send((json.dumps({'type': 'score', 'value': msg.get('value', 0)}) + '\\n').encode())
                        except:
                            pass   

                elif msg['type'] == 'current_piece':
                    # Relay current piece data to opponent
                    with lock:
                        opponent_conn = None
                        for client in clients:
                            if client['username'] == username:
                                if client['opponent']:
                                    opponent_name = client['opponent']
                                    for opponent in clients:
                                        if opponent['username'] == opponent_name:
                                            opponent_conn = opponent['conn']
                                            break
                                    break
                    
                    if opponent_conn:
                        try:
                            opponent_conn.send((json.dumps({'type': 'current_piece', 'piece': msg['piece']}) + '\\n').encode())
                        except:
                            pass

                elif msg['type'] == 'board':
                    # Similar to score handling
                    with lock:
                        opponent_conn = None
                        for client in clients:
                            if client['username'] == username:
                                opponent_name = client['opponent']
                                break
                        for client in clients:
                            if client['username'] == opponent_name:
                                opponent_conn = client['conn']
                                break
                    
                    if opponent_conn:
                        try:
                            opponent_conn.send((json.dumps({'type': 'board', 'board': msg['board']}) + '\\n').encode())
                        except:
                            pass

    except Exception as e:
        print(f"Error handling client {addr}: {e}")
    finally:
        with lock:
            # Clean up disconnected player
            opponent_name = None
            for client in clients:
                if client['conn'] == conn:
                    opponent_name = client['opponent']
                    break
            
            clients[:] = [c for c in clients if c['conn'] != conn]
            if username in ready_status:
                del ready_status[username]
            
            # Notify opponent
            if opponent_name:
                for client in clients:
                    if client['username'] == opponent_name:
                        try:
                            client['conn'].send((json.dumps({'type': 'opponent_disconnected'}) + '\\n').encode())
                            client['opponent'] = None
                            client['paired'] = False
                            ready_status[client['username']] = False
                        except:
                            pass
                        break
        conn.close()
        update_lobby()


import threading
import json
import time

def send_countdown_and_start(player1, player2):
    try:
        for i in range(3, 0, -1):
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
            time.sleep(1)
        
        start_msg = (json.dumps({'type': 'start'}) + '\\n').encode()
        player1['conn'].send(start_msg)
        player2['conn'].send(start_msg)
    except Exception as e:
        print(f"Error during countdown/start: {e}")
        player1['paired'] = False
        player2['paired'] = False
        player1['opponent'] = None
        player2['opponent'] = None

def check_pairings():
    with lock:
        ready_players = [
            c for c in clients if ready_status.get(c['username'], False) 
            and not c['paired'] and c['state'] == 'lobby'
            ]
        
        while len(ready_players) >= 2:
            player1 = ready_players.pop(0)
            player2 = ready_players.pop(0)

            # Double-check states before pairing
            if (player1['state'] != 'lobby' or player2['state'] != 'lobby' or
                player1['paired'] or player2['paired']):
                continue
            
            player1['paired'] = True
            player2['paired'] = True
            player1['opponent'] = player2['username']
            player2['opponent'] = player1['username']

            # Reset game states
            player1['state'] = 'lobby'
            player2['state'] = 'lobby'
            
            # Start countdown and start in a separate thread to avoid blocking
            threading.Thread(target=send_countdown_and_start, args=(player1, player2), daemon=True).start()


# Send updated lobby info to all clients
def update_lobby():
    with lock:
        players = [{'name': c['username'], 'ready': ready_status.get(c['username'], False)} for c in clients]
        message = {'type': 'lobby', 'players': players}
        for client in clients:
            try:
                client['conn'].send((json.dumps(message) + '\\n').encode())
            except:
                pass

# Notify all clients to start the game
def start_game():
    message = {'type': 'start'}
    for client in clients:
        try:
            client['conn'].send((json.dumps(message) + '\\n').encode())
        except:
            pass

# Accept incoming client connections
def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"Server listening on {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    start_server()


