# SITHS Coding Club Strategy Jam
## Ultimate Tic-Tac-Toe

### About the Game

For a rundown on the rules, visit this site:

[Ultimate Tic-Tac-Toe - Math with Bad Drawings](https://mathwithbaddrawings.com/2013/06/16/ultimate-tic-tac-toe/)

### Getting Started

I have example bots in Python, C, and JavaScript, but you can probably make a bot with just about any language.

`engine.py` is a program I wrote to handle 2 games between 2 bots:
- One game where the first bot plays as X.
- One game where the second bot plays as X.

Example usage:

```bash
python3 engine.py "python3 bot1.py" "./bot2.exe"
```

### Bot Interface

Your bot communicates with the engine through standard input and output (stdin/stdout).

The engine sends your bot the current game state as JSON, and your bot responds with its chosen move as JSON.

### State Formatting

Note: Generally, 0 is ongoing, 1 is X, 2 is O, and 3 is a tie.

The engine sends a JSON object in the following format:

```json
{
    "player": 1,
    "opponent": 2,
    "turn_number": 1,
    "board": [[0/1/2]*9]*9,
    "macro_board": [0/1/2/3]*9,
    "forced_location": -1,
    "last_move": [board_index, position_index],
    "legal_moves": [[board_index, position_index]]
}
```

### Bot Response

Your bot must respond with a JSON object containing its chosen move.

Example:

```json
{
    "move": [4, 2]
}
```

The move must be one of the moves provided in `legal_moves`.

Your bot should output exactly one JSON response per turn, followed by a newline.

**Important:** Your bot will remain running throughout the game. It will receive a new game state every turn, so make sure it can continuously read input and respond.


### Rules

We will be holding it in a round-robin format, where everyone gets to go against everyone. If you make an invalid or illegal move, you will instantly lose the game. (it may be worth just checking if the move is in the provided legal move pool!)
A win is worth 3 points, a draw 1 point, and a loss 0 points.


### Good Luck!

May the best bot win!
