import json
import os

from src.stats import Stats, Entry

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
STATS_FILE = os.path.join(DATA_DIR, "stats.json")

KEYS = [
    "played", "won", "total_win_time",
    "d1:best_score", "d1:best_time", "d1:fewest_moves",
    "d3:best_score", "d3:best_time", "d3:fewest_moves",
]


def load_stats():
    stats = Stats()
    try:
        with open(STATS_FILE, "r") as f:
            data = json.load(f)
        for key in KEYS:
            if key in data.get("values", {}):
                stats.values.put(key, data["values"][key])
        for e in data.get("leaderboard", []):
            stats.board.add(Entry(e["score"], e["elapsed"], e["moves"], e["seed"], e["drawCount"]))
    except (OSError, ValueError, KeyError):
        return Stats()                       # missing or corrupt file: start fresh
    return stats


def save_stats(stats):
    os.makedirs(DATA_DIR, exist_ok=True)
    values = {}
    for key in KEYS:
        values[key] = stats.get(key)
    board = []
    for i in range(stats.board.size()):
        e = stats.board.get(i)
        board.append({"score": e.score, "elapsed": e.elapsed, "moves": e.moves,
                      "seed": e.seed, "drawCount": e.draw_count})
    with open(STATS_FILE, "w") as f:
        json.dump({"values": values, "leaderboard": board}, f, indent=2)