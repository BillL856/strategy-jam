const readline = require("readline");

function chooseMove(state) {
  const legalMoves = state.legal_moves;

  // TODO: Implement your strategy here.
  return legalMoves[Math.floor(Math.random() * legalMoves.length)];
}

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false,
});

rl.on("line", (line) => {
  try {
    const state = JSON.parse(line);
    const move = chooseMove(state);

    console.log(JSON.stringify({ move }));
  } catch (err) {
    console.log(JSON.stringify({ move: [-1, -1] }));
  }
});
