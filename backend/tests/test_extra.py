import unittest
from src.card import Card
from src.card_queue import CardQueue
from src.deck import Deck
from src.game import Game
from src.hashmap import HashMap
from src.hint import state_key
from src.stats import Stats
from src.tableau import Tableau

def c(suit, rank, up=True):
    return Card(suit, rank, up)


class TestSeed(unittest.TestCase):
    def test_seeded_shuffle_keeps_52_unique(self):
        d = Deck()
        d.shuffle(99)
        seen = HashMap()
        for i in range(52):
            seen.put(d.cards.get(i).key, True)
        self.assertEqual(seen.size, 52)

    def test_same_seed_same_deal(self):
        self.assertEqual(state_key(Game(1, 42)), state_key(Game(1, 42)))

    def test_different_seed_different_deal(self):
        self.assertNotEqual(state_key(Game(1, 42)), state_key(Game(1, 43)))

    def test_restart_same_deal(self):
        g = Game(1, 7)
        before = state_key(g)
        g.draw()
        g.new_game(g.seed)
        self.assertEqual(g.seed, 7)
        self.assertEqual(state_key(g), before)

    def test_random_seed_assigned(self):
        self.assertIsNotNone(Game().seed)


def near_end():
    g = Game()
    g.tableau = Tableau()
    g.stock = CardQueue()
    for suit in ("Clubs", "Diamonds"):
        for r in range(1, 14):
            g.foundation.add(c(suit, r))
    for suit in ("Hearts", "Spades"):
        for r in range(1, 12):
            g.foundation.add(c(suit, r))
    g.tableau.piles[0].append(c("Spades", 13))
    g.tableau.piles[0].append(c("Hearts", 12))
    g.tableau.piles[1].append(c("Hearts", 13))
    g.tableau.piles[1].append(c("Spades", 12))
    return g


class TestAutoComplete(unittest.TestCase):
    def test_auto_complete_wins(self):
        g = near_end()
        self.assertTrue(g.can_auto_complete())
        self.assertEqual(g.auto_complete(), 4)
        self.assertTrue(g.is_won())

    def test_not_available_with_face_down(self):
        g = near_end()
        g.tableau.piles[0].head.data.face_up = False
        self.assertFalse(g.can_auto_complete())
        self.assertEqual(g.auto_complete(), 0)

    def test_not_available_with_stock(self):
        g = near_end()
        g.stock.enqueue(c("Clubs", 5, False))
        self.assertFalse(g.can_auto_complete())

    def test_each_auto_move_can_be_undone(self):
        g = near_end()
        g.auto_complete()
        g.undo()
        self.assertFalse(g.is_won())
        self.assertEqual(g.foundation.piles.get("Hearts").size(), 12)
        self.assertEqual(g.tableau.piles[1].size, 1)


def won_game(elapsed, draw=1, moves=100):
    g = Game(draw)
    for suit in Card.SUITS:
        for r in range(1, 14):
            g.foundation.add(c(suit, r))
    g.score = 500
    g.elapsed = elapsed
    g.moves = moves
    return g


class TestStats(unittest.TestCase):
    def test_record_win(self):
        s = Stats()
        self.assertTrue(s.record_game(won_game(70)))
        self.assertEqual(s.get("played"), 1)
        self.assertEqual(s.get("won"), 1)
        self.assertEqual(s.get("d1:best_score"), 500 + 700000 // 70)
        self.assertEqual(s.get("d1:best_time"), 70)
        self.assertEqual(s.get("d1:fewest_moves"), 100)
        self.assertEqual(s.board.size(), 1)

    def test_loss_and_win_rate(self):
        s = Stats()
        s.record_game(won_game(70))
        s.record_game(Game())                      # unfinished game = loss
        self.assertEqual(s.get("played"), 2)
        self.assertEqual(s.get("won"), 1)
        self.assertEqual(s.win_rate(), 50)
        self.assertEqual(s.board.size(), 1)

    def test_same_game_not_counted_twice(self):
        s = Stats()
        g = won_game(70)
        s.record_game(g)
        self.assertFalse(s.record_game(g))
        self.assertEqual(s.get("played"), 1)

    def test_best_values_keep_the_best(self):
        s = Stats()
        s.record_game(won_game(100, moves=90))
        s.record_game(won_game(60, moves=120))
        self.assertEqual(s.get("d1:best_time"), 60)
        self.assertEqual(s.get("d1:fewest_moves"), 90)
        self.assertEqual(s.get("d1:best_score"), 500 + 700000 // 60)

    def test_leaderboard_sorted(self):
        s = Stats()
        s.record_game(won_game(140))
        s.record_game(won_game(70))
        s.record_game(won_game(20))
        order = [s.board.get(i).elapsed for i in range(3)]
        self.assertEqual(order, [70, 140, 20])

    def test_leaderboard_keeps_top_10(self):
        s = Stats()
        for i in range(12):
            s.record_game(won_game(100 + i))
        self.assertEqual(s.board.size(), 10)
        self.assertEqual(s.board.get(0).elapsed, 100)


if __name__ == "__main__":
    unittest.main()