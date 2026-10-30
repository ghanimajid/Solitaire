import random
from src.card import Card

class Deck:
    def __init__(self):
        self.cards = [Card(s, r) for s in Card.SUITS for r in range(1, 14)]

    def shuffle(self):
        random.shuffle(self.cards)

    def draw(self):
        return self.cards.pop() if self.cards else None

    def __len__(self):
        return len(self.cards)