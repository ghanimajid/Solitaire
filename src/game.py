from src.card import Card
from src.deck import Deck
from src.tableau import Tableau
from src.foundation import Foundation
from src.card_queue import CardQueue
from src.stack import Stack
from src.hashmap import HashMap
from src.history import History, MoveRecord
from src.moves import Move

PTS_WASTE_TO_TABLEAU = 5
PTS_TO_FOUNDATION = 10
PTS_FLIP = 5
PTS_RECYCLE_DRAW1 = -100
PTS_RECYCLE_DRAW3 = -20
PTS_FOUNDATION_TO_TABLEAU = -15

class Location:
    def __init__(self, where, index):
        self.where = where          
        self.index = index


class Game:
    def __init__(self, draw_count=1, seed=None):
        self.draw_count = draw_count
        self.new_game(seed)

    def new_game(self, seed=None):
        self.tableau = Tableau()
        self.foundation = Foundation()
        self.stock = CardQueue()
        self.waste = Stack()
        self.positions = HashMap()
        self.history = History()
        self._replaying = False
        self.moves = 0
        self.score = 0
        self.elapsed = 0
        self.recorded = False
        deck = Deck()
        self.seed = deck.shuffle(seed)
        self.tableau.deal(deck)
        while len(deck) > 0:
            card = deck.draw()
            self.stock.enqueue(card)
            self._track(card, "stock", 0)
        for i in range(7):
            self._sync_tableau(i)

    def _track(self, card, where, index):
        if self.positions is None:         
            return
        self.positions.put(card.key, Location(where, index))

    def _sync_tableau(self, i):
        if self.positions is None:
            return
        cur = self.tableau.piles[i].head
        while cur:
            self._track(cur.data, "tableau", i)
            cur = cur.next

    def _log(self, rec):
        if not self._replaying:
            self.history.record(rec)

    def _add_score(self, pts):
        new = self.score + pts
        if new < 0:
            new = 0
        applied = new - self.score
        self.score = new
        return applied                       

    def _will_flip(self, pile_idx, count):
        pile = self.tableau.piles[pile_idx]
        if count < 1 or pile.size <= count:
            return False
        return not pile.get_at(pile.size - count - 1).face_up

    def draw(self):
        if self.stock.is_empty():
            return self._recycle()
        n = 0
        for _ in range(self.draw_count):
            card = self.stock.dequeue()
            if card is None:
                break
            card.face_up = True
            self.waste.push(card)
            self._track(card, "waste", 0)
            n += 1
        self.moves += 1
        self._log(MoveRecord("draw", count=n))
        return True

    def _recycle(self):
        if self.waste.is_empty():
            return False
        temp = Stack()
        while not self.waste.is_empty():
            temp.push(self.waste.pop())
        n = 0
        while not temp.is_empty():
            card = temp.pop()
            card.face_up = False
            self.stock.enqueue(card)
            self._track(card, "stock", 0)
            n += 1
        pts = PTS_RECYCLE_DRAW1 if self.draw_count == 1 else PTS_RECYCLE_DRAW3
        applied = self._add_score(pts)
        self.moves += 1
        self._log(MoveRecord("recycle", count=n, points=applied))
        return True

    def tableau_to_tableau(self, src, dst, count=1):
        flipped = self._will_flip(src, count)
        if not self.tableau.move(src, dst, count):
            return False
        self._sync_tableau(src)
        self._sync_tableau(dst)
        pts = self._add_score(PTS_FLIP if flipped else 0)
        self.moves += 1
        self._log(MoveRecord("t2t", src, dst, count, flipped, points=pts))
        return True

    def tableau_to_foundation(self, src):
        card = self.tableau.piles[src].peek()
        flipped = self._will_flip(src, 1)
        if not self.tableau.move_to_foundation(src, self.foundation):
            return False
        self._track(card, "foundation", card.suit)
        pts = self._add_score(PTS_TO_FOUNDATION + (PTS_FLIP if flipped else 0))
        self.moves += 1
        self._log(MoveRecord("t2f", src=src, flipped=flipped, card=card, points=pts))
        return True

    def waste_to_tableau(self, dst):
        card = self.waste.peek()
        if card is None or not Tableau.can_place(card, self.tableau.piles[dst]):
            return False
        self.waste.pop()
        self.tableau.piles[dst].append(card)
        self._track(card, "tableau", dst)
        pts = self._add_score(PTS_WASTE_TO_TABLEAU)
        self.moves += 1
        self._log(MoveRecord("w2t", dst=dst, card=card, points=pts))
        return True

    def waste_to_foundation(self):
        card = self.waste.peek()
        if card is None or not self.foundation.add(card):
            return False
        self.waste.pop()
        self._track(card, "foundation", card.suit)
        pts = self._add_score(PTS_TO_FOUNDATION)
        self.moves += 1
        self._log(MoveRecord("w2f", card=card, points=pts))
        return True

    def foundation_to_tableau(self, suit, dst):
        pile = self.foundation.piles.get(suit)
        card = pile.peek()
        if card is None or not Tableau.can_place(card, self.tableau.piles[dst]):
            return False
        pile.pop()
        self.tableau.piles[dst].append(card)
        self._track(card, "tableau", dst)
        pts = self._add_score(PTS_FOUNDATION_TO_TABLEAU)
        self.moves += 1
        self._log(MoveRecord("f2t", dst=dst, card=card, points=pts))
        return True
    
    def apply(self, m):                      
        k = m.kind
        if k == "draw" or k == "recycle":
            return self.draw()
        if k == "t2t":
            return self.tableau_to_tableau(m.src, m.dst, m.count)
        if k == "t2f":
            return self.tableau_to_foundation(m.src)
        if k == "w2t":
            return self.waste_to_tableau(m.dst)
        if k == "w2f":
            return self.waste_to_foundation()
        if k == "f2t":
            return self.foundation_to_tableau(m.suit, m.dst)
        return False

    def auto_move_waste(self):
        if self.waste_to_foundation():
            return True
        for d in range(7):
            if self.waste_to_tableau(d):
                return True
        return False

    def auto_move_tableau(self, src, card_index=None):
        pile = self.tableau.piles[src]
        if pile.size == 0:
            return False
        if card_index is None:
            card_index = pile.size - 1
        count = pile.size - card_index
        if count == 1 and self.tableau_to_foundation(src):
            return True
        for d in range(7):
            if d == src:
                continue
            if card_index == 0 and self.tableau.piles[d].size == 0:
                continue                     
            if self.tableau_to_tableau(src, d, count):
                return True
        return False

    def is_won(self):
        return self.foundation.is_complete()

    def tick(self):                         
        if not self.is_won():
            self.elapsed += 1

    def final_score(self):
        if not self.is_won():
            return self.score
        bonus = 0
        if self.elapsed > 30:
            bonus = 700000 // self.elapsed
        return self.score + bonus

    def copy(self):                          
        g = Game.__new__(Game)
        g.draw_count = self.draw_count
        g.positions = None
        g.history = History()
        g._replaying = True
        g.moves = self.moves
        g.score = self.score
        g.elapsed = self.elapsed
        g.seed = self.seed
        g.recorded = True
        g.tableau = Tableau()
        for i in range(7):
            cur = self.tableau.piles[i].head
            while cur:
                g.tableau.piles[i].append(cur.data.copy())
                cur = cur.next

        g.foundation = Foundation()
        for suit in Card.SUITS:
            src = self.foundation.piles.get(suit)
            dst = g.foundation.piles.get(suit)
            for i in range(src.size()):
                dst.push(src.get_at(i).copy())

        g.stock = CardQueue()
        cur = self.stock.front
        while cur:
            g.stock.enqueue(cur.data.copy())
            cur = cur.next

        g.waste = Stack()
        for i in range(self.waste.size()):
            g.waste.push(self.waste.get_at(i).copy())
        return g

    def can_auto_complete(self):
        if self.is_won() or self.stock.size > 0 or self.waste.size() > 0:
            return False
        for i in range(7):
            cur = self.tableau.piles[i].head
            while cur:
                if not cur.data.face_up:
                    return False
                cur = cur.next
        return True

    def auto_complete(self):
        if not self.can_auto_complete():
            return 0
        n = 0
        while not self.is_won():
            progressed = False
            for i in range(7):
                if self.tableau_to_foundation(i):
                    n += 1
                    progressed = True
            if not progressed:
                break
        return n
    def undo(self):
        rec = self.history.undo_stack.pop()
        if rec is None:
            return False
        k = rec.kind
        if k == "draw":
            for _ in range(rec.count):
                card = self.waste.pop()
                card.face_up = False
                self.stock.push_front(card)
                self._track(card, "stock", 0)
        elif k == "recycle":
            for _ in range(rec.count):
                card = self.stock.dequeue()
                card.face_up = True
                self.waste.push(card)
                self._track(card, "waste", 0)
        elif k == "t2t":
            dst_pile = self.tableau.piles[rec.dst]
            src_pile = self.tableau.piles[rec.src]
            run = dst_pile.split_from(dst_pile.size - rec.count)
            if rec.flipped:
                src_pile.peek().face_up = False
            src_pile.extend(run)
            self._sync_tableau(rec.src)
            self._sync_tableau(rec.dst)
        elif k == "t2f":
            self.foundation.piles.get(rec.card.suit).pop()
            src_pile = self.tableau.piles[rec.src]
            if rec.flipped:
                src_pile.peek().face_up = False
            src_pile.append(rec.card)
            self._track(rec.card, "tableau", rec.src)
        elif k == "w2t":
            self.tableau.piles[rec.dst].pop()
            self.waste.push(rec.card)
            self._track(rec.card, "waste", 0)
        elif k == "w2f":
            self.foundation.piles.get(rec.card.suit).pop()
            self.waste.push(rec.card)
            self._track(rec.card, "waste", 0)
        elif k == "f2t":
            self.tableau.piles[rec.dst].pop()
            self.foundation.piles.get(rec.card.suit).push(rec.card)
            self._track(rec.card, "foundation", rec.card.suit)
        self.moves -= 1
        self.score -= rec.points
        self.history.redo_stack.push(rec)
        return True

    def redo(self):
        rec = self.history.redo_stack.pop()
        if rec is None:
            return False
        self._replaying = True               
        suit = rec.card.suit if rec.card else None
        self.apply(Move(rec.kind, rec.src, rec.dst, rec.count, suit=suit))
        self._replaying = False
        self.history.undo_stack.push(rec)
        return True