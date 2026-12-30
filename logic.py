#!/usr/bin/env python3
"""Tic-tac-toe rules, AI and position analysis for the web front-end.

The board is a flat list of 9 cells, numbered like a phone keypad::

    0 1 2
    3 4 5
    6 7 8

Empty cells hold ``EMPTY`` (an empty string), the human plays ``HUMAN`` (X)
and the computer plays ``AI`` (O).

Scores are always written from the AI's point of view: positive means the AI
is winning, negative means the human is winning, 0 is a draw.  The magnitude
says how close the result is (10 = already decided, 1 = decided on the last
move), so the numbers move smoothly like a chess evaluation as a game goes on.
"""

import random
from functools import lru_cache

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


def evaluate(board, player=AI):
    """Return the AI-points score of ``board`` with ``player`` to move."""
    outcome, plies = _solve(tuple(board), player)
    return _score(outcome, plies)


def analyse(board, player=AI):
    """Return ``(best_score, {cell: score})`` for ``player`` to move.

    ``best_score`` is what perfect play from this position is worth; the dict
    holds the score every legal move leads to, so a move's quality can be
    measured as the difference between the two.
    """
    moves = [i for i, cell in enumerate(board) if cell == EMPTY]
    if not moves:
        return evaluate(board, player), {}

    scores = {}
    for i in moves:
        board[i] = player
        outcome, plies = _solve(tuple(board), _other(player))
        board[i] = EMPTY
        scores[i] = _score(outcome, plies + 1)

    best = max(scores.values()) if player == AI else min(scores.values())
    return best, scores


def choose_move(board, difficulty="hard", analysis=None):
    """Return the AI's move for ``board`` with the given ``difficulty``.

    ``analysis`` may be a pre-computed ``(best_score, scores)`` from
    :func:`analyse` to avoid solving the same position twice.
    """
    free = [i for i, cell in enumerate(board) if cell == EMPTY]
    if not free:
        raise ValueError("no moves left on the board")

    if difficulty not in DIFFICULTIES:
        difficulty = "hard"
    if difficulty == "easy":
        return random.choice(free)
    if difficulty == "medium" and random.random() > MEDIUM_PERFECT_CHANCE:
        return random.choice(free)

    best, scores = analysis if analysis else analyse(board, AI)
    return random.choice([i for i in free if scores[i] == best])


def ai_move(board, difficulty="hard"):
    """Pick the AI's move for ``board`` and return its cell index."""
    return choose_move(board, difficulty)


def _other(player):
    return HUMAN if player == AI else AI


def _score(outcome, plies):
    """Turn an outcome + plies-to-finish into an AI-points score."""
    if outcome == AI:
        return 10 - plies      # winning sooner is stronger
    if outcome == HUMAN:
        return plies - 10      # losing later is less bad
    return 0


def _rank(outcome, player, plies):
    """Sort key: own win > draw > loss, then faster wins / slower losses."""
    if outcome is None:
        return (0, 0)
    if outcome == player:
        return (1, -plies)
    return (-1, plies)


@lru_cache(maxsize=None)
def _solve(board, player):
    """Return ``(outcome, plies)`` under perfect play for ``player`` to move.

    ``board`` is a tuple; ``outcome`` is ``AI``, ``HUMAN`` or ``None`` for a
    draw, and ``plies`` is how many moves are left until the game ends.
    Positions repeat constantly, so the whole game tree is cached.
    """
    result, symbol, _ = winner(board)
    if result == "winner":
        return symbol, 0
    if result == "draw":
        return None, 0

    other = _other(player)
    best_key = None
    best_outcome, best_plies = None, 0

    for i, cell in enumerate(board):
        if cell != EMPTY:
            continue
        child = board[:i] + (player,) + board[i + 1:]
        outcome, plies = _solve(child, other)
        plies += 1
        key = _rank(outcome, player, plies)
        if best_key is None or key > best_key:
            best_key, best_outcome, best_plies = key, outcome, plies

    return best_outcome, best_plies
