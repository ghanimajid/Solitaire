import unittest

import api.app as appmod
from src.card import Card
from src.card_queue import CardQueue
from src.game import Game
from src.stats import Stats
from src.tableau import Tableau

appmod.save_stats = lambda s: None          

def c(suit, rank, up=True):
    return Card(suit, rank, up)


class TestApi(unittest.TestCase):
    def setUp(self):
        appmod.stats = Stats()
        appmod.game = Game(1, 5)
        self.c = appmod.app.test_client()

    def test_state_shape(self):
        s = self.c.get("/api/state").get_json()["state"]
        self.assertEqual([len(p) for p in s["tableau"]], [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(s["stock"]["count"], 24)
        self.assertEqual(len(s["foundation"]), 4)
        self.assertFalse(s["won"])
        self.assertFalse(s["canUndo"])
        self.assertEqual(s["seed"], 5)

    def test_draw_and_undo(self):
        r = self.c.post("/api/draw").get_json()
        self.assertTrue(r["success"])
        self.assertEqual(r["state"]["waste"]["count"], 1)
        self.assertTrue(r["state"]["canUndo"])
        r = self.c.post("/api/undo").get_json()
        self.assertEqual(r["state"]["waste"]["count"], 0)
        self.assertTrue(r["state"]["canRedo"])

    def test_same_seed_same_deal(self):
        a = self.c.post("/api/new-game", json={"seed": 42}).get_json()["state"]["tableau"]
        b = self.c.post("/api/new-game", json={"seed": 42}).get_json()["state"]["tableau"]
        self.assertEqual(a, b)

    def test_missing_body_is_400(self):
        self.assertEqual(self.c.post("/api/move").status_code, 400)

    def test_invalid_move_rejected(self):
        body = {"from": {"type": "tableau", "index": 99, "cardIndex": 0},
                "to": {"type": "tableau", "index": 1}}
        r = self.c.post("/api/move", json=body).get_json()
        self.assertFalse(r["success"])

    def test_valid_move(self):
        g = appmod.game
        g.tableau = Tableau()
        g.tableau.piles[0].append(c("Hearts", 6))
        g.tableau.piles[1].append(c("Spades", 7))
        body = {"from": {"type": "tableau", "index": 0, "cardIndex": 0},
                "to": {"type": "tableau", "index": 1}}
        r = self.c.post("/api/move", json=body).get_json()
        self.assertTrue(r["success"])
        self.assertEqual(len(r["state"]["tableau"][1]), 2)
        self.assertEqual(len(r["state"]["tableau"][0]), 0)

    def test_hint(self):
        g = appmod.game
        g.tableau = Tableau()
        g.stock = CardQueue()
        g.tableau.piles[0].append(c("Hearts", 1))
        r = self.c.get("/api/hint").get_json()
        self.assertTrue(r["success"])
        self.assertEqual(r["hint"]["kind"], "t2f")
        self.assertEqual(r["hint"]["to"]["suit"], "Hearts")

    def test_win_is_recorded_and_locks_game(self):
        g = appmod.game
        for suit in Card.SUITS:
            for rank in range(1, 14):
                if not (suit == "Hearts" and rank == 13):
                    g.foundation.add(c(suit, rank))
        g.waste.push(c("Hearts", 13))
        r = self.c.post("/api/auto-move", json={"from": {"type": "waste"}}).get_json()
        self.assertTrue(r["success"])
        self.assertTrue(r["state"]["won"])
        self.assertEqual(appmod.stats.get("won"), 1)
        self.assertEqual(appmod.stats.get("played"), 1)
        self.assertFalse(self.c.post("/api/draw").get_json()["success"])

    def test_new_game_counts_abandoned_game(self):
        self.c.post("/api/draw")
        self.c.post("/api/new-game", json={"seed": 9})
        self.assertEqual(appmod.stats.get("played"), 1)
        self.assertEqual(appmod.stats.get("won"), 0)
        self.assertEqual(appmod.game.seed, 9)

    def test_stats_endpoint(self):
        s = self.c.get("/api/stats").get_json()
        self.assertEqual(s["played"], 0)
        self.assertEqual(s["leaderboard"], [])
        self.assertIn("draw1", s["modes"])

if __name__ == "__main__":
    unittest.main()