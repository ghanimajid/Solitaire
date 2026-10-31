from src.card import Card
from src.hint import is_dead, state_key

def card_to_dict(card):
    return {
        "id": card.key,                       # e.g. "12-Spades", unique per card
        "suit": card.suit,
        "rank": card.rank,                    # 1-13
        "label": Card.RANKS[card.rank - 1],   # "A", "2", ... "K"
        "color": card.color,
        "faceUp": card.face_up,
    }


def pile_to_list(pile):                       # bottom card first
    cards = []
    cur = pile.head
    while cur:
        cards.append(card_to_dict(cur.data))
        cur = cur.next
    return cards


def game_to_dict(game):
    tableau = []
    for i in range(7):
        tableau.append(pile_to_list(game.tableau.piles[i]))

    foundation = []
    for suit in Card.SUITS:
        pile = game.foundation.piles.get(suit)
        top = pile.peek()
        foundation.append({
            "suit": suit,
            "count": pile.size(),
            "top": card_to_dict(top) if top else None,
        })

    n = game.waste.size()
    show = 3 if game.draw_count == 3 else 1
    visible = []
    for i in range(max(0, n - show), n):
        visible.append(card_to_dict(game.waste.get_at(i)))

    won = game.is_won()
    return {
        "tableau": tableau,
        "foundation": foundation,
        "stock": {"count": game.stock.size,
                  "canRecycle": game.stock.size == 0 and n > 0},
        "waste": {"count": n, "visible": visible},     # last visible card is playable
        "score": game.score,
        "finalScore": game.final_score(),
        "moves": game.moves,
        "elapsed": game.elapsed,
        "seed": game.seed,
        "drawCount": game.draw_count,
        "won": won,
        "stuck": _is_dead_cached(game),
        "canUndo": game.history.undo_stack.size() > 0,
        "canRedo": game.history.redo_stack.size() > 0,
        "canAutoComplete": game.can_auto_complete(),
    }


def hint_to_dict(game, m):
    k = m.kind
    out = {"kind": k, "description": m.describe(), "from": None, "to": None}
    if k == "t2t":
        pile = game.tableau.piles[m.src]
        out["from"] = {"type": "tableau", "index": m.src, "cardIndex": pile.size - m.count}
        out["to"] = {"type": "tableau", "index": m.dst}
    elif k == "t2f":
        pile = game.tableau.piles[m.src]
        out["from"] = {"type": "tableau", "index": m.src, "cardIndex": pile.size - 1}
        out["to"] = {"type": "foundation", "suit": pile.peek().suit}
    elif k == "w2t":
        out["from"] = {"type": "waste"}
        out["to"] = {"type": "tableau", "index": m.dst}
    elif k == "w2f":
        out["from"] = {"type": "waste"}
        out["to"] = {"type": "foundation", "suit": game.waste.peek().suit}
    else:                                      # draw or recycle
        out["from"] = {"type": "stock"}
        out["to"] = {"type": "waste"}
    return out


def stats_to_dict(stats):
    played = stats.get("played")
    won = stats.get("won")
    modes = {}
    for d in (1, 3):
        p = "d" + str(d) + ":"
        modes["draw" + str(d)] = {
            "bestScore": stats.get(p + "best_score"),
            "bestTime": stats.get(p + "best_time"),        # 0 = no record yet
            "fewestMoves": stats.get(p + "fewest_moves"),  # 0 = no record yet
        }
    board = []
    for i in range(stats.board.size()):
        e = stats.board.get(i)
        board.append({"score": e.score, "elapsed": e.elapsed, "moves": e.moves,
                      "seed": e.seed, "drawCount": e.draw_count})
    return {
        "played": played,
        "won": won,
        "winRate": stats.win_rate(),
        "avgWinTime": stats.get("total_win_time") // won if won else 0,
        "modes": modes,
        "leaderboard": board,
    }


_cache = {"key": None, "dead": False}
def _is_dead_cached(game):               # don't re-search an unchanged board
    key = state_key(game)
    if key != _cache["key"]:
        _cache["key"] = key
        _cache["dead"] = is_dead(game)
    return _cache["dead"]