# Cybershield Password Analyzer

Offline password-strength scoring for terminals, scripts, and Python apps: six transparent criteria, a 0–100 score, actionable suggestions, and a CI-friendly exit code.

Cybershield is a Python 3.12+ command-line tool and importable library with **no runtime dependencies**. It scores a candidate password against length and character-class rules, explains every unmet rule, and includes a compiled-in guard that keeps well-known weak passwords from being labeled anything other than **Weak**.

> This is an advisory checker, not a breach corpus or a replacement for a password manager. See [Responsible use](#responsible-use).

## Features

- **Transparent scoring** — six criteria worth 25/15/15/15/15/15 points, totaling 100.
- **Plain-language feedback** — one suggestion per unmet criterion, plus a warning for common passwords.
- **Safe terminal input** — omit the password argument to read it with `getpass` (no echo), or pipe a value with `--stdin`.
- **Scriptable gate** — `--require-score N` exits `1` when the score is below `N`, `0` otherwise.
- **Common-password guard** — a curated list of trivially guessable passwords is capped below the Moderate threshold (50), regardless of character classes.
- **Standard library only** — `argparse`, `getpass`, and `string`; no third-party runtime packages.
- **Library-friendly API** — `check_password()` returns a frozen `PasswordStrength` with criteria, score, label, and suggestions.

## Install

```bash
pip install .
```

That installs the `cybershield` entry point. `python -m cybershield` works too. The repo's [`install.sh`](install.sh) creates a local `.venv` and installs the package plus development tooling.

## Usage

```bash
# Prompt with hidden input on a terminal
cybershield

# Scripts: read the password from stdin, never from argv. Command-line
# arguments are visible to every local process via /proc/<pid>/cmdline and are
# recorded in shell history and CI logs.
printf '%s\n' 'example passphrase' | cybershield --stdin

# Fail a script when the score is below 80
cybershield --require-score 80 --stdin < candidate.txt
echo $?   # 0 when the score is >= 80, 1 when it is lower
```

Passwords are deliberately **not** accepted as positional arguments. `-s` is an
alias for `--stdin`; for an interactive shell variable use `read -rs PASSWORD`
so the input is not echoed.

Example output for a long, lowercase-only phrase:

```text
score: 55/100 (Moderate)
suggestions:
  - Add uppercase letters.
  - Add numbers.
  - Add symbols.
```

Use it as a library:

```python
from cybershield.analyzer import check_password

result = check_password("example passphrase")
print(result.score, result.label)  # 55 Moderate
print(result.suggestions)          # tuple of improvement hints
```

`--require-score` accepts values from 0 to 100. A positional password cannot be combined with `--stdin`.

## Score model

| Criterion | Points |
| --- | ---: |
| At least 8 characters | 25 |
| At least 12 characters | 15 |
| Contains an uppercase letter | 15 |
| Contains a lowercase letter | 15 |
| Contains a digit | 15 |
| Contains a symbol (ASCII punctuation) | 15 |
| **Total** | **100** |

Labels are `Weak` below 50, `Moderate` from 50 to 79, and `Strong` at 80 or above. Missing criteria become suggestions.

The common-password guard matches the stripped, lowercased input against a compiled-in list (for example `Password1`, `Admin123`, and `qwerty123`). A match caps the score at 49 and replaces the usual verdict with an explicit warning, so it cannot pass `--require-score 50` or higher. The list covers notorious offenders only; it is not a full leaked-password database.

## Project structure

```text
src/cybershield/
├── analyzer.py   # criteria, scoring, labels, common-password guard
├── cli.py        # argparse CLI, stdin/getpass input, exit codes
├── __init__.py   # public library exports
└── __main__.py   # python -m cybershield support
tests/            # analyzer and CLI tests
install.sh        # optional virtualenv installer
pyproject.toml    # package metadata, tool configuration, console script
```

## Development

```bash
pip install -r requirements-dev.txt
ruff check src/ tests/
black --check src/ tests/
isort --check-only src/ tests/
mypy src/
pytest
```

Additional guides: [CONTRIBUTING.md](CONTRIBUTING.md), [ONBOARDING.md](ONBOARDING.md), [TROUBLESHOOTING.md](TROUBLESHOOTING.md), and [SECURITY.md](SECURITY.md).

## Responsible use

- Prefer `--stdin` or the hidden prompt over passing real secrets as command-line arguments, which can land in shell history and process listings.
- A high score measures character variety and length, not resistance to phishing, reuse, or targeted guessing. Use unique passwords and a password manager.
- Do not log analyzed values in CI output; `--require-score` is meant for pass/fail gating only.
- The common-password list is a small guardrail, not evidence that a password is safe.

## License and credits

The [`LICENSE`](LICENSE) file contains the MIT License, Copyright (c) 2026 Cybershield Password Analyzer.

**Licensing caveat:** `pyproject.toml` currently declares `GPL-3.0-only` and a GPLv3 classifier, which conflicts with the MIT `LICENSE` file. The discrepancy is preserved as-is; confirm the intended license with the maintainers before redistributing.

Home and issues: <https://github.com/anya12forger12-max/cybershield-password-analyzer>

## Quick start — 1 or 2 commands

```bash
./setup.sh          # install dependencies
./setup.sh run      # start the project (when a run target exists)
```

`setup.sh` detects this repository's build system and installs the right toolchain
dependencies. Use `./setup.sh test` to run the available checks. If a project has no
standard run target, the script prints the correct command from the sections above.
