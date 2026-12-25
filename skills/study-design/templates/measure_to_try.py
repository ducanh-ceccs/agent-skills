"""A measure to try with scripts/try_measure.py. Copy this file and put your own measure in; it runs as it is.

The example is invented. A helpline promises that nobody waits more than 20 minutes. It wants one figure a day that says
how badly the promise was broken. A case is the list of waits of one day, in minutes.
"""

PROMISE = 20


# The candidates. Give a setting that you chose yourself a name, so that CHOICES can turn it.
def mean_excess(waits, promise=PROMISE):
    """Minutes beyond the promise, averaged over those who waited beyond it."""
    beyond = [w - promise for w in waits if w > promise]
    return sum(beyond) / len(beyond) if beyond else 0


def excess_per_caller(waits, promise=PROMISE):
    """Minutes beyond the promise, averaged over everybody who called."""
    return sum(max(0, w - promise) for w in waits) / len(waits)


def excess_minutes(waits, promise=PROMISE):
    """Minutes beyond the promise, all callers of the day together."""
    return sum(max(0, w - promise) for w in waits)


MEASURES = {"mean excess": mean_excess, "excess per caller": excess_per_caller, "excess minutes": excess_minutes}

# What is in use already, and simple things that the measure must not merely repeat.
ESTABLISHED = {
    "mean wait": lambda waits: sum(waits) / len(waits),
    "share beyond the promise": lambda waits: sum(w > PROMISE for w in waits) / len(waits),
    "longest wait": max,
}
NUISANCE = {"number of callers": len}


# Cases: at random, as they might look in life, small ones among them, and three days worked out by hand.
def case(rng):
    return [rng.choice([rng.randint(0, 20), rng.randint(0, 60)]) for _ in range(rng.randint(2, 12))]


CASES = {
    "day A": [2, 4, 6, 8, 10, 12, 14, 16, 24, 24],
    "day B": [2, 2, 2, 4, 4, 4, 6, 8, 44, 44],
    "day C": [4, 4, 6, 8, 8, 10, 10, 12, 14, 44],
}

# Cases whose answer can be said without the measure.
KNOWN = [
    ("nobody waits beyond the promise", [3, 12, 20], 0),
    ("one single caller, five minutes beyond", [25], 5),
]


# What must move it, and what must not. Return None where the change does not apply.
def served_sooner(waits, rng):
    """One caller who waited beyond the promise is served up to ten minutes sooner."""
    late = [i for i, w in enumerate(waits) if w > PROMISE]
    if not late:
        return None
    i = rng.choice(late)
    return waits[:i] + [waits[i] - rng.randint(1, 10)] + waits[i + 1:]


def quick_question(waits, rng):
    """Five people ask for the opening hours and are answered at once by a recording."""
    return waits + [0] * 5 if any(w > PROMISE for w in waits) else None


def twice_as_large(waits, rng):
    """Two helplines like this one are counted as one."""
    return waits * 2 if any(w > PROMISE for w in waits) else None


def another_order(waits, rng):
    return rng.sample(waits, len(waits))


CHANGES = [
    ("a caller beyond the promise is served sooner", served_sooner, "down"),
    ("five quick questions are added", quick_question, "same"),
    ("two equal helplines are counted as one", twice_as_large, "same"),
    ("the callers come in another order", another_order, "same"),
]

# Settings that somebody chose.
CHOICES = {"promise": [15, 30]}

# Properties given up on purpose, with the reason. Fill this after the first run.
GIVEN_UP = {}
