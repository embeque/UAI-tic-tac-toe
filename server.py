#!/usr/bin/env python3
"""Tiny Python backend for the HTML/CSS tic-tac-toe front-end.

All game logic lives in logic.py next to this file (a copy in the parent
directory is also accepted).  The web page is a dumb, pretty face: it sends
the board after your move, the server plays the AI's step and returns the
updated board + result.

Run:  python3 server.py   →  http://localhost:8787
"""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)

# Import the shared logic module: prefer the copy in this directory, but keep
# the parent directory importable for older layouts that used ../logic.py.
sys.path.insert(0, PARENT)
sys.path.insert(0, HERE)
import logic  # noqa: E402

PORT = int(os.environ.get("PORT", 8787))


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/move":
            return self._send(404, {"error": "not found"})

        try:
            length = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(length))
            if not isinstance(req, dict):
                raise ValueError
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"error": "bad JSON"})

        board, difficulty, error = self._validate(req)
        if error:
            return self._send(400, {"error": error})

        try:
            # Did the human's last move end the game?
            result, symbol, line = logic.winner(board)
            if result:
                return self._send(200, self._reply(board, result, symbol, line))

            # Otherwise: AI's turn (minimax lives in logic.py)
            board[logic.ai_move(board, difficulty)] = logic.AI
            result, symbol, line = logic.winner(board)
            self._send(200, self._reply(board, result, symbol, line))
        except Exception:  # never leave the browser hanging on a server bug
            self._send(500, {"error": "internal error"})

    @staticmethod
    def _reply(board, result, symbol, line):
        return {"board": board, "result": result, "symbol": symbol, "line": line}

    @staticmethod
    def _validate(req):
        """Return (board, difficulty, error); error is None when valid."""
        board = req.get("board")
        if (not isinstance(board, list) or len(board) != 9
                or any(v not in (logic.EMPTY, logic.HUMAN, logic.AI) for v in board)):
            return None, None, "invalid board"
        if board.count(logic.HUMAN) != board.count(logic.AI) + 1:
            return None, None, "invalid board"  # humans alternate; X is one ahead

        difficulty = req.get("difficulty", "hard")
        if difficulty not in logic.DIFFICULTIES:
            difficulty = "hard"

        return board[:], difficulty, None

    def log_message(self, fmt, *args):  # keep the console quiet
        pass


if __name__ == "__main__":
    print(f"Tic-tac-toe serving on http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
