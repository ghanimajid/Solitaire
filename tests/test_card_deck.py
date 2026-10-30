import unittest
from src.deck import Deck

class TestDeck(unittest.TestCase):
    def test_has_52_unique_cards(self):
        deck = Deck()
        self.assertEqual(len(deck), 52)
        self.assertEqual(len({(c.suit, c.rank) for c in deck.cards}), 52)

    def test_shuffle_keeps_cards(self):
        deck = Deck()
        deck.shuffle()
        self.assertEqual(len(deck), 52)

    def test_draw(self):
        deck = Deck()
        deck.draw()
        self.assertEqual(len(deck), 51)

if __name__ == "__main__":
    unittest.main()