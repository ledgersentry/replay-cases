# Contributing to ledgersentry/replay-cases

Thank you for helping. You should be able to go from this page to a useful first change without asking anyone for permission or secret keys.

## Set up

You need Python 3.9 or newer. To check your work you also need [Go](https://go.dev/dl/) and a copy of [ledgersentry](https://github.com/ledgersentry/ledgersentry).

### Add a case

1. Work out the final balances with pen and paper.
2. Add the case to `tools/make.py`, with the numbers and the sum in words.
3. Run `python3 tools/make.py`.
4. Run `ledgersentry verify` on the new folder. If it disagrees, find out which one is wrong. Never copy its answer.

## Pick an issue

1. Choose an open issue that is not assigned and does not depend on an unfinished one.
2. Comment that you want it, with one or two sentences on how you would do it.
3. Wait to be assigned, so that two people do not do the same work.

If there is no issue for your idea, open one before you write code.

## What an issue contains

- the problem, in two or three sentences
- the files or part of the project involved
- what is out of scope
- checks a reviewer can tick off
- the exact test to run
- anything it depends on

If one of these is missing, ask in the issue. That is our mistake, not yours.

## Rules for this project

- Explain how the correct answer was found. Never copy it from ledgersentry.
- Say clearly whether data is invented, from testnet or from mainnet.
- One case tests one thing.
- Write amounts as text, so that no tool rounds them.

## Pull requests

- One issue per pull request. Write `Closes #12` in the description.
- Say what changed, why, and how you tested it.
- Add or update a test. For a bug, the test should fail without your fix.
- Update the README if you changed what the project can do.
- You may use AI tools, but you must understand and be able to explain every line you submit.

A maintainer reviews each pull request and may ask for changes. If you hear nothing for a few days, leave a comment.

By contributing, you agree that your work is released under the [Apache License 2.0](LICENSE).
