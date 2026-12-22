
import random
from game_logic import check_winner, is_draw


def get_empty_cells(board):
    return [
        i for i in range(9)
        if board[i] == ""
    ]


def minimax(board, is_ai, alpha, beta):
    global nodes_checked
    nodes_checked += 1

    winner = check_winner(board)

    if winner == "O":
        return 10

    if winner == "X":
        return -10

    if is_draw(board):
        return 0

    if is_ai:
        best_score = -float("inf")

        for move in get_empty_cells(board):
            board[move] = "O"

            score = minimax(
                board, False, alpha, beta
            )

            board[move] = ""

            best_score = max(best_score, score)
            alpha = max(alpha, best_score)

            if beta <= alpha:
                break

        return best_score

    else:
        best_score = float("inf")

        for move in get_empty_cells(board):
            board[move] = "X"

            score = minimax(
                board, True, alpha, beta
            )

            board[move] = ""

            best_score = min(best_score, score)
            beta = min(beta, best_score)

            if beta <= alpha:
                break

        return best_score


def get_ai_move(board, difficulty):

    global nodes_checked
    nodes_checked = 0

    available = get_empty_cells(board)

    if not available:
        return None, "No moves remaining.", 0

    # EASY: Random move
    if difficulty == "Easy":

        move = random.choice(available)

        return (
            move,
            "Easy mode selected a random available cell.",
            0
        )

    # MEDIUM: Win or block
    if difficulty == "Medium":

        for move in available:
            board[move] = "O"

            if check_winner(board) == "O":
                board[move] = ""

                return (
                    move,
                    "Medium mode found a winning move.",
                    0
                )

            board[move] = ""

        for move in available:
            board[move] = "X"

            if check_winner(board) == "X":
                board[move] = ""

                return (
                    move,
                    "Medium mode blocked your winning move.",
                    0
                )

            board[move] = ""

        if 4 in available:
            return (
                4,
                "Medium mode selected the center.",
                0
            )

        corners = [
            i for i in [0, 2, 6, 8]
            if i in available
        ]

        if corners:
            move = random.choice(corners)

            return (
                move,
                "Medium mode selected a corner.",
                0
            )

        move = random.choice(available)

        return (
            move,
            "Medium mode selected an available move.",
            0
        )

    # IMPOSSIBLE: Minimax with Alpha-Beta Pruning
    best_score = -float("inf")
    best_move = available[0]

    for move in available:

        board[move] = "O"

        score = minimax(
            board,
            False,
            -float("inf"),
            float("inf")
        )

        board[move] = ""

        if score > best_score:
            best_score = score
            best_move = move

    explanation = (
        "Impossible mode evaluated future moves "
        "using Minimax and Alpha-Beta Pruning. "
        "The AI selected the strongest available move."
    )

    return best_move, explanation, nodes_checked
