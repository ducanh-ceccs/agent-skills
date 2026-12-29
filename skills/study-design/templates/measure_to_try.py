"""Try a measure before you trust it, with Hypothesis (pip install hypothesis pytest), which looks for the simplest case that breaks a rule.

    uvx --with hypothesis==6.179.0 pytest@9.2.0 -q measure_to_try.py          prints for each rule that fails the smallest case, as waits=[...]
    python3 measure_to_try.py                                  prints how the candidates order cases beside the measures in use

Copy this file and put your own measure in; it runs as it is. The example is invented. A helpline promises that nobody waits
more than 20 minutes, and wants one figure a day that says how badly the promise was broken. A case is the list of waits of a day.
A rule that fails is a finding and no accident: say whether the measure is wrong or whether you give that property up, and why.
"""
from hypothesis import assume, given, settings, strategies as st

PROMISE = 20


# The candidates.
def mean_excess(waits, promise=PROMISE):
    """Minutes beyond the promise, averaged over those who waited beyond it."""
    beyond = [w - promise for w in waits if w > promise]
    return sum(beyond) / len(beyond) if beyond else 0


def excess_per_caller(waits, promise=PROMISE):
    """Minutes beyond the promise, averaged over everybody who called."""
    return sum(max(0, w - promise) for w in waits) / len(waits)


MEASURE = mean_excess                                          # the one that the rules below are held against
CASES = st.lists(st.integers(0, 60), min_size=1, max_size=12)  # describe a case in the terms of Hypothesis, rare corners included
TRY = settings(max_examples=2000, derandomize=True, database=None, deadline=None)


# Cases whose answer can be said without the measure.
def test_known():
    assert MEASURE([3, 12, 20]) == 0
    assert MEASURE([25]) == 5


# What must move it, and what must not.
@TRY
@given(CASES, st.data())
def test_one_late_caller_served_sooner_must_not_raise_it(waits, data):
    late = [i for i, w in enumerate(waits) if w > PROMISE]
    assume(late)
    i, less = data.draw(st.sampled_from(late)), data.draw(st.integers(1, 10))
    assert MEASURE(waits[:i] + [waits[i] - less] + waits[i + 1:]) <= MEASURE(waits)


@TRY
@given(CASES)
def test_five_quick_questions_must_leave_it_alone(waits):
    assert MEASURE(waits + [0] * 5) == MEASURE(waits)


@TRY
@given(CASES)
def test_two_equal_helplines_count_as_one(waits):
    assert abs(MEASURE(waits * 2) - MEASURE(waits)) < 1e-9


# Beside the measures in use, a nuisance it must not merely repeat, and your own settings: how alike do they order the cases? Two that have nothing to do with each other agree in about 50 %.
if __name__ == "__main__":
    import random
    rng = random.Random(1)
    days = [[rng.choice([rng.randint(0, 20), rng.randint(0, 60)]) for _ in range(rng.randint(2, 12))] for _ in range(400)]
    beside = {"mean wait": lambda w: sum(w) / len(w), "longest wait": max, "number of callers": len,
              "itself with a promise of 15": lambda w: MEASURE(w, 15), "itself with a promise of 30": lambda w: MEASURE(w, 30)}
    for name, other in beside.items():
        pairs = [(a, b) for a, b in zip(days, days[1:]) if MEASURE(a) != MEASURE(b) and other(a) != other(b)]
        apart = [(a, b) for a, b in pairs if (MEASURE(a) > MEASURE(b)) != (other(a) > other(b))]
        print(f"{name}: same order in {1 - len(apart) / len(pairs):.0%} of the {len(pairs)} pairs that both tell apart, of {len(days) - 1}" if pairs else f"{name}: no pair that both tell apart", "; look at " + " and ".join(map(str, min(apart, key=lambda p: len(p[0] + p[1])))) if apart else "")
