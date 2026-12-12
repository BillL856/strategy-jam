import sys
import json
import random


def get_move(state):
    legal_moves = state["legal_moves"]

    if not legal_moves:
        return [-1, -1]

    return random.choice(legal_moves)


def main():
    for line in sys.stdin:
        try:
            state = json.loads(line)
            move = get_move(state)
            print(state, file=sys.stderr)

            print(json.dumps({"move": move}), flush=True)

        except (json.JSONDecodeError, KeyError):
            print(json.dumps({"move": [-1, -1]}), flush=True)


if __name__ == "__main__":
    main()
