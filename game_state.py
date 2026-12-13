"""Shared game state for all connected browsers.

Streamlit runs every visitor in the same server process, so one object kept in
st.cache_resource is shared by the presenter screen and every phone. A lock keeps
concurrent votes safe. Votes live in memory: they reset if the server restarts,
which is fine for a one-off class presentation.
"""
import threading

CHOICES = ("satisfied", "hidden")


class GameState:
    def __init__(self, n_rounds, n_stages):
        self._lock = threading.RLock()
        self.n_rounds = n_rounds
        self.n_stages = n_stages
        self.session_number = 0
        self.reset()

    def reset(self):
        """Start a new presentation: welcome screen, no votes, no players."""
        with self._lock:
            self.session_number += 1
            self.stage = 0
            self.revealed = [False] * self.n_rounds
            self.votes = [dict() for _ in range(self.n_rounds)]  # voter id -> choice
            self.participants = set()

    def join(self, voter):
        with self._lock:
            self.participants.add(voter)

    def set_stage(self, stage):
        with self._lock:
            self.stage = max(0, min(int(stage), self.n_stages - 1))

    def reveal(self, rnd):
        with self._lock:
            self.revealed[rnd] = True

    def vote(self, rnd, voter, choice):
        """Record or change a vote. Returns False if the vote is not accepted."""
        if choice not in CHOICES or not 0 <= rnd < self.n_rounds:
            return False
        with self._lock:
            if self.revealed[rnd]:
                return False
            self.votes[rnd][voter] = choice
            return True

    def my_vote(self, rnd, voter):
        with self._lock:
            return self.votes[rnd].get(voter)

    def counts(self, rnd):
        with self._lock:
            values = list(self.votes[rnd].values())
        result = {c: values.count(c) for c in CHOICES}
        result["total"] = len(values)
        return result

    def snapshot(self):
        with self._lock:
            return {"stage": self.stage, "revealed": list(self.revealed),
                    "participants": len(self.participants), "session": self.session_number}
