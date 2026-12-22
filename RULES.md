# Project Rules

These rules apply to every change in this repository, by a person or an AI agent.

## 1. Keep it simple
- Code must be easy to read on the first pass. Prefer the obvious solution over the clever one.
- Small classes and small methods, each with one clear job.
- No abstraction, pattern or dependency until a real need exists.

## 2. Comments
- English only. No Roman Urdu or other languages in code or comments.
- Keep comments to a minimum. Clear names come first; a comment explains *why*, never *what*.
- One short docstring per public class when its purpose is not obvious from the name.

## 3. Folder structure
- Application code lives in the `socanalyst/` package, one sub-package per module (parsers, detection, knowledge, analyzer, app, ...).
- Command-line entry points live in `scripts/` and stay thin.
- Tests live in `tests/` and mirror the package they test.

## 4. Object-oriented design
- Behaviour lives in classes with clear responsibilities.
- Dependencies are passed in through the constructor, so every class can be tested on its own.
- Data is carried in small immutable models (`dataclass(frozen=True)`).
- Private helpers start with an underscore.

## 5. Professional standard
- Write as a senior engineer with 10 years of experience would: correct, tested and production-ready.
- Type hints on every public method.
- Every change comes with tests; all tests pass before a commit.
- Fail safely: a bad log line is skipped and counted, never a crash.
- Never commit secrets, `.env` files, databases or real (non-synthetic) logs.
