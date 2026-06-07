import random
import string
from flask import Flask, request, render_template
from flask_socketio import SocketIO, emit, join_room, leave_room

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tic-tac-toe-secret-key-12345!'
socketio = SocketIO(app, cors_allowed_origins="*")

# In-memory database of active game rooms
# Format: {room_id: {board_size: int, win_streak: int, players: [{sid, name, symbol}], current_turn: int, board: list}}
rooms = {}


def generate_room_code() -> str:
    """Generates a random 4-letter uppercase code for room identification."""
    while True:
        code = "".join(random.choices(string.ascii_uppercase, k=4))
        if code not in rooms:
            return code


def check_winner_on_server(board, size, win_streak):
    """Checks the flat board array on the server for a winner."""
    directions = [
        (0, 1),   # Right
        (1, 0),   # Down
        (1, 1),   # Down-Right
        (1, -1)   # Down-Left
    ]

    for r in range(size):
        for c in range(size):
            player = board[r * size + c]
            if player == 0:
                continue

            for dr, dc in directions:
                end_r = r + (win_streak - 1) * dr
                end_c = c + (win_streak - 1) * dc

                if 0 <= end_r < size and 0 <= end_c < size:
                    match = True
                    coords = []
                    for i in range(win_streak):
                        curr_r = r + i * dr
                        curr_c = c + i * dc
                        coords.append((curr_r, curr_c))
                        if board[curr_r * size + curr_c] != player:
                            match = False
                            break

                    if match:
                        return int(player), coords
    return None, None


def is_full_on_server(board) -> bool:
    """Checks if the board is completely filled."""
    return all(val != 0 for val in board)


@app.route('/')
def index():
    return render_template('index.html')


@socketio.on('create_room')
def on_create_room(data):
    """Creates a new game room."""
    player_name = data.get('name', 'Host')
    board_size = int(data.get('size', 3))
    win_streak = int(data.get('win_streak', 3))

    room_code = generate_room_code()

    rooms[room_code] = {
        "board_size": board_size,
        "win_streak": win_streak,
        "players": [{"sid": request.sid, "name": player_name, "symbol": "X"}],
        "current_turn": 0,
        "board": [0] * (board_size * board_size)
    }

    join_room(room_code)
    emit('room_created', {'room_code': room_code, 'player_symbol': 'X'})


@socketio.on('join_room')
def on_join_room(data):
    """Joins an existing game room."""
    room_code = data.get('room_code', '').upper()
    player_name = data.get('name', 'Opponent')

    if room_code not in rooms:
        emit('error', {'message': 'Room not found.'})
        return

    room = rooms[room_code]
    if len(room['players']) >= 2:
        emit('error', {'message': 'Room is full.'})
        return

    room['players'].append({"sid": request.sid, "name": player_name, "symbol": "O"})
    join_room(room_code)

    # Broadcast start game to both players
    p1 = room['players'][0]
    p2 = room['players'][1]

    emit('start_game', {
        'room_code': room_code,
        'board_size': room['board_size'],
        'win_streak': room['win_streak'],
        'players': [p1['name'], p2['name']],
        'p1_sid': p1['sid'],
        'p2_sid': p2['sid']
    }, to=room_code)


@socketio.on('play_move')
def on_play_move(data):
    """Handles turn coordination and move execution."""
    room_code = data.get('room_code', '').upper()
    row = int(data.get('row'))
    col = int(data.get('col'))

    if room_code not in rooms:
        emit('error', {'message': 'Room not found.'})
        return

    room = rooms[room_code]
    players = room['players']

    # Verify it is this player's turn
    current_player = players[room['current_turn']]
    if current_player['sid'] != request.sid:
        emit('error', {'message': 'Not your turn!'})
        return

    # Update board state (X is 1, O is 2)
    player_val = 1 if current_player['symbol'] == 'X' else 2
    room['board'][row * room['board_size'] + col] = player_val

    # Broadcast move to the opponent
    emit('move_played', {
        'row': row,
        'col': col,
        'player_symbol': current_player['symbol'],
        'next_player_name': players[1 - room['current_turn']]['name']
    }, to=room_code, include_self=False)

    # Check for win or draw
    winner_val, winning_coords = check_winner_on_server(room['board'], room['board_size'], room['win_streak'])
    if winner_val is not None:
        emit('game_over', {
            'status': 'win',
            'winner_name': current_player['name'],
            'winner_symbol': current_player['symbol'],
            'winning_coords': winning_coords
        }, to=room_code)
        rooms.pop(room_code, None)
    elif is_full_on_server(room['board']):
        emit('game_over', {
            'status': 'draw'
        }, to=room_code)
        rooms.pop(room_code, None)
    else:
        # Switch turn index
        room['current_turn'] = 1 - room['current_turn']


@socketio.on('disconnect')
def on_disconnect():
    """Handles clean room termination on disconnect."""
    for room_code, room in list(rooms.items()):
        for player in room['players']:
            if player['sid'] == request.sid:
                emit('opponent_left', {'message': f'{player["name"]} disconnected.'}, to=room_code)
                leave_room(room_code)
                rooms.pop(room_code, None)
                break


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
