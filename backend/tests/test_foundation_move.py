import unittest
from src.card import Card
from src.game import Game
from src.tableau import Tableau

def c(suit, rank, up=True):
    return Card(suit, rank, up)

def setup():
    g = Game()
    g.tableau = Tableau()
    for r in range(1, 6):
        g.foundation.add(c("Hearts", r))          # foundation top is 5 of Hearts
    return g

class TestFoundationToTableau(unittest.TestCase):
    def test_move_score_undo_redo(self):
        g = setup()
        g.tableau.piles[0].append(c("Spades", 6))
        g.score = 50
        self.assertTrue(g.foundation_to_tableau("Hearts", 0))
        self.assertEqual(g.score, 35)
        self.assertEqual(g.foundation.piles.get("Hearts").size(), 4)
        self.assertEqual(g.tableau.piles[0].size, 2)
        g.undo()
        self.assertEqual(g.score, 50)
        self.assertEqual(g.foundation.piles.get("Hearts").size(), 5)
        self.assertEqual(g.tableau.piles[0].size, 1)
        g.redo()
        self.assertEqual(g.score, 35)
        self.assertEqual(g.tableau.piles[0].size, 2)

    def test_same_color_rejected(self):
        g = setup()
        g.tableau.piles[0].append(c("Diamonds", 6))
        self.assertFalse(g.foundation_to_tableau("Hearts", 0))

    def test_empty_foundation_rejected(self):
        g = setup()
        g.tableau.piles[0].append(c("Spades", 6))
        self.assertFalse(g.foundation_to_tableau("Clubs", 0))

    def test_score_never_negative(self):
        g = setup()
        g.tableau.piles[0].append(c("Spades", 6))
        g.foundation_to_tableau("Hearts", 0)
        self.assertEqual(g.score, 0)
        g.undo()
        self.assertEqual(g.score, 0)

if __name__ == "__main__":
    unittest.main()