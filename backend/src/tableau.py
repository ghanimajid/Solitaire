from src.linked_list import LinkedList

class Tableau:
    def __init__(self):
        self.piles = [None] * 7
        for i in range(7):
            self.piles[i] = LinkedList()

    def deal(self, deck):
        for i in range(7):
            pile = self.piles[i]
            for _ in range(i + 1):
                pile.append(deck.draw())
            pile.peek().face_up = True

    @staticmethod
    def can_place(card, target):
        top = target.peek()
        if top is None:
            return card.rank == 13                     # only a King on an empty pile
        return top.face_up and top.color != card.color and top.rank == card.rank + 1

    @staticmethod
    def _flip_top(pile):
        top = pile.peek()
        if top and not top.face_up:
            top.face_up = True

    def move(self, src, dst, count=1):
        s, d = self.piles[src], self.piles[dst]
        if src == dst or count < 1 or count > s.size:
            return False
        first = s.get_at(s.size - count)
        if not first.face_up or not self.can_place(first, d):
            return False
        d.extend(s.split_from(s.size - count))
        self._flip_top(s)
        return True

    def move_to_foundation(self, src, foundation):
        s = self.piles[src]
        top = s.peek()
        if top is None or not foundation.add(top):
            return False
        s.pop()
        self._flip_top(s)
        return True