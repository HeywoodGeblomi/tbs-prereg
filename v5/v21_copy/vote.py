"""Adaptive majority vote. No LLM calls.

Each vote() makes up to k raw pairwise asks and stops once the lead
cannot be overturned. k is odd (see v2_settings.K_MAX).
"""

from __future__ import annotations

from v2_settings import K_MAX


class MajorityVoter:
    def __init__(self, raw_cmp, k=K_MAX):
        if k < 1:
            raise ValueError("k must be >= 1")
        self.raw_cmp = raw_cmp
        self.k = k
        self.real_calls = 0
        self.n_votes = 0
        self.n_early_stops = 0

    def vote(self, a, b):
        """Ask (a, b) up to k times.

        Returns (sign, lt, gt) where lt is the number of asks in this
        call that said a < b, gt the number that said a > b, and sign is
        -1 if lt > gt, 1 if gt > lt, and 0 if tied.

        A tie can happen only if raw_cmp returns 0 or k is even. With
        odd k and a strict raw comparator, a finished vote is never
        tied. Pre-registered tie-break, if it occurs: sign 0 (no
        preferred direction from this vote).
        """
        if a == b:
            return 0, 0, 0
        lt = 0
        gt = 0
        asked = 0
        self.n_votes += 1
        while asked < self.k:
            self.real_calls += 1
            r = self.raw_cmp(a, b)
            if r < 0:
                lt += 1
            elif r > 0:
                gt += 1
            asked += 1
            rem = self.k - asked
            if lt > gt + rem or gt > lt + rem:
                if asked < self.k:
                    self.n_early_stops += 1
                break
        if lt > gt:
            return -1, lt, gt
        if gt > lt:
            return 1, lt, gt
        return 0, lt, gt

    def cmp(self, a, b) -> int:
        sign, _, _ = self.vote(a, b)
        return sign
