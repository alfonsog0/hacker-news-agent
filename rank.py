# rank.py
import time, math

def rank_score(score, comments, unix_time):
    hours = max(0.0, (time.time() - unix_time) / 3600.0)
    fresh = max(0.0, 1 - hours / 24.0)  # favor last 24h
    sig = lambda x, k: 1 / (1 + math.exp(-x / k))
    return 0.5 * sig(score, 50) + 0.3 * sig(comments, 50) + 0.2 * fresh
