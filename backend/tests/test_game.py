import unittest
from src.card import Card
from src.game import Game

def stock_keys(g):
    keys, cur = [], g.stock.front
    while cur:
        keys.append(cur.data.key)
        cur = cur.next
    return keys

class TestGame(unittest.TestCase):
    def test_new_game(self):
        g = Game()
        self.assertEqual(g.stock.size, 24)
        self.assertEqual([p.size for p in g.tableau.piles], [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(g.positions.size, 52)

    def test_draw_one_and_three(self):
        g1 = Game(1); g1.draw()
        self.assertEqual((g1.waste.size(), g1.stock.size), (1, 23))
        g3 = Game(3); g3.draw()
        self.assertEqual((g3.waste.size(), g3.stock.size), (3, 21))
        self.assertTrue(g3.waste.peek().face_up)

    def test_recycle_keeps_order(self):
        g = Game(1)
        original = stock_keys(g)
        for _ in range(24):
            g.draw()
        self.assertTrue(g.stock.is_empty())
        g.draw()                                   # recycle
        self.assertEqual(stock_keys(g), original)
        self.assertFalse(g.stock.front.data.face_up)

    def test_waste_to_foundation(self):
        g = Game()
        g.waste.push(Card("Hearts", 1, True))
        self.assertTrue(g.waste_to_foundation())
        loc = g.positions.get("1-Hearts")
        self.assertEqual((loc.where, loc.index), ("foundation", "Hearts"))

    def test_win(self):
        g = Game()
        self.assertFalse(g.is_won())
        for suit in Card.SUITS:
            for rank in range(1, 14):
                g.foundation.add(Card(suit, rank, True))
        self.assertTrue(g.is_won())

if __name__ == "__main__":
    unittest.main()