from src.deck import Deck
from src.tableau import Tableau
from src.foundation import Foundation
from src.card_queue import CardQueue
from src.stack import Stack
from src.hashmap import HashMap

class Location:
    def __init__(self, where, index):
        self.where = where          # stock,waste,tableau,foundation
        self.index = index          # pile number, or suit for foundation

class Game:
    def __init__(self, draw_count=1):
        self.draw_count = draw_count
        self.new_game()

    def new_game(self):
        self.tableau = Tableau()
        self.foundation = Foundation()
        self.stock = CardQueue()
        self.waste = Stack()
        self.positions = HashMap()
        self.moves = 0

        deck = Deck()
        deck.shuffle()
        self.tableau.deal(deck)
        while len(deck) > 0:
            card = deck.draw()
            self.stock.enqueue(card)
            self._track(card, "stock", 0)
        for i in range(7):
            self._sync_tableau(i)

    def _track(self, card, where, index):
        self.positions.put(card.key, Location(where, index))

    def _sync_tableau(self, i):
        cur = self.tableau.piles[i].head
        while cur:
            self._track(cur.data, "tableau", i)
            cur = cur.next

    def draw(self):
        if self.stock.is_empty():
            return self._recycle()
        for _ in range(self.draw_count):
            card = self.stock.dequeue()
            if card is None:
                break
            card.face_up = True
            self.waste.push(card)
            self._track(card, "waste", 0)
        self.moves += 1
        return True

    def _recycle(self):
        if self.waste.is_empty():
            return False
        temp = Stack()
        while not self.waste.is_empty():
            temp.push(self.waste.pop())
        while not temp.is_empty():
            card = temp.pop()
            card.face_up = False
            self.stock.enqueue(card)
            self._track(card, "stock", 0)
        self.moves += 1
        return True

    def tableau_to_tableau(self, src, dst, count=1):
        if not self.tableau.move(src, dst, count):
            return False
        self._sync_tableau(src)
        self._sync_tableau(dst)
        self.moves += 1
        return True

    def tableau_to_foundation(self, src):
        card = self.tableau.piles[src].peek()
        if not self.tableau.move_to_foundation(src, self.foundation):
            return False
        self._track(card, "foundation", card.suit)
        self.moves += 1
        return True

    def waste_to_tableau(self, dst):
        card = self.waste.peek()
        if card is None or not Tableau.can_place(card, self.tableau.piles[dst]):
            return False
        self.waste.pop()
        self.tableau.piles[dst].append(card)
        self._track(card, "tableau", dst)
        self.moves += 1
        return True

    def waste_to_foundation(self):
        card = self.waste.peek()
        if card is None or not self.foundation.add(card):
            return False
        self.waste.pop()
        self._track(card, "foundation", card.suit)
        self.moves += 1
        return True

    def is_won(self):
        return self.foundation.is_complete()