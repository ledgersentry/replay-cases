#!/usr/bin/env python3
"""Writes the cases. Every final balance below was worked out by hand and is
written down as a plain number, together with the sum. This script only copies
those numbers. It must never calculate a balance, because a mistake in it would
then be in the correct answers too."""
import json
import pathlib
import shutil
import sys

CASES = pathlib.Path(__file__).parent.parent / "cases"
MAX = "170141183460469231731687303715884105727"  # 2^127 - 1, the largest amount


def send(a, b, n):
    return dict(kind="transfer", **{"from": a, "to": b}, amount=n)


def mint(a, n):
    return dict(kind="mint", to=a, amount=n)


def burn(a, n):
    return dict(kind="burn", **{"from": a}, amount=n)


def clawback(a, n):
    return dict(kind="clawback", **{"from": a}, amount=n)


# name: (what it tests, balances before, changes in each ledger from 101, balances after, the sum)
HEALTHY = {
    "send": ("One account sends tokens to another.",
             {"ada": "500", "bola": "200"}, [[send("ada", "bola", "50")]], {"ada": "450", "bola": "250"},
             "ada: 500 - 50 = 450. bola: 200 + 50 = 250."),
    "send-to-self": ("An account sends tokens to itself. Nothing may change.",
                     {"ada": "500"}, [[send("ada", "ada", "50")]], {"ada": "500"},
                     "ada: 500 - 50 + 50 = 500."),
    "send-everything": ("An account sends all it has. It is then not listed any more.",
                        {"ada": "500"}, [[send("ada", "bola", "500")]], {"bola": "500"},
                        "ada: 500 - 500 = 0, and an account with nothing is not listed. bola: 0 + 500 = 500."),
    "mint": ("New tokens are created for an account that had none.",
             {"ada": "500"}, [[mint("bola", "30")]], {"ada": "500", "bola": "30"},
             "bola: 0 + 30 = 30. ada does not change."),
    "burn": ("An account destroys some of its tokens.",
             {"ada": "500"}, [[burn("ada", "20")]], {"ada": "480"}, "ada: 500 - 20 = 480."),
    "clawback": ("The administrator takes tokens away from an account.",
                 {"ada": "500", "bola": "40"}, [[clawback("bola", "15")]], {"ada": "500", "bola": "25"},
                 "bola: 40 - 15 = 25. Nobody receives the tokens."),
    "quiet-ledgers": ("Nothing happens in most ledgers.",
                      {"ada": "500"}, [[], [], [burn("ada", "1")], []], {"ada": "499"}, "ada: 500 - 1 = 499."),
    "nothing-happens": ("Nothing happens at all.",
                        {"ada": "500", "bola": "200"}, [[], []], {"ada": "500", "bola": "200"}, "Nobody's balance changes."),
    "order-in-one-ledger": ("Tokens pass through an account within one ledger.",
                            {"ada": "100"}, [[send("ada", "bola", "100"), send("bola", "chidi", "100")]], {"chidi": "100"},
                            "ada: 100 - 100 = 0. bola: 0 + 100 - 100 = 0. chidi: 0 + 100 = 100."),
    "largest-amount": ("The largest amount that a token can hold. Programs that use ordinary numbers round it.",
                       {"ada": MAX}, [[send("ada", "bola", "1")]],
                       {"ada": "170141183460469231731687303715884105726", "bola": "1"},
                       "ada: ...727 - 1 = ...726. bola: 0 + 1 = 1."),
    "everything": ("All four kinds of change over several ledgers.",
                   {"ada": "1000", "bola": "200", "chidi": "50"},
                   [[send("ada", "bola", "300"), mint("dayo", "75")], [], [burn("bola", "100"), clawback("chidi", "50")], [send("dayo", "ada", "25")]],
                   {"ada": "725", "bola": "400", "dayo": "50"},
                   "ada: 1000 - 300 + 25 = 725. bola: 200 + 300 - 100 = 400. chidi: 50 - 50 = 0. dayo: 75 - 25 = 50."),
}

# name: (healthy case it comes from, account, damaged balance or None if the account is lost, correct balance)
DAMAGED = {
    "send-one-less": ("send", "bola", "249", "250"),
    "send-one-more": ("send", "bola", "251", "250"),
    "send-not-taken-from-sender": ("send", "ada", "500", "450"),
    "mint-lost-account": ("mint", "bola", None, "30"),
    "burn-ignored": ("burn", "ada", "500", "480"),
    "quiet-but-changed": ("nothing-happens", "bola", "201", "200"),
    "stranger-appears": ("nothing-happens", "eve", "1000", "0"),
    "largest-amount-one-less": ("largest-amount", "ada", "170141183460469231731687303715884105725", "170141183460469231731687303715884105726"),
}


def write(name, about, start, steps, end, expected):
    folder = CASES / name
    folder.mkdir(parents=True)
    last = 100 + expected.pop("ledgers")
    files = {
        "case.json": dict(about=about, source="invented"),
        "start.json": dict(ledger=100, balances=start),
        "changes.json": steps,
        "end.json": dict(ledger=last, balances=end),
        "expected.json": expected,
    }
    for file, content in files.items():
        (folder / file).write_text(json.dumps(content, indent=2) + "\n")


def main():
    shutil.rmtree(CASES, ignore_errors=True)
    ledgers = {}
    for name, (about, start, changes, end, total) in HEALTHY.items():
        steps = [dict(ledger=101 + i, changes=c) for i, c in enumerate(changes)]
        ledgers[name] = steps
        write(f"healthy-{name}", about, start, steps, end, dict(ledgers=len(steps), result="match", explanation=total))
    for name, (source, account, bad, good) in DAMAGED.items():
        about, start, _, end, total = HEALTHY[source]
        end = {k: v for k, v in {**end, account: bad}.items() if v is not None}
        write(f"damaged-{name}", f"Like healthy-{source}, but the final balance of {account} is wrong on purpose.",
              start, ledgers[source], end,
              dict(ledgers=len(ledgers[source]), result="mismatch",
                   mismatches=[dict(account=account, expected=good, found=bad or "0")],
                   explanation=f"{total} The ledger says {bad or 'nothing'} for {account}."))
    about, start, _, end, _ = HEALTHY["quiet-ledgers"]
    steps = ledgers["quiet-ledgers"]
    for name, kept, why in [
        ("first-ledger", steps[1:], "Ledger 101 is missing."),
        ("middle-ledger", steps[:1] + steps[2:], "Ledger 102 is missing. It was quiet, but a checker cannot know that."),
        ("last-ledger", steps[:-1], "Ledger 104 is missing."),
        ("repeated-ledger", steps[:2] + steps[1:], "Ledger 102 appears twice, so the data cannot be trusted."),
    ]:
        write(f"incomplete-{name}", "Like healthy-quiet-ledgers, with broken data.", start, kept, end,
              dict(ledgers=len(steps), result="incomplete", explanation=why))
    print(len(list(CASES.iterdir())), "cases", file=sys.stderr)


main()
