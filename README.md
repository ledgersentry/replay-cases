# replay-cases

**Small saved pieces of ledger history that any balance checker can be tested against.**

[![CI](https://github.com/ledgersentry/replay-cases/actions/workflows/ci.yml/badge.svg)](https://github.com/ledgersentry/replay-cases/actions/workflows/ci.yml) [![Malware check](https://github.com/ledgersentry/replay-cases/actions/workflows/malware.yml/badge.svg)](https://github.com/ledgersentry/replay-cases/actions/workflows/malware.yml) ![Status](https://img.shields.io/badge/status-early%20version-yellow.svg) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

> **Status:** 23 invented cases: 11 healthy, 8 damaged and 4 incomplete. There is no real ledger data yet. The main project is [ledgersentry/ledgersentry](https://github.com/ledgersentry/ledgersentry).

## Why this exists

How do you know that a checker works? You show it a ledger that is known to be broken and see whether it notices. A checker that has only seen healthy data may simply be blind.

This repository holds both kinds: healthy pieces and damaged ones.

## Use the cases

With [Go](https://go.dev/dl/) 1.25 or newer, from a folder that holds both repositories:

```bash
git clone https://github.com/ledgersentry/replay-cases
git clone https://github.com/ledgersentry/ledgersentry
cd ledgersentry
go run ./cmd/ledgersentry verify ../replay-cases/cases/*/
```

Each line starts with `ok` or `WRONG`. Any other balance checker can use the same files.

## What is in a case

Each case is a folder with the data and the correct answer:

```text
cases/healthy-send/
  case.json        what this case tests, and where it came from
  start.json       balances before
  changes.json     what happened
  end.json         balances after, as the ledger reports them
  expected.json    the answer a correct checker must give
```

| Kind | Example | Correct answer |
|---|---|---|
| Healthy | One account sends tokens to another | match |
| Damaged on purpose | One balance lowered by 1 | mismatch, on that account |
| Incomplete | One ledger missing | incomplete |
| Historical (planned) | The [2025 archive bug](https://stellar.org/blog/foundation-news/state-archival-issue-post-mortem), as far as public data allows | mismatch |

## How it fits together

```mermaid
flowchart LR
    A[Worked out by hand] --> B[Healthy case]
    B -->|damage on purpose| C[Damaged case]
    D[Public history] -.->|planned| E[Historical case]
    B --> F[ledgersentry]
    C --> F
    E --> F
    F --> G{Same as expected.json?}
```

## Decisions and why

- **The correct answer is worked out by hand or by a second method.** It is never copied from the checker being tested, because that would only prove that the checker agrees with itself.
- **Separate from the checker.** Anyone who writes another checker can use the same cases.
- **Keep cases small.** A reviewer should be able to check one with a pen and paper.

## Project structure

```text
cases/           one folder for each case
tools/make.py    writes the cases from numbers that were worked out by hand
```

Do not edit files in `cases/` directly. Change `tools/make.py` and run `python3 tools/make.py`. GitHub checks that both agree, and that `ledgersentry` gives every known answer.

## Tests

```bash
python3 tools/make.py   # then "git diff" must show only your change
```

On GitHub, [ledgersentry](https://github.com/ledgersentry/ledgersentry) must give the known answer for every case.

## Roadmap

| Stage | Work |
|---|---|
| 1 (done) | Healthy, damaged and incomplete cases |
| 2 | Real data from testnet |
| 3 | Archived and restored data |
| 4 | The 2025 bug |

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. In short: pick an open issue, say you are taking it, keep the pull request to that one issue, and include a test.

We plan to apply to the [Stellar Wave on Drips](https://www.drips.network/wave/stellar), where contributors earn points for finished issues. **This repository is not listed there yet.** Until it is, contributions are welcome but earn no Drips points.

## Security

Please do not open a public issue about a security problem. [SECURITY.md](SECURITY.md) explains what to do.

## Related projects

This is one of six open-source projects that help people check whether the Stellar software they depend on is safe. Each one works alone.

| Project | Problem it looks at |
|---|---|
| [impostorwatch](https://github.com/impostorwatch/impostorwatch) | Fake packages that imitate official ones |
| [auditmatch](https://github.com/auditmatch/auditmatch) | Audited code that changed after the audit |
| [domainwarden](https://github.com/domainwarden/domainwarden) | Project websites taken over by attackers |
| [forkready](https://github.com/forkready/forkready) | Apps that break when the network upgrades |
| [contractcontact](https://github.com/contractcontact/contractcontact) | Contracts with no way to reach their owner |

## License

[Apache License 2.0](LICENSE)
