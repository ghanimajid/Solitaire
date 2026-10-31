from src.tableau import Tableau
from src.array_list import ArrayList


class Move:
    def __init__(self, kind, src=0, dst=0, count=1, priority=0, suit=None):
        self.kind = kind
        self.src = src
        self.dst = dst
        self.count = count
        self.priority = priority
        self.suit = suit   

    def describe(self):
        if self.kind == "f2t":
            return "Move the " + self.suit + " foundation card to pile " + str(self.dst + 1)
        if self.kind == "draw":
            return "Draw from the stock"
        if self.kind == "recycle":
            return "Recycle the waste pile into the stock"
        if self.kind == "w2f":
            return "Move the waste card to the foundation"
        if self.kind == "w2t":
            return "Move the waste card to pile " + str(self.dst + 1)
        if self.kind == "t2f":
            return "Move the top card of pile " + str(self.src + 1) + " to the foundation"
        return ("Move " + str(self.count) + " card(s) from pile " +
                str(self.src + 1) + " to pile " + str(self.dst + 1))


def first_face_up(pile):
    idx = 0
    cur = pile.head
    while cur:
        if cur.data.face_up:
            return idx
        cur = cur.next
        idx += 1
    return -1


def sort_by_priority(moves):                
    for i in range(1, len(moves)):
        key = moves.get(i)
        j = i - 1
        while j >= 0 and moves.get(j).priority < key.priority:
            moves.set(j + 1, moves.get(j))
            j -= 1
        moves.set(j + 1, key)


def generate_moves(game, include_draw=True):
    moves = ArrayList()

    waste_top = game.waste.peek()
    if waste_top is not None:
        if game.foundation.can_add(waste_top):
            moves.append(Move("w2f", priority=95))
        for d in range(7):
            if Tableau.can_place(waste_top, game.tableau.piles[d]):
                moves.append(Move("w2t", dst=d, priority=55))

    for s in range(7):
        pile = game.tableau.piles[s]
        if pile.size == 0:
            continue
        top = pile.peek()
        if top.face_up and game.foundation.can_add(top):
            moves.append(Move("t2f", src=s, priority=90))

        start = first_face_up(pile)
        if start == -1:
            continue
        for idx in range(start, pile.size):
            card = pile.get_at(idx)
            count = pile.size - idx
            flips = idx == start and start > 0
            for d in range(7):
                if d == s:
                    continue
                target = game.tableau.piles[d]
                if not Tableau.can_place(card, target):
                    continue
                if idx == 0 and target.size == 0:
                    continue                
                if flips:
                    p = 70
                elif target.size == 0:
                    p = 60                   
                else:
                    p = 40
                moves.append(Move("t2t", src=s, dst=d, count=count, priority=p))

    if include_draw:
        if game.stock.size > 0:
            moves.append(Move("draw", priority=20))
        elif game.waste.size() > 0:
            moves.append(Move("recycle", priority=15))

    sort_by_priority(moves)
    return moves