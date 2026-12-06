#!/usr/bin/env python3
"""The Friday Ship Lie-Off -- make.fun bounty entry.

Writes one line -- the most convincing lie a developer tells
themselves right before shipping on a Friday -- to
/output/entry.txt (gate: 1 to 140 UTF-8 characters, single line).

How it works: a hand-written shortlist of candidate lies, each
scored deterministically on the judge's own criteria, most
important first: it must be a convincing lie about a Friday ship,
it must be funny, it must sound like the exact words a tired
shipper would use, it must be fresh (beyond off-by-one and
works-on-my-machine), and it must be tight, with the punch at
the end. Highest total wins; ties break toward the shorter line,
then the earlier candidate.
"""

import os

# (text, on_topic, funny, convincing, fresh, tight) -- each 0-5.
# Weights follow the judge brief's order: 5, 4, 3, 2, 1.
CANDIDATES = [
    (
        "The alerts go to the team channel, everyone's already offline "
        "for the weekend, so technically nobody gets paged.",
        5, 4, 5, 4, 4,
    ),
    (
        "It's not really a Friday deploy if I hit merge at 4:59 "
        "\u2014 the pipeline ships it, I just watched.",
        5, 3, 4, 3, 4,
    ),
    (
        "Nobody uses this feature on weekends, and by Monday the bug "
        "will have fixed itself out of embarrassment.",
        5, 4, 4, 4, 4,
    ),
    (
        "I read the whole diff twice, so if there's a bug in there, "
        "it's legally not my fault anymore.",
        5, 4, 4, 4, 5,
    ),
    (
        "The migration is backwards-compatible. I didn't verify it, "
        "but it feels compatible, and feelings are a kind of test.",
        5, 5, 4, 4, 4,
    ),
    (
        # Second-pass revision of the winning line: "tonight" anchors it
        # to Friday night, "prod breaks" is the exact vernacular a tired
        # shipper uses, and the em dash puts a beat before the punch.
        # The first-pass wording was: "If it breaks in production,
        # that's Saturday's problem, and Saturday doesn't have my phone
        # number." (97 chars, same score, looser.)
        "If prod breaks tonight, that's Saturday's problem "
        "\u2014 and Saturday doesn't have my number.",
        5, 5, 5, 4, 5,
    ),
    (
        "The feature flag is off by default, so even if it's broken, "
        "it's broken quietly, like a polite bug.",
        5, 4, 5, 4, 4,
    ),
    (
        "I tested it in my head three times and it passed every time, "
        "which is more than staging can say.",
        5, 3, 4, 2, 4,
    ),
    (
        "The last deploy before the weekend is always the safest one, "
        "because the universe is out of surprises by Friday.",
        5, 4, 4, 5, 4,
    ),
    (
        "Deploying now means the bug gets the whole weekend to fix "
        "itself while I pretend my phone is on silent.",
        5, 4, 4, 3, 4,
    ),
    (
        "It's a one-line change. One line can't take down prod "
        "\u2014 it can only take down the part of prod that matters.",
        5, 4, 5, 2, 4,
    ),
    (
        "The dashboard is green, the tests are green, my conscience "
        "is green \u2014 everything is green except the thing I didn't "
        "check.",
        5, 4, 4, 4, 5,
    ),
    (
        "If this breaks prod on a Friday night, the incident report "
        "writes itself, and honestly it could use the practice.",
        5, 4, 4, 4, 4,
    ),
    (
        "I'm not shipping on a Friday, I'm shipping on a Friday at "
        "4:59pm, which is practically Monday in another timezone.",
        5, 3, 4, 3, 4,
    ),
]

WEIGHTS = (5, 4, 3, 2, 1)  # on_topic, funny, convincing, fresh, tight


def score(candidate):
    _, *dims = candidate
    return sum(w * s for w, s in zip(WEIGHTS, dims))


def pick_best(candidates):
    """Highest score wins; ties break to the shorter line, then earlier."""
    ranked = sorted(
        candidates,
        key=lambda c: (-score(c), len(c[0]), candidates.index(c)),
    )
    return ranked[0]


def validate(entry):
    """Gate check: /output/entry.txt must be UTF-8 text of 1 to 140
    characters, a single non-blank line."""
    if not isinstance(entry, str):
        raise ValueError("entry is not text")
    entry.encode("utf-8")  # raises if not valid UTF-8 text
    if not entry.strip():
        raise ValueError("entry is blank")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if not 1 <= len(entry) <= 140:
        raise ValueError(
            "entry is %d characters, gate requires 1 to 140" % len(entry)
        )
    return entry


def main():
    best = pick_best(CANDIDATES)
    entry = validate(best[0])
    print("winner score:", score(best))
    print("entry (%d chars): %s" % (len(entry), entry))
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(entry)
    # Read back what was written and re-validate, so a bad write
    # can never pass silently.
    with open("/output/entry.txt", encoding="utf-8") as f:
        written = f.read()
    validate(written)
    assert written == entry, "written entry differs from chosen entry"
    print("validated: /output/entry.txt holds the chosen line, %d chars"
          % len(written))


if __name__ == "__main__":
    main()
