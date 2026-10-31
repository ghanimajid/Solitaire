from src.array_list import ArrayList
from src.hashmap import HashMap

MAX_ENTRIES = 10


class Entry:
    def __init__(self, score, elapsed, moves, seed, draw_count):
        self.score = score
        self.elapsed = elapsed
        self.moves = moves
        self.seed = seed
        self.draw_count = draw_count


class Leaderboard:
    def __init__(self):
        self.entries = ArrayList()

    def _better(self, a, b):            
        if a.score != b.score:
            return a.score > b.score
        return a.elapsed < b.elapsed

    def add(self, entry):                
        self.entries.append(entry)
        i = self.entries.size() - 1
        while i > 0 and self._better(self.entries.get(i), self.entries.get(i - 1)):
            tmp = self.entries.get(i - 1)
            self.entries.set(i - 1, self.entries.get(i))
            self.entries.set(i, tmp)
            i -= 1
        if self.entries.size() > MAX_ENTRIES:
            self.entries.pop()

    def get(self, i):
        return self.entries.get(i)

    def size(self):
        return self.entries.size()


class Stats:
    def __init__(self):
        self.values = HashMap()          
        self.board = Leaderboard()

    def get(self, key):
        v = self.values.get(key)
        return 0 if v is None else v

    def _add(self, key, amount):
        self.values.put(key, self.get(key) + amount)

    def _best_high(self, key, value):
        if value > self.get(key):
            self.values.put(key, value)

    def _best_low(self, key, value):
        cur = self.get(key)
        if cur == 0 or value < cur:
            self.values.put(key, value)

    def record_game(self, game):
        """Call when a game ends (won, stuck, or abandoned). Counts each game once."""
        if game.recorded:
            return False
        game.recorded = True
        self._add("played", 1)
        if not game.is_won():
            return True
        mode = "d" + str(game.draw_count) + ":"
        score = game.final_score()
        self._add("won", 1)
        self._add("total_win_time", game.elapsed)
        self._best_high(mode + "best_score", score)
        self._best_low(mode + "best_time", game.elapsed)
        self._best_low(mode + "fewest_moves", game.moves)
        self.board.add(Entry(score, game.elapsed, game.moves, game.seed, game.draw_count))
        return True

    def win_rate(self):
        played = self.get("played")
        return 0 if played == 0 else self.get("won") * 100 // played