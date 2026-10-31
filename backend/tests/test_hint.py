import unittest
from src.card import Card
from src.card_queue import CardQueue
from src.game import Game
from src.tableau import Tableau
from src.hint import find_hint, is_stuck, state_key

def c(suit, rank, up=True):
    return Card(suit, rank, up)

def blank_game():
    g = Game()
    g.tableau = Tableau()
    g.stock = CardQueue()
    return g

class TestHint(unittest.TestCase):
    def test_prefers_foundation(self):
        g = blank_game()
        g.tableau.piles[0].append(c("Hearts", 1))
        m = find_hint(g)
        self.assertEqual((m.kind, m.src), ("t2f", 0))

    def test_looks_ahead_to_draw(self):
        g = blank_game()
        g.stock.enqueue(c("Spades", 13, False))
        g.stock.enqueue(c("Hearts", 1, False))   # ace is two draws away
        self.assertEqual(find_hint(g).kind, "draw")

    def test_no_moves(self):
        g = blank_game()
        self.assertIsNone(find_hint(g))
        self.assertTrue(is_stuck(g))

    def test_not_stuck_with_move(self):
        g = blank_game()
        g.tableau.piles[0].append(c("Hearts", 1))
        self.assertFalse(is_stuck(g))

    def test_hint_does_not_change_game(self):
        g = Game()
        before = state_key(g)
        find_hint(g)
        self.assertEqual(state_key(g), before)

if __name__ == "__main__":
    unittest.main()