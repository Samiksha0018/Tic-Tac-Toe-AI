
from ai_engine import get_ai_move

# Test board
# AI = O
# Human = X

board = [
    "X", "X", "",
    "O", "", "",
    "", "", ""
]

print("Current Board:")

for i in range(0, 9, 3):
    print(board[i:i+3])

print("\nAI is thinking...")

move, explanation, nodes = get_ai_move(
    board,
    "Impossible"
)

print("\nAI selected position:", move)

print("AI explanation:", explanation)

print("Positions evaluated:", nodes)

if move is not None:
    board[move] = "O"

print("\nUpdated Board:")

for i in range(0, 9, 3):
    print(board[i:i+3])
