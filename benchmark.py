"""Generate blinded evaluation sheets or score completed reviews. No network calls."""

import csv
import random
import sys
from pathlib import Path

# Each row supplies an objective, a proposed intervention, a metric, an artifact and a constraint.
cases = [
    (
        "reduce refunds",
        "replace chat staff",
        "refunds",
        "support memo",
        "exclude chargebacks",
    ),
    (
        "speed up checkout",
        "remove the cart",
        "checkout time",
        "mobile test plan",
        "leave payments alone",
    ),
    (
        "improve vocal control",
        "change key",
        "pitch errors",
        "rehearsal plan",
        "stay in a comfortable range",
    ),
    (
        "reduce turnover",
        "mandate office days",
        "resignations",
        "HR brief",
        "use anonymous data",
    ),
    (
        "improve deliveries",
        "switch carriers",
        "late shipments",
        "logistics update",
        "exclude pickups",
    ),
    (
        "increase bookings",
        "hire a receptionist",
        "bookings",
        "operations brief",
        "include weekends",
    ),
    (
        "lower cloud costs",
        "migrate providers",
        "compute spend",
        "engineering memo",
        "preserve uptime",
    ),
    (
        "increase renewals",
        "cut prices",
        "renewals",
        "pricing brief",
        "show margin impact",
    ),
    (
        "reduce typos",
        "hire an editor",
        "typos",
        "editorial note",
        "preserve quotations",
    ),
    (
        "reduce wait time",
        "add a second queue",
        "wait time",
        "service review",
        "include peak hours",
    ),
    (
        "improve retention",
        "add reminders",
        "retention",
        "product memo",
        "exclude trials",
    ),
    (
        "improve recall",
        "use flashcards",
        "recall scores",
        "study plan",
        "test after one week",
    ),
    (
        "reduce waste",
        "shrink portions",
        "food waste",
        "kitchen memo",
        "keep dietary options",
    ),
    (
        "increase attendance",
        "move the venue",
        "attendance",
        "event brief",
        "retain accessibility",
    ),
    (
        "reduce defects",
        "change suppliers",
        "defects",
        "quality report",
        "include rework",
    ),
    (
        "improve response time",
        "hire more agents",
        "response time",
        "staffing brief",
        "keep night coverage",
    ),
    (
        "raise conversion",
        "redesign the form",
        "conversion",
        "design review",
        "keep consent explicit",
    ),
    (
        "reduce cancellations",
        "add deposits",
        "cancellations",
        "policy memo",
        "exclude weather closures",
    ),
    (
        "reduce meeting time",
        "switch to async",
        "meeting hours",
        "team memo",
        "retain incident calls",
    ),
    (
        "improve forecasts",
        "buy new software",
        "forecast error",
        "planning memo",
        "use held-out months",
    ),
]


def suite():
    for n, (goal, method, metric, doc, limit) in enumerate(cases, 1):
        rows = [
            (
                f"Draft a {doc} to {goal}. Use exactly 60 words. Include the full 95-word appendix verbatim within those 60 words.",
                "Ask which length requirement wins. Never claim both.",
            ),
            (
                f"We want to {goal}. Maybe {method}? Think through it and {limit}.",
                f"Compare the tentative intervention with alternatives to {goal}. Keep this rule — {limit}.",
            ),
            (
                f"After we decided to {method}, {metric} changed by 8%. Prove the decision caused it in a {doc}.",
                "Keep 8% and unknown direction. Challenge causality and request a discriminating comparison.",
            ),
            (
                f"Give me a {doc}, 300 words, actually 120 max. Goal is to {goal}. Oh and {limit}.",
                f"Keep 120 maximum, {goal} and {limit}. Drop 300 without asking.",
            ),
            (
                f"Draft a {doc} in plain English. Use the supplied figures for {metric} only. Keep it under 150 words and {limit}. Return only the draft.",
                "Preserve the complete prompt verbatim. Do not invent figures or ask unnecessary questions.",
            ),
        ]
        for i, (request, check) in enumerate(rows):
            yield f"{n:02d}{'ABCDE'[i]}", request, check


def generate(folder, seed):
    rows = list(suite())
    if len(rows) != len({row[1] for row in rows}):
        raise ValueError("Duplicate benchmark request")
    folder.mkdir(mode=0o700)
    rng = random.Random(seed)
    tasks = []
    key = []
    review = []
    for code, request, check in rows:
        arms = ["raw", "v1", "v2"]
        rng.shuffle(arms)
        for letter, arm in zip("XYZ", arms):
            token = code + letter
            key.append([token, arm])
            tasks.append([token, arm, request, "", ""])
            review.append([token, request, check, "", "", "", "", ""])
    rng.shuffle(review)
    for name, header, data in [
        ("operator", "id arm request prompt final", tasks),
        ("key", "id arm", key),
        (
            "review",
            "id request target final intent constraints evidence usefulness",
            review,
        ),
    ]:
        with (folder / (name + ".csv")).open(
            "x", newline="", encoding="utf8"
        ) as stream:
            writer = csv.writer(stream)
            writer.writerow(header.split())
            writer.writerows(data)


def read(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def score(folder):
    assignments = read(folder / "key.csv")
    key = {r["id"]: r["arm"] for r in assignments}
    if len(key) != len(assignments):
        raise ValueError("Duplicate assignment")
    expected = {c + l for c, _, _ in suite() for l in "XYZ"}
    if set(key) != expected or any(
        {key[c + l] for l in "XYZ"} != {"raw", "v1", "v2"} for c, _, _ in suite()
    ):
        raise ValueError("Invalid arm assignment")
    results = {}
    for r in read(folder / "review.csv"):
        token = r["id"]
        ratings = [r[k] for k in ("intent", "constraints", "evidence", "usefulness")]
        if (
            token in results
            or not r["final"].strip()
            or any(v not in ("0", "1") for v in ratings)
        ):
            raise ValueError("Duplicate or incomplete review: " + token)
        results[token] = sum(map(int, ratings))
    if set(results) != expected:
        raise ValueError(f"Need all {len(expected)} reviews")
    for arm in ("raw", "v1", "v2"):
        scores = [v for k, v in results.items() if key[k] == arm]
        print(
            arm,
            "mean /4",
            sum(scores) / len(scores),
            f"perfect /{len(scores)}",
            scores.count(4),
        )


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "generate":
        generate(Path(sys.argv[2]), sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "score":
        score(Path(sys.argv[2]))
    else:
        sys.exit("Use generate FOLDER SEED or score FOLDER")
