import unittest
from src.card import Card
from src.card_queue import CardQueue
from src.game import Game
from src.hint import is_dead, is_stuck, state_key
from src.tableau import Tableau

def c(suit, rank, up=True):
    return Card(suit, rank, up)

def blank_game():
    g = Game()
    g.tableau = Tableau()
    g.stock = CardQueue()
    return g

class TestDead(unittest.TestCase):
    def test_pointless_shuffling_is_dead(self):
        g = blank_game()
        g.tableau.piles[1].append(c("Spades", 7))
        g.tableau.piles[1].append(c("Hearts", 6))
        g.tableau.piles[2].append(c("Clubs", 7))
        self.assertFalse(is_stuck(g))        # a legal move exists...
        self.assertTrue(is_dead(g))          # ...but it leads nowhere

    def test_ace_reachable_by_drawing_is_not_dead(self):
        g = blank_game()
        g.stock.enqueue(c("Spades", 13, False))
        g.stock.enqueue(c("Hearts", 1, False))
        self.assertFalse(is_dead(g))

    def test_flip_available_is_not_dead(self):
        g = blank_game()
        g.tableau.piles[0].append(c("Clubs", 5, False))
        g.tableau.piles[0].append(c("Hearts", 6))
        g.tableau.piles[1].append(c("Spades", 7))
        self.assertFalse(is_dead(g))

    def test_does_not_change_game(self):
        g = Game(1, 3)
        before = state_key(g)
        is_dead(g)
        self.assertEqual(state_key(g), before)

if __name__ == "__main__":
    unittest.main()