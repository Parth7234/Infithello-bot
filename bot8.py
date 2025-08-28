
import random
import copy

def is_valid_move(state, x, y, color):
    if state[y][x] != '_':
        return False
    
    opponent = 'W' if color == 0 else 'B'
    player = 'B' if color == 0 else 'W'
    
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]
    for dx, dy in directions:
        nx, ny = x + dx, y + dy
        found_opponent = False
        while 0 <= nx < len(state[0]) and 0 <= ny < len(state):
            if state[ny][nx] == opponent:
                found_opponent = True
            elif state[ny][nx] == player and found_opponent:
                return True
            else:
                break
            nx += dx
            ny += dy
    
    return False

def get_valid_moves(state, color):
    return [(x, y) for y in range(len(state)) for x in range(len(state[0])) if is_valid_move(state, x, y, color)]

def apply_move(state, x, y, color):
    new_state = copy.deepcopy(state)
    player = 'B' if color == 0 else 'W'
    new_state[y][x] = player
    return new_state

def evaluate_board(state, color):
    player = 'B' if color == 0 else 'W'
    return sum(row.count(player) for row in state)

def move_ordering(moves, state, color):
    """Sort moves based on heuristic evaluation for faster pruning"""
    return sorted(moves, key=lambda move: evaluate_board(apply_move(state, move[0], move[1], color), color), reverse=True)

def minimax(state, depth, alpha, beta, maximizing, color):
    valid_moves = get_valid_moves(state, color if maximizing else 1 - color)
    
    if depth == 0 or not valid_moves:
        return evaluate_board(state, color), None
    
    best_move = None
    ordered_moves = move_ordering(valid_moves, state, color if maximizing else 1 - color)

    if maximizing:
        max_eval = float('-inf')
        for move in ordered_moves:
            new_state = apply_move(state, move[0], move[1], color)
            eval_score, _ = minimax(new_state, depth - 1, alpha, beta, False, color)
            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break  # Beta cutoff
        return max_eval, best_move
    else:
        min_eval = float('inf')
        for move in ordered_moves:
            new_state = apply_move(state, move[0], move[1], 1 - color)
            eval_score, _ = minimax(new_state, depth - 1, alpha, beta, True, color)
            if eval_score < min_eval:
                min_eval = eval_score
                best_move = move
            beta = min(beta, eval_score)
            if beta <= alpha:
                break  # Alpha cutoff
        return min_eval, best_move

def play(total_turns, turn_no, color, state, result):
    remaining_moves = total_turns - turn_no
    valid_moves = get_valid_moves(state, color)
    num_moves = len(valid_moves)

    # 🎲 Play random moves for the first many turns
    if remaining_moves > 5:
        if valid_moves:
            result[0], result[1] = random.choice(valid_moves)
            return

    # 🧠 Depth 5 → 4 → 3 → 2 → 1 if num_moves < 6 in the last 5 turns
    if remaining_moves <= 5 and num_moves < 6:
        depth = remaining_moves  # 5 → 4 → 3 → 2 → 1

    # 📉 Depth 3 → 2 → 1 if num_moves < 12 in the last 3 turns
    elif remaining_moves <= 3 and num_moves < 12:
        depth = remaining_moves  # 3 → 2 → 1

    # 🔍 Depth 2 → 1 in the last 2 moves
    elif remaining_moves <= 2:
        depth = remaining_moves  # 2 → 1

    # Otherwise, continue random play
    else:
        if valid_moves:
            result[0], result[1] = random.choice(valid_moves)
            return

    # Use Minimax with calculated depth
    if valid_moves:
        _, best_move = minimax(state, depth, float('-inf'), float('inf'), True, color)
        if best_move:
            result[0], result[1] = best_move
            return

    # If no valid moves exist, find an empty cell next to any piece
    for y in range(len(state)):
        for x in range(len(state[0])):
            if state[y][x] == '_':  # Empty cell
                # Check if it's adjacent to any existing piece
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < len(state[0]) and 0 <= ny < len(state) and state[ny][nx] in ['B', 'W']:
                        result[0], result[1] = x, y
                        return

    # Failsafe: Pick any empty cell (should never be needed)
    for y in range(len(state)):
        for x in range(len(state[0])):
            if state[y][x] == '_':
                result[0], result[1] = x, y
                return


