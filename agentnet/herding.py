"""Information cascades / herding (Information Cascades lecture), applied to a chain
of reviewer agents that each decide whether to ACCEPT an AI-generated claim.

Model ingredients from the lecture
  * States: G (claim is true) with prior Pr[G] = p, or B (claim is false).
  * Signals: each reviewer runs its own private check. Pr[H | G] = Pr[L | B] = acc > 1/2
    (the lecture calls this q; we call it `acc` to avoid confusion with the threshold q).
  * Sequential decisions: reviewer i sees every earlier reviewer's public verdict
    (accept/reject), never their private check.

Rational decision (Bayes' rule with p = 1/2 reduces to a majority vote over signals):
  reviewers infer earlier signals from earlier verdicts, but only while those verdicts
  still reveal signals. Once inferred accepts exceed rejects by 2 or more (or vice versa),
  a reviewer ignores its own check: an information cascade has started, and every later
  reviewer is in exactly the same situation.
  On a tie a reviewer follows its own signal.
"""
import random


def posterior_good(n_high, n_low, p=0.5, acc=2 / 3):
    """Pr[G | a sequence with n_high H and n_low L signals] via Bayes' rule."""
    g = p * acc ** n_high * (1 - acc) ** n_low
    b = (1 - p) * (1 - acc) ** n_high * acc ** n_low
    return g / (g + b)


def run_sequence(signals):
    """Given private signals (True = H) in order, return (verdicts, cascade_start)
    where cascade_start is the index of the first reviewer whose verdict ignores
    their own signal (None if no cascade forms)."""
    diff = 0            # inferred (H - L) among verdicts that revealed a signal
    verdicts, start = [], None
    for i, sig in enumerate(signals):
        if diff >= 2:
            verdicts.append(True)
            start = i if start is None else start
        elif diff <= -2:
            verdicts.append(False)
            start = i if start is None else start
        else:
            mine = diff + (1 if sig else -1)
            verdict = sig if mine == 0 else mine > 0
            verdicts.append(verdict)
            diff += 1 if sig else -1   # this verdict revealed the signal
    return verdicts, start


def simulate(n=20, acc=0.6, trials=10000, seed=0, p=0.5):
    """Monte Carlo over random true states. Compares
      * herding: reviewers see earlier verdicts (sequential cascade model)
      * independent: reviewers decide alone and the system takes a majority vote
    Returns a dict of rates."""
    rng = random.Random(seed)
    herd_correct = wrong_cascade = indep_correct = 0
    starts = []
    for _ in range(trials):
        good = rng.random() < p
        signals = [(rng.random() < acc) == good for _ in range(n)]
        verdicts, start = run_sequence(signals)
        herd_correct += verdicts[-1] == good
        if start is not None:
            starts.append(start + 1)
            if verdicts[-1] != good:
                wrong_cascade += 1
        votes = sum(signals)
        maj = votes * 2 > n if votes * 2 != n else rng.random() < 0.5
        indep_correct += maj == good
    return {
        "reviewers": n,
        "signal_accuracy": acc,
        "herding_final_correct": herd_correct / trials,
        "wrong_cascade_rate": wrong_cascade / trials,
        "avg_cascade_start": sum(starts) / len(starts) if starts else None,
        "independent_majority_correct": indep_correct / trials,
    }
