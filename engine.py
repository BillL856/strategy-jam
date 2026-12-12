import subprocess
import json
import sys
import shlex

"""
Example usage:
python3 engine.py "python3 bot1.py" "./bot2.exe"


Note: generally, 0 is ongoing, 1 is X, 2 is O, 3 is a tie
{
    "player": 1/2,
    "opponent": 1/2,
    "turn_number": turn #,
    "board": board state, list of mini-boards,
    "macro_board": macro_board, list of 0/1/2/3 for the larger 3x3 board,
    "forced_location": the mini-board you're forced to move to,
    "last_move": previously played move, in the format [board_index, position_index],
    "legal_moves": list of moves in the format [board_index, position_index],
}

"""

WINNING_LINES = [
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
]

bot_cmds = [shlex.split(cmd) for cmd in sys.argv[1:3]]


def start_bot(command, stderr_file):
    return subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=stderr_file,
        text=True,
        bufsize=1,
    )


def stop_bot(bot):
    if bot.poll() is None:
        bot.stdin.close()

        try:
            bot.wait(timeout=1)
        except subprocess.TimeoutExpired:
            bot.kill()
            bot.wait()


def send_state(bot, state):
    bot.stdin.write(json.dumps(state) + "\n")
    bot.stdin.flush()


def get_move(bot):
    response = bot.stdout.readline()

    if not response:
        return [-1, -1]

    try:
        data = json.loads(response)
        move = data["move"]

        if (
            not isinstance(move, list)
            or len(move) != 2
            or any(type(x) is not int for x in move)
        ):
            return [-1, -1]

        return move

    except (json.JSONDecodeError, KeyError, ValueError, TypeError):
        return [-1, -1]


def get_legal_moves(board, macro_board, forced_loc):
    moves = []

    if forced_loc == -1 or macro_board[forced_loc] != 0:
        for i in range(9):
            if macro_board[i] == 0:
                for j in range(9):
                    if board[i][j] == 0:
                        moves.append([i, j])
    else:
        for i in range(9):
            if board[forced_loc][i] == 0:
                moves.append([forced_loc, i])

    return moves


def make_game_state(
    current_player,
    turn,
    board,
    macro_board,
    forced_loc,
    last_move,
    legal_moves,
):
    return {
        "player": current_player,
        "opponent": 3 - current_player,
        "turn_number": turn,
        "board": board,
        "macro_board": macro_board,
        "forced_location": forced_loc,
        "last_move": last_move,
        "legal_moves": legal_moves,
    }


def check_small_winner(board):
    for a, b, c in WINNING_LINES:
        if board[a] != 0 and board[a] == board[b] == board[c]:
            return board[a]

    if 0 not in board:
        return 3

    return 0


def check_macro_winner(macro_board):
    for a, b, c in WINNING_LINES:
        if macro_board[a] != 0 and macro_board[a] != 3:
            if macro_board[a] == macro_board[b] == macro_board[c]:
                return macro_board[a]

    if 0 not in macro_board:
        return 3

    return 0


def make_move(board, macro_board, move, player):
    board_index, cell_index = move

    board[board_index][cell_index] = player

    winner = check_small_winner(board[board_index])

    if winner != 0:
        macro_board[board_index] = winner


def start_game(bot_x, bot_o):
    move_history = []

    board = [[0] * 9 for _ in range(9)]
    macro_board = [0] * 9
    forced_loc = -1
    current_player = 1
    turn = 1
    last_move = None
    status = 0  # 0 is ongoing, 1 is X wins, 2 is O wins, 3 is a tie
    reason = None

    while True:
        current_bot = bot_x if current_player == 1 else bot_o

        legal_moves = get_legal_moves(board, macro_board, forced_loc)
        if not legal_moves:
            status = 3
            reason = "No legal moves available! Tie!"
            break

        current_bot = bot_x if current_player == 1 else bot_o

        state = make_game_state(
            current_player,
            turn,
            board,
            macro_board,
            forced_loc,
            last_move,
            legal_moves,
        )

        send_state(current_bot, state)
        move = get_move(current_bot)

        if move not in legal_moves:
            status = 3 - current_player  # insta DQ
            reason = "Bot attempted to play an illegal/invalid move! Disqualified!"
            break

        make_move(board, macro_board, move, current_player)

        status = check_macro_winner(macro_board)

        move_history.append(
            {"turn": turn, "player": current_player, "board": move[0], "cell": move[1]}
        )

        if status == 3:
            reason = "Macro board tie!"
            break
        elif status in (1, 2):
            reason = "Macro board win!"
            break

        last_move = move
        forced_loc = move[1]

        current_player = 3 - current_player
        turn += 1

    return {
        "winner": status,
        "reason": reason,
        "moves": move_history,
        "total_turns": turn,
        "final_board": board,
        "final_macro_board": macro_board,
    }


def print_summary(game, game_number):
    print(f"\n--- Game {game_number} ---")

    if game_number == 1:
        x_bot, o_bot = "First bot", "Second bot"
    else:
        x_bot, o_bot = "Second bot", "First bot"

    if game["winner"] == 1:
        print(f"Winner: {x_bot} (X)")
    elif game["winner"] == 2:
        print(f"Winner: {o_bot} (O)")
    else:
        print("Result: Tie")

    print(f"Reason: {game['reason']}")
    print(f"Total turns: {game['total_turns']}")

    symbols = [".", "X", "O", "="]

    print("\nFinal macro board:")
    for i in range(0, 9, 3):
        print(" ".join(symbols[x] for x in game["final_macro_board"][i : i + 3]))

    print("\nFinal board:")

    board = game["final_board"]

    for i in range(3):
        for j in range(3):
            row = []

            for k in range(3):
                mini_board = board[i * 3 + k]
                row.append(" ".join(symbols[x] for x in mini_board[j * 3 : j * 3 + 3]))

            print(" | ".join(row))

        if i != 2:
            print("-" * 25)


def run_game(n):
    with open(f"bot{n}_stderr.log", "w") as err1, open(
        f"bot{1-n}_stderr.log", "w"
    ) as err2:

        p1 = start_bot(bot_cmds[n], err1)
        p2 = start_bot(bot_cmds[1 - n], err2)

        try:
            return start_game(p1, p2)
        finally:
            stop_bot(p1)
            stop_bot(p2)


def main():
    game1 = run_game(0)
    game2 = run_game(1)

    print_summary(game1, 1)
    print_summary(game2, 2)

    with open("log.json", "w") as log_file:
        json.dump([game1, game2], log_file, indent=4)


if __name__ == "__main__":
    main()
