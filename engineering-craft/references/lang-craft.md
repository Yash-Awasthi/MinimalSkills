# lang-craft

Load when editing or porting code in a specific language. These are the traps that cost real bugs, not style preferences. Follow the project's own formatter and lint config first. Do not carry idioms across languages.

## python

- Mutable default arguments and late-binding closures in loops.
- `dataclass(slots=True)` for records, `Enum` for closed sets, `pathlib` over `os.path`.
- Context managers for every resource; generators for large streams.
- Type hints on public functions; run the checker the project uses (`mypy`, `pyright`).
- `asyncio`: never block the loop with sync IO; `gather(..., return_exceptions=True)` when partial failure is acceptable; cancel what you spawn.
- Packaging: `pyproject.toml`; use the project's env tool (`uv`, `poetry`, `pip`), do not mix them.

## typescript and javascript

- `strict` plus `noUncheckedIndexedAccess` from the start; adding them later surfaces hundreds of errors.
- `unknown` at boundaries narrowed by a schema parse (`zod` and similar), never `as T` on external data. `any` is a defect.
- Discriminated unions over optional-field soup; exhaustive `switch` with a `never` default.
- `satisfies` when a literal's exact shape matters; branded types for domain ids.
- Advanced conditional and mapped types only where they delete real duplication.
- `const` by default; `??` and `?.` where absence is legitimate, not to mask missing data; `structuredClone` over JSON round trips.
- Promises: floating promises and missing `await` cause silent failures; use a lint rule. `Promise.all` fails fast, `allSettled` does not.
- ESM in new packages; know the project's module setting before importing.

## go

- Errors are values: check every one, wrap with `%w`.
- Interfaces are defined by the consumer and kept small.
- Every goroutine has an owner and a shutdown path (`context`, `errgroup`, `WaitGroup`). Loop variables captured by closures need care on older toolchains.
- `go vet ./...`, `staticcheck`, and `go test -race` before review.

## rust

- Prefer borrowing; a clone to satisfy the borrow checker hides a lifetime question.
- `Result` and `?`; no `unwrap` or `expect` outside tests and genuine invariants.
- Newtypes for invariants. One async runtime; keep `select!` branches cancellation-safe; do not hold a lock across `.await`.
- `cargo clippy -- -D warnings` and `cargo fmt --check`.

## java and kotlin

- Records and data classes for data; `Optional` as a return type only.
- try-with-resources, `use {}`. Streams for transforms, loops for control flow.
- Kotlin: structured concurrency, no `GlobalScope`; hoist state in Compose.

## c and c++

- One owner and one free path per allocation. Check every return. No `gets`, `strcpy`, `sprintf`.
- C++: RAII, `std::unique_ptr` by default; sanitizers (ASan, UBSan, TSan) in CI; warnings as errors.

## sql

- Bind parameters; string concatenation turns data into code.
- Index the columns used in `where`, `join` and `order by`; confirm with `EXPLAIN ANALYZE` before claiming speed.
- Migrations are reversible or explicitly one-way; large backfills in batches; a lock-taking DDL on a hot table needs a plan.
- Money is integer minor units or `numeric`, never float.

## shell

`set -euo pipefail` for scripts; quote every expansion; `"$@"` not `$*`; `mktemp` for temp files; no parsing of `ls`.

## framework-specific

When a framework matters, read the installed version's docs. Framework idioms and APIs change across majors faster than anything in this file, so do not rely on memory for them.

## review gate

Run what the project defines. Typical commands: `tsc --noEmit`, `eslint .`, `ruff check . && ruff format --check .`, `mypy`, `gofmt -l . && go vet ./...`, `cargo fmt --check && cargo clippy -- -D warnings`.
