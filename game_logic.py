
# ==========================================
# SMART ARENA - GAME LOGIC
# ==========================================

# All possible winning combinations
WINNING_COMBINATIONS = [
    (0, 1, 2),  # First row
    (3, 4, 5),  # Second row
    (6, 7, 8),  # Third row

    (0, 3, 6),  # First column
    (1, 4, 7),  # Second column
    (2, 5, 8),  # Third column

    (0, 4, 8),  # Diagonal
    (2, 4, 6)   # Other diagonal
]


# Check whether a player has won
def check_winner(board):

    for combination in WINNING_COMBINATIONS:

        a, b, c = combination

        if (
            board[a] != ""
            and board[a] == board[b]
            and board[b] == board[c]
        ):

            return board[a]

    return None


# Check whether the board is full
def is_draw(board):

    return "" not in board and check_winner(board) is None


# Get available positions
def get_available_moves(board):

    return [
        index
        for index in range(9)
        if board[index] == ""
    ]


# Place a player's symbol
def make_move(board, position, player):

    if position < 0 or position > 8:
        return False

    if board[position] != "":
        return False

    if player not in ["X", "O"]:
        return False

    if check_winner(board) is not None:
        return False

    if is_draw(board):
        return False

    board[position] = player

    return True


# Get game status
def get_game_status(board):

    winner = check_winner(board)

    if winner == "X":
        return "Player Wins!"

    elif winner == "O":
        return "AI Wins!"

    elif is_draw(board):
        return "It's a Draw!"

    else:
        return "Game in Progress"


# Reset the board
def reset_board():

    return [""] * 9


# ==========================================
# GET WINNING POSITIONS
# ==========================================

def get_winning_positions(board):

    for combination in WINNING_COMBINATIONS:

        a, b, c = combination

        if (
            board[a] != ""
            and board[a] == board[b]
            and board[b] == board[c]
        ):

            return list(combination)

    return []
