import unittest
from src.card import Card
from src.game import Game
from src.tableau import Tableau

def c(suit, rank, up=True):
    return Card(suit, rank, up)

def stock_keys(g):
    keys, cur = [], g.stock.front
    while cur:
        keys.append(cur.data.key)
        cur = cur.next
    return keys

class TestUndo(unittest.TestCase):
    def test_undo_empty(self):
        self.assertFalse(Game().undo())

    def test_undo_draw(self):
        g = Game(3)
        before = stock_keys(g)
        g.draw()
        self.assertTrue(g.undo())
        self.assertEqual(stock_keys(g), before)
        self.assertEqual(g.waste.size(), 0)
        self.assertEqual(g.moves, 0)

    def test_undo_recycle(self):
        g = Game(1)
        for _ in range(24):
            g.draw()
        g.draw()                                   # recycle
        g.undo()
        self.assertTrue(g.stock.is_empty())
        self.assertEqual(g.waste.size(), 24)
        self.assertTrue(g.waste.peek().face_up)

    def test_undo_tableau_move_unflips(self):
        g = Game()
        g.tableau = Tableau()
        hidden = c("Clubs", 5, False)
        g.tableau.piles[0].append(hidden)
        g.tableau.piles[0].append(c("Hearts", 6))
        g.tableau.piles[1].append(c("Spades", 7))
        g.tableau_to_tableau(0, 1)
        self.assertTrue(hidden.face_up)
        g.undo()
        self.assertFalse(hidden.face_up)
        self.assertEqual(g.tableau.piles[0].size, 2)
        self.assertEqual(g.tableau.piles[1].size, 1)

    def test_undo_foundation_move(self):
        g = Game()
        g.tableau = Tableau()
        g.tableau.piles[0].append(c("Hearts", 1))
        g.tableau_to_foundation(0)
        g.undo()
        self.assertEqual(g.foundation.piles.get("Hearts").size(), 0)
        self.assertEqual(g.tableau.piles[0].size, 1)

    def test_redo_and_new_move_clears_redo(self):
        g = Game(1)
        g.draw()
        g.undo()
        self.assertTrue(g.redo())
        self.assertEqual(g.waste.size(), 1)
        g.undo()
        g.draw()                                   # new move clears redo
        self.assertFalse(g.redo())

if __name__ == "__main__":
    unittest.main()