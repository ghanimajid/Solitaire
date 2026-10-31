import threading
from functools import wraps

from flask import Flask, jsonify, request
from flask_cors import CORS

from src.card import Card
from src.game import Game
from src.hint import find_hint
from api.serializer import game_to_dict, hint_to_dict, stats_to_dict
from api.storage import load_stats, save_stats

app = Flask(__name__)
CORS(app)

lock = threading.RLock()        # one player, but requests can overlap (tick vs hint)
stats = load_stats()
game = Game(1)


# ---------- helpers ----------
def locked(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        with lock:
            return fn(*args, **kwargs)
    return wrapper


def reply(success=True, message="", **extra):
    body = {"success": success, "message": message, "state": game_to_dict(game)}
    body.update(extra)
    return jsonify(body)


def bad_request(message):
    return jsonify({"success": False, "message": message}), 400


def blocked():
    if game.is_won():
        return reply(False, "The game is won. Start a new game.")
    return None


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def valid_pile(i):
    return is_int(i) and 0 <= i < 7


def end_if_won():
    if game.is_won():
        stats.record_game(game)
        save_stats(stats)


def do_move(src, dst):
    if not isinstance(src, dict) or not isinstance(dst, dict):
        return False, "Bad move format."
    s, d = src.get("type"), dst.get("type")

    if s == "tableau":
        i, k = src.get("index"), src.get("cardIndex")
        if not valid_pile(i):
            return False, "Bad source pile."
        pile = game.tableau.piles[i]
        if not is_int(k) or k < 0 or k >= pile.size:
            return False, "Bad card index."
        count = pile.size - k
        if d == "tableau":
            if not valid_pile(dst.get("index")):
                return False, "Bad target pile."
            ok = game.tableau_to_tableau(i, dst["index"], count)
        elif d == "foundation":
            ok = count == 1 and game.tableau_to_foundation(i)
        else:
            return False, "Bad target."
    elif s == "waste":
        if d == "tableau":
            if not valid_pile(dst.get("index")):
                return False, "Bad target pile."
            ok = game.waste_to_tableau(dst["index"])
        elif d == "foundation":
            ok = game.waste_to_foundation()
        else:
            return False, "Bad target."
    elif s == "foundation":
        suit = src.get("suit")
        if suit not in Card.SUITS or d != "tableau" or not valid_pile(dst.get("index")):
            return False, "Bad foundation move."
        ok = game.foundation_to_tableau(suit, dst["index"])
    else:
        return False, "Bad source."
    return ok, "That move is not allowed."


# ---------- read-only ----------
@app.get("/api/state")
@locked
def get_state():
    return reply(True)


@app.get("/api/stats")
@locked
def get_stats():
    return jsonify(stats_to_dict(stats))


@app.get("/api/hint")
@locked
def get_hint():
    b = blocked()
    if b:
        return b
    m = find_hint(game)
    if m is None:
        return reply(False, "No moves available.")
    return reply(True, m.describe(), hint=hint_to_dict(game, m))


# ---------- game actions ----------
@app.post("/api/new-game")
@locked
def new_game():
    global game
    data = request.get_json(silent=True) or {}
    draw_count = data.get("drawCount", game.draw_count)
    if draw_count not in (1, 3):
        draw_count = game.draw_count
    seed = data.get("seed")
    if data.get("restart"):
        seed = game.seed                       # replay the same deal
    elif not (is_int(seed) and seed >= 1):
        seed = None                            # random deal
    if game.moves > 0:                         # abandoned or stuck game counts as played
        stats.record_game(game)
        save_stats(stats)
    game = Game(draw_count, seed)
    return reply(True, "Deal #" + str(game.seed))


@app.post("/api/draw")
@locked
def draw():
    b = blocked()
    if b:
        return b
    ok = game.draw()
    return reply(ok, "" if ok else "Nothing to draw.")


@app.post("/api/move")
@locked
def move():
    b = blocked()
    if b:
        return b
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return bad_request("Send a JSON body.")
    ok, message = do_move(data.get("from"), data.get("to"))
    if ok:
        end_if_won()
    return reply(ok, "" if ok else message)


@app.post("/api/auto-move")
@locked
def auto_move():
    b = blocked()
    if b:
        return b
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("from"), dict):
        return bad_request("Send a JSON body.")
    src = data["from"]
    if src.get("type") == "waste":
        ok = game.auto_move_waste()
    elif src.get("type") == "tableau":
        i, k = src.get("index"), src.get("cardIndex")
        if not valid_pile(i):
            return reply(False, "Bad source pile.")
        pile = game.tableau.piles[i]
        if not is_int(k) or k < 0 or k >= pile.size:
            return reply(False, "Bad card index.")
        ok = game.auto_move_tableau(i, k)
    else:
        return reply(False, "Bad source.")
    if ok:
        end_if_won()
    return reply(ok, "" if ok else "No legal move for that card.")


@app.post("/api/auto-complete")
@locked
def auto_complete():
    b = blocked()
    if b:
        return b
    n = game.auto_complete()
    if n > 0:
        end_if_won()
    return reply(n > 0, "" if n > 0 else "Auto-complete isn't available yet.")


@app.post("/api/undo")
@locked
def undo():
    b = blocked()
    if b:
        return b
    ok = game.undo()
    return reply(ok, "" if ok else "Nothing to undo.")


@app.post("/api/redo")
@locked
def redo():
    b = blocked()
    if b:
        return b
    ok = game.redo()
    return reply(ok, "" if ok else "Nothing to redo.")


@app.post("/api/tick")
@locked
def tick():
    data = request.get_json(silent=True) or {}
    seconds = data.get("seconds", 1)
    if not is_int(seconds) or seconds < 1:
        seconds = 1
    for _ in range(min(seconds, 60)):
        game.tick()
    return jsonify({"elapsed": game.elapsed})


if __name__ == "__main__":
    app.run(port=5000, debug=True, use_reloader=False)