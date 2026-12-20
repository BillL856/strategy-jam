import json
import sys
import time

WINNING_LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)

CELL_WEIGHTS = (3, 2, 3, 2, 4, 2, 3, 2, 3)
INF = 10**9
WIN_SCORE = 10**7


def check_small_winner(mini):
    for a, b, c in WINNING_LINES:
        v = mini[a]
        if v != 0 and v == mini[b] == mini[c]:
            return v
    if 0 not in mini:
        return 3
    return 0


def check_macro_winner(macro):
    for a, b, c in WINNING_LINES:
        v = macro[a]
        if v in (1, 2) and v == macro[b] == macro[c]:
            return v
    if 0 not in macro:
        return 3
    return 0


def get_legal_moves(board, macro, forced_loc):
    moves = []
    if forced_loc == -1 or macro[forced_loc] != 0:
        for b in range(9):
            if macro[b] == 0:
                mini = board[b]
                for c in range(9):
                    if mini[c] == 0:
                        moves.append((b, c))
    else:
        mini = board[forced_loc]
        for c in range(9):
            if mini[c] == 0:
                moves.append((forced_loc, c))
    return moves


def line_score(vals, me, opp, win_w, two_w, block_w):
    my_c = 0
    opp_c = 0
    tie_c = 0
    for v in vals:
        if v == me:
            my_c += 1
        elif v == opp:
            opp_c += 1
        elif v == 3:
            tie_c += 1

    if tie_c > 0 or (my_c > 0 and opp_c > 0):
        return 0
    if my_c == 3:
        return win_w
    if opp_c == 3:
        return -win_w
    if my_c == 2:
        return two_w
    if opp_c == 2:
        return -block_w
    return 0


