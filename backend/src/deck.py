import random
from src.card import Card
from src.array_list import ArrayList

class Deck:
    def __init__(self):
        self.cards = ArrayList()
        self.seed = None
        for s in range(4):
            for r in range(1, 14):
                self.cards.append(Card(Card.SUITS[s], r))

    def shuffle(self, seed=None):
        if seed is None:
            seed = random.randint(1, 999999)     
        self.seed = seed
        rng = random.Random(seed)
        for i in range(len(self.cards) - 1, 0, -1):
            j = rng.randint(0, i)
            tmp = self.cards.get(i)
            self.cards.set(i, self.cards.get(j))
            self.cards.set(j, tmp)
        return seed

    def draw(self):
        return self.cards.pop()

    def __len__(self):
        return len(self.cards)