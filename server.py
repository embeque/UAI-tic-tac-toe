#!/usr/bin/env python3
"""Tiny Python backend for the HTML/CSS tic-tac-toe front-end.

All game logic lives in ../logic.py (imported here). The web page is a
dumb, pretty face: it sends the board after your move, the server plays
the AI's minimax move and returns the updated board + result.

Run:  python3 server.py   →  http://localhost:8787
"""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Import the shared logic module from the parent directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# import logic  # noqa: E402

PORT = int(os.environ.get("PORT", 8787))
HERE = os.path.dirname(os.path.abspath(__file__))


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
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
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"error": "bad JSON"})

        board, difficulty = self._validate(req)
        if board is None:
            return self._send(400, {"error": "invalid board"})

        # Did the human's last move end the game?
        result, symbol, line = logic.winner(board)
        if result:
            return self._send(200, self._reply(board, result, symbol, line))

        # Otherwise: AI's turn (minimax lives in logic.py)
        board[logic.ai_move(board, difficulty)] = logic.AI
        result, symbol, line = logic.winner(board)
        self._send(200, self._reply(board, result, symbol, line))

    @staticmethod
    def _reply(board, result, symbol, line):
        return {"board": board, "result": result, "symbol": symbol, "line": line}

    @staticmethod
    def _validate(req):
        """Return (board, difficulty) or (None, None) if the payload is bad."""
        board = req.get("board")
        if (not isinstance(board, list) or len(board) != 9
                or any(v not in (logic.EMPTY, logic.HUMAN, logic.AI) for v in board)):
            return None, None
        if board.count(logic.HUMAN) != board.count(logic.AI) + 1:
            return None, None  # humans alternate; X must be exactly one ahead
        return board[:], req.get("difficulty", "hard")

    def log_message(self, fmt, *args):  # keep the console quiet
        pass


if __name__ == "__main__":
    print(f"Tic-tac-toe serving on http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