def evaluate(board, macro, me, forced_loc):
    opp = 3 - me
    macro_status = check_macro_winner(macro)
    if macro_status == me:
        return WIN_SCORE
    if macro_status == opp:
        return -WIN_SCORE
    if macro_status == 3:
        return 0

    score = 0

    # Macro board lines & ownership
    for a, b, c in WINNING_LINES:
        score += line_score(
            (macro[a], macro[b], macro[c]),
            me,
            opp,
            win_w=500_000,
            two_w=4_500,
            block_w=5_500,
        )

    for b in range(9):
        m = macro[b]
        if m == me:
            score += 1_200 * (CELL_WEIGHTS[b] // 2)
        elif m == opp:
            score -= 1_300 * (CELL_WEIGHTS[b] // 2)
        elif m == 0:
            # Mini-board internal threats & positional control
            mini = board[b]
            mini_score = 0
            for a, c_idx, d in WINNING_LINES:
                mini_score += line_score(
                    (mini[a], mini[c_idx], mini[d]),
                    me,
                    opp,
                    win_w=400,
                    two_w=45,
                    block_w=55,
                )
            for idx, v in enumerate(mini):
                if v == me:
                    mini_score += CELL_WEIGHTS[idx] * 3
                elif v == opp:
                    mini_score -= CELL_WEIGHTS[idx] * 3
            score += mini_score

    # Slight tactical nudge for forced_loc state
    if forced_loc != -1 and macro[forced_loc] == 0:
        score += 20

    return score


def order_moves(moves, board, macro, me):
    opp = 3 - me
    scored = []
    for b, c in moves:
        prio = CELL_WEIGHTS[c]
        mini = board[b]

        # Check if (b, c) wins or ties mini-board b
        old = mini[c]
        mini[c] = me
        res = check_small_winner(mini)
        mini[c] = old

        if res == me:
            prio += 200
            # Extra bonus if winning b creates a macro threat
            macro[b] = me
            if check_macro_winner(macro) == me:
                prio += 10_000
            macro[b] = 0
        elif res == 3:
            prio += 25

        # Penalize sending opponent to a completed/tied board (gives free choice)
        if macro[c] != 0:
            prio -= 60
        else:
            # Penalize sending opponent to a mini-board they can immediately win
            opp_mini = board[c]
            for a, x, y in WINNING_LINES:
                if c in (a, x, y):
                    line_vals = [opp_mini[a], opp_mini[x], opp_mini[y]]
                    if line_vals.count(opp) == 2 and line_vals.count(0) == 1:
                        prio -= 90
                        break

        # Slight bonus for blocking opponent's 2-in-a-row inside mini-board b
        for a, x, y in WINNING_LINES:
            if c in (a, x, y):
                line_vals = [mini[a], mini[x], mini[y]]
                if line_vals.count(opp) == 2 and line_vals.count(0) == 1:
                    prio += 35

        scored.append((prio, b, c))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [(b, c) for _, b, c in scored]


def alphabeta(board, macro, forced_loc, depth, alpha, beta, maximizing, me, deadline):
    if time.perf_counter() >= deadline:
        return evaluate(board, macro, me, forced_loc), True

    macro_status = check_macro_winner(macro)
    if macro_status == me:
        return WIN_SCORE + depth * 10_000, False
    if macro_status == (3 - me):
        return -WIN_SCORE - depth * 10_000, False
    if macro_status == 3 or depth == 0:
        return evaluate(board, macro, me, forced_loc), False

    legal = get_legal_moves(board, macro, forced_loc)
    if not legal:
        return 0, False

    turn_player = me if maximizing else (3 - me)
    ordered = order_moves(legal, board, macro, turn_player)
    timed_out = False

    if maximizing:
        value = -INF
        for b, c in ordered:
            prev_cell = board[b][c]
            prev_macro = macro[b]

            board[b][c] = turn_player
            small_res = check_small_winner(board[b])
            if small_res != 0:
                macro[b] = small_res

            next_forced = c if macro[c] == 0 else -1
            child_val, child_to = alphabeta(
                board, macro, next_forced, depth - 1, alpha, beta, False, me, deadline
            )

            board[b][c] = prev_cell
            macro[b] = prev_macro

            if child_to:
                timed_out = True
                break

            if child_val > value:
                value = child_val
            if value > alpha:
                alpha = value
            if alpha >= beta:
                break
        return value, timed_out
    else:
        value = INF
        for b, c in ordered:
            prev_cell = board[b][c]
            prev_macro = macro[b]

            board[b][c] = turn_player
            small_res = check_small_winner(board[b])
            if small_res != 0:
                macro[b] = small_res

            next_forced = c if macro[c] == 0 else -1
            child_val, child_to = alphabeta(
                board, macro, next_forced, depth - 1, alpha, beta, True, me, deadline
            )

            board[b][c] = prev_cell
            macro[b] = prev_macro

            if child_to:
                timed_out = True
                break

            if child_val < value:
                value = child_val
            if value < beta:
                beta = value
            if alpha >= beta:
                break
        return value, timed_out


def choose_move(state, time_budget=0.35):
    legal_raw = state.get("legal_moves") or []
    if not legal_raw:
        return [-1, -1]

    legal_set = {tuple(m) for m in legal_raw}
    me = state["player"]
    board = [list(mini) for mini in state["board"]]
    macro = list(state["macro_board"])
    forced_loc = state["forced_location"]

    ordered = order_moves([tuple(m) for m in legal_raw], board, macro, me)
    best_move = ordered[0]

    start = time.perf_counter()
    deadline = start + time_budget

    # Depth 1 is always completed; deeper depths run if time permits.
    for max_depth in range(1, 7):
        if max_depth > 1 and time.perf_counter() >= deadline:
            break

        alpha = -INF
        beta = INF
        current_best = best_move
        current_best_val = -INF
        completed_depth = True

        for b, c in ordered:
            prev_cell = board[b][c]
            prev_macro = macro[b]

            board[b][c] = me
            small_res = check_small_winner(board[b])
            if small_res != 0:
                macro[b] = small_res

            next_forced = c if macro[c] == 0 else -1
            val, timed_out = alphabeta(
                board, macro, next_forced, max_depth - 1, alpha, beta, False, me, deadline
            )

            board[b][c] = prev_cell
            macro[b] = prev_macro

            if timed_out:
                completed_depth = False
                break

            if val > current_best_val:
                current_best_val = val
                current_best = (b, c)
            if val > alpha:
                alpha = val

        if completed_depth:
            best_move = current_best
            # Re-order root moves so next iteration searches best candidate first
            ordered = [best_move] + [m for m in ordered if m != best_move]

        if current_best_val >= WIN_SCORE // 2:
            break

    move = list(best_move)
    if tuple(move) not in legal_set:
        return list(legal_raw[0])
    return move


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            state = json.loads(line)
            move = choose_move(state)
            print(json.dumps({"move": move}), flush=True)
        except Exception as exc:
            print(f"error: {exc}", file=sys.stderr, flush=True)
            try:
                legal = state.get("legal_moves") or []
                fallback = legal[0] if legal else [-1, -1]
            except Exception:
                fallback = [-1, -1]
            print(json.dumps({"move": fallback}), flush=True)


if __name__ == "__main__":
    main()