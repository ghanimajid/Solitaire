import unittest
from src.card import Card
from src.deck import Deck
from src.tableau import Tableau
from src.foundation import Foundation

def c(suit, rank, up=True):
    return Card(suit, rank, up)

class TestMoves(unittest.TestCase):
    def setUp(self):
        self.t = Tableau()
        self.f = Foundation()

    def test_deal(self):
        deck = Deck(); deck.shuffle()
        self.t.deal(deck)
        self.assertEqual([p.size for p in self.t.piles], [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(len(deck), 24)
        self.assertTrue(all(p.peek().face_up for p in self.t.piles))

    def test_valid_move_flips_card(self):
        self.t.piles[0].append(c("Clubs", 5, False))
        self.t.piles[0].append(c("Hearts", 6))
        self.t.piles[1].append(c("Spades", 7))
        self.assertTrue(self.t.move(0, 1))
        self.assertTrue(self.t.piles[0].peek().face_up)   # 5C flipped

    def test_same_color_rejected(self):
        self.t.piles[0].append(c("Hearts", 6))
        self.t.piles[1].append(c("Diamonds", 7))
        self.assertFalse(self.t.move(0, 1))

    def test_empty_pile_needs_king(self):
        self.t.piles[0].append(c("Spades", 13))
        self.t.piles[2].append(c("Spades", 5))
        self.assertTrue(self.t.move(0, 1))
        self.assertFalse(self.t.move(2, 3))

    def test_multi_card_move(self):
        self.t.piles[0].append(c("Spades", 7))
        self.t.piles[0].append(c("Hearts", 6))
        self.t.piles[1].append(c("Diamonds", 8))
        self.assertTrue(self.t.move(0, 1, 2))
        self.assertEqual(self.t.piles[1].size, 3)
        self.assertEqual(self.t.piles[0].size, 0)

    def test_foundation(self):
        self.t.piles[0].append(c("Hearts", 1))
        self.t.piles[1].append(c("Hearts", 3))
        self.assertTrue(self.t.move_to_foundation(0, self.f))
        self.assertFalse(self.t.move_to_foundation(1, self.f))   # 3 before 2

if __name__ == "__main__":
    unittest.main()