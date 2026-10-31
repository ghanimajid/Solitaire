import random
from src.card import Card
from src.array_list import ArrayList

class Deck:
    def __init__(self):
        self.cards = ArrayList()
        for s in range(4):
            for r in range(1, 14):
                self.cards.append(Card(Card.SUITS[s], r))

    def shuffle(self):
        for i in range(len(self.cards) - 1, 0, -1):
            j = random.randint(0, i)
            tmp = self.cards.get(i)
            self.cards.set(i, self.cards.get(j))
            self.cards.set(j, tmp)

    def draw(self):
        return self.cards.pop()

    def __len__(self):
        return len(self.cards)