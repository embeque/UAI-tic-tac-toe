#!/usr/bin/env python3
"""Tic-tac-toe rules and AI for the web front-end in this directory.

The board is a flat list of 9 cells, numbered like a phone keypad::

    0 1 2
    3 4 5
    6 7 8

Empty cells hold ``EMPTY`` (an empty string), the human plays ``HUMAN`` (X)
and the computer plays ``AI`` (O).  ``winner()`` reports the game state and
``ai_move()`` picks the computer's move according to a difficulty setting.
"""

import random

EMPTY = ""
HUMAN = "X"
AI = "O"

DIFFICULTIES = ("easy", "medium", "hard")

# Rows, columns and both diagonals.
WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)

# How often "medium" plays the perfect (minimax) move instead of a random one.
MEDIUM_PERFECT_CHANCE = 0.5


def winner(board):
    """Return ``(result, symbol, line)`` for the board.

    ``result`` is ``"winner"`` (with the winning ``symbol`` and the three
    ``line`` indexes), ``"draw"``, or ``None`` while the game is still on.
    """
    for line in WIN_LINES:
        a, b, c = line
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return "winner", board[a], list(line)
    if all(cell != EMPTY for cell in board):
        return "draw", None, None
    return None, None, None


def ai_move(board, difficulty="hard"):
    """Pick the AI's move for ``board`` and return its cell index."""
    free = [i for i, cell in enumerate(board) if cell == EMPTY]
    if not free:
        raise ValueError("no moves left on the board")

    if difficulty not in DIFFICULTIES:
        difficulty = "hard"

    if difficulty == "easy":
        return random.choice(free)
    if difficulty == "medium" and random.random() > MEDIUM_PERFECT_CHANCE:
        return random.choice(free)
    return _best_move(board)


def _best_move(board):
    """Return the index of the score-maximising move for the AI."""
    _, move = _minimax(board, AI, 0)
    return move


def _minimax(board, player, depth):
    """Score every continuation; return ``(score, best_move)``.

    The AI maximises, the human minimises.  Winning sooner (and losing later)
    scores better, so the AI takes an available win and delays defeat.
    """
    result, symbol, _ = winner(board)
    if result == "winner":
        return (10 - depth if symbol == AI else depth - 10), None
    if result == "draw":
        return 0, None

    best_score = None
    best_move = None
    opponent = AI if player == HUMAN else HUMAN

    for i, cell in enumerate(board):
        if cell != EMPTY:
            continue
        board[i] = player
        score, _ = _minimax(board, opponent, depth + 1)
        board[i] = EMPTY

        if best_score is None or (score > best_score if player == AI else score < best_score):
            best_score, best_move = score, i

    return best_score, best_move
