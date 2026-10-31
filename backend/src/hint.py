from src.card import Card
from src.card_queue import CardQueue
from src.hashmap import HashMap
from src.moves import generate_moves

MAX_DEPTH = 4
MAX_NODES = 1500
BRANCH_LIMIT = 20
DEAD_NODE_LIMIT = 4000

class _Node:
    def __init__(self, game, depth, first_move):
        self.game = game
        self.depth = depth
        self.first_move = first_move         # the root move this path started with


def _code(c):
    return Card.RANKS[c.rank - 1] + c.suit[0] + ("u" if c.face_up else "d") + ","


def state_key(g):
    s = ""
    for i in range(7):
        cur = g.tableau.piles[i].head
        while cur:
            s += _code(cur.data)
            cur = cur.next
        s += "|"
    for suit in Card.SUITS:
        s += str(g.foundation.piles.get(suit).size()) + ","
    s += "|"
    for i in range(g.waste.size()):
        s += _code(g.waste.get_at(i))
    s += "|"
    cur = g.stock.front
    while cur:
        s += _code(cur.data)
        cur = cur.next
    return s


def evaluate(g):
    score = 0
    for suit in Card.SUITS:
        score += g.foundation.piles.get(suit).size() * 100
    for i in range(7):
        pile = g.tableau.piles[i]
        if pile.size == 0:
            score += 30
        cur = pile.head
        while cur:
            if not cur.data.face_up:
                score -= 15
            cur = cur.next
    return score


def find_hint(game):
    """BFS over game states. Returns a Move, or None if no move exists."""
    visited = HashMap(2003)
    queue = CardQueue()
    start = game.copy()
    visited.put(state_key(start), True)
    queue.enqueue(_Node(start, 0, None))

    best_move = None
    best_score = evaluate(start)
    created = 0

    while not queue.is_empty() and created < MAX_NODES:
        node = queue.dequeue()
        if node.depth >= MAX_DEPTH:
            continue
        moves = generate_moves(node.game)
        limit = len(moves)
        if limit > BRANCH_LIMIT:
            limit = BRANCH_LIMIT
        for i in range(limit):
            if created >= MAX_NODES:
                break
            m = moves.get(i)
            child = node.game.copy()
            child.apply(m)
            key = state_key(child)
            if visited.get(key) is not None:
                continue
            visited.put(key, True)
            created += 1
            first = m if node.depth == 0 else node.first_move
            score = evaluate(child)
            if score > best_score:           
                best_score = score
                best_move = first
            queue.enqueue(_Node(child, node.depth + 1, first))

    if best_move is not None:
        return best_move

    moves = generate_moves(game)
    if len(moves) == 0:
        return None
    for i in range(len(moves)):
        k = moves.get(i).kind
        if k == "draw" or k == "recycle":
            return moves.get(i)
    return moves.get(0)


def is_stuck(game):
    """True if no progress is possible even after cycling the whole stock."""
    g = game.copy()
    if g.is_won():
        return False
    passes = g.stock.size + g.waste.size() + 2
    for _ in range(passes):
        if len(generate_moves(g, include_draw=False)) > 0:
            return False
        if not g.draw():
            break
    return True

def progress_marks(g):
    """(cards on foundation, face-down cards on tableau)"""
    found = 0
    for suit in Card.SUITS:
        found += g.foundation.piles.get(suit).size()
    down = 0
    for i in range(7):
        cur = g.tableau.piles[i].head
        while cur:
            if not cur.data.face_up:
                down += 1
            cur = cur.next
    return found, down


def is_dead(game):
    """True if no sequence of moves can reach a foundation or flip a card."""
    if game.is_won():
        return False
    start = game.copy()
    f0, d0 = progress_marks(start)
    visited = HashMap(4093)
    visited.put(state_key(start), True)
    queue = CardQueue()
    queue.enqueue(start)
    seen = 1
    while not queue.is_empty():
        g = queue.dequeue()
        moves = generate_moves(g)
        for i in range(len(moves)):
            child = g.copy()
            child.apply(moves.get(i))
            f, d = progress_marks(child)
            if f > f0 or d < d0:
                return False
            key = state_key(child)
            if visited.get(key) is not None:
                continue
            visited.put(key, True)
            seen += 1
            if seen > DEAD_NODE_LIMIT:
                return False             
            queue.enqueue(child)
    return True