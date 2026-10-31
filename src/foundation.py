from src.card import Card
from src.stack import Stack
from src.hashmap import HashMap

class Foundation:
    def __init__(self):
        self.piles = HashMap()                       # suit -> Stack
        for suit in Card.SUITS:
            self.piles.put(suit, Stack())

    def can_add(self, card):
        top = self.piles.get(card.suit).peek()
        return card.rank == 1 if top is None else card.rank == top.rank + 1

    def add(self, card):
        if not self.can_add(card):
            return False
        self.piles.get(card.suit).push(card)
        return True

    def is_complete(self):
        for suit in Card.SUITS:
            if self.piles.get(suit).size() != 13:
                return False
        return True