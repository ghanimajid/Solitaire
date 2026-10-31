import unittest
from src.deck import Deck
from src.hashmap import HashMap

class TestDeck(unittest.TestCase):
    def test_has_52_unique_cards(self):
        deck = Deck()
        self.assertEqual(len(deck), 52)
        seen = HashMap()
        for i in range(52):
            seen.put(deck.cards.get(i).key, True)
        self.assertEqual(seen.size, 52)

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