import unittest
from src.card import Card
from src.game import Game
from src.tableau import Tableau

def c(suit, rank, up=True):
    return Card(suit, rank, up)

class TestScoring(unittest.TestCase):
    def test_waste_to_foundation(self):
        g = Game()
        g.waste.push(c("Hearts", 1))
        g.waste_to_foundation()
        self.assertEqual(g.score, 10)
        g.undo()
        self.assertEqual(g.score, 0)
        g.redo()
        self.assertEqual(g.score, 10)

    def test_waste_to_tableau(self):
        g = Game()
        g.tableau = Tableau()
        g.tableau.piles[0].append(c("Spades", 7))
        g.waste.push(c("Hearts", 6))
        self.assertTrue(g.waste_to_tableau(0))
        self.assertEqual(g.score, 5)

    def test_flip_bonus_and_undo(self):
        g = Game()
        g.tableau = Tableau()
        g.tableau.piles[0].append(c("Clubs", 5, False))
        g.tableau.piles[0].append(c("Hearts", 6))
        g.tableau.piles[1].append(c("Spades", 7))
        g.tableau_to_tableau(0, 1)
        self.assertEqual(g.score, 5)
        g.undo()
        self.assertEqual(g.score, 0)

    def test_recycle_penalty_and_undo(self):
        g = Game(1)
        for _ in range(24):
            g.draw()
        g.score = 150
        g.draw()                                  # recycle
        self.assertEqual(g.score, 50)
        g.undo()
        self.assertEqual(g.score, 150)

    def test_score_never_negative(self):
        g = Game(1)
        for _ in range(25):
            g.draw()                              # 24 draws + recycle at score 0
        self.assertEqual(g.score, 0)

    def test_final_score_time_bonus(self):
        g = Game()
        for suit in Card.SUITS:
            for rank in range(1, 14):
                g.foundation.add(c(suit, rank))
        g.score = 500
        g.elapsed = 70
        self.assertEqual(g.final_score(), 500 + 700000 // 70)
        g.elapsed = 20
        self.assertEqual(g.final_score(), 500)

    def test_auto_move_and_tick(self):
        g = Game()
        g.waste.push(c("Spades", 1))
        self.assertTrue(g.auto_move_waste())
        self.assertEqual(g.foundation.piles.get("Spades").size(), 1)
        g.tick()
        g.tick()
        self.assertEqual(g.elapsed, 2)

if __name__ == "__main__":
    unittest.main()