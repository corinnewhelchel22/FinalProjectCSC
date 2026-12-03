#################################
# CSC 102 Defuse the Bomb Project
# Scoreboard
# Team: Taylor, Deng, Corinne
#################################
#
# Keeps the best runs in scores.json next to the code. A score is a dict:
#   {"initials": "DAB", "time_left": 142, "strikes_left": 3, "mode": "STAFF"}
# Ranking: most time left first, then most strikes left. The file is seeded
# with three demo entries so the board is never empty.

import json

SEED = [
    {"initials": "UTS", "time_left": 95, "strikes_left": 2, "mode": "STAFF"},
    {"initials": "SPA", "time_left": 61, "strikes_left": 1, "mode": "STAFF"},
    {"initials": "RTN", "time_left": 40, "strikes_left": 3, "mode": "STUDENT"},
]


class ScoreBoard:
    def __init__(self, path):
        self.path = path
        self.scores = []
        self.load()

    def load(self):
        try:
            with open(self.path) as f:
                data = json.load(f)
            self.scores = [s for s in data if isinstance(s, dict) and "initials" in s]
        except (OSError, ValueError):
            self.scores = list(SEED)
            self.save()
        self._sort()

    def save(self):
        try:
            with open(self.path, "w") as f:
                json.dump(self.scores, f, indent=2)
        except OSError:
            pass

    def _sort(self):
        self.scores.sort(key=lambda s: (-int(s.get("time_left", 0)), -int(s.get("strikes_left", 0))))

    # records a run and returns its rank (1 = best)
    def add(self, initials, time_left, strikes_left, mode):
        entry = {"initials": (initials.upper() + "---")[:3], "time_left": int(time_left),
                 "strikes_left": int(strikes_left), "mode": mode}
        self.scores.append(entry)
        self._sort()
        self.save()
        return self.scores.index(entry) + 1

    def top(self, n=5):
        return self.scores[:n]

    # the board as terminal lines
    def lines(self, n=5, highlight=None):
        out = ["  #  WHO  TIME LEFT  STRIKES  MODE"]
        for i, s in enumerate(self.top(n)):
            mark = "*" if (highlight is not None and s is highlight) else " "
            m, sec = divmod(int(s["time_left"]), 60)
            out.append(f"{mark} {i + 1}  {s['initials']:<3}  {m:02d}:{sec:02d}      {s['strikes_left']}        {s['mode']}")
        return out
