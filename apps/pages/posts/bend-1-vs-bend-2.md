---
title: "Bend 1 vs Bend 2: What Breaks When You Port Old Code"
description: "We ran the Bend 1 README's parallel sum on Bend 1 and Bend 2.0.41. See each error, the working port, and why the two compilers print different answers."
published_at: 2026-12-17
author: Built with Bend
keywords: [Bend 1 vs Bend 2, Bend2 vs Bend1, port Bend 1 to Bend 2, Bend HVM2, Bend u24]
topics: [Bend 2, Migration, Parallel computing]
---

**Bend 2 is a new language, not an upgrade of Bend 1.** Bend 1 programs run on HVM2, need no type annotations and use 24-bit numbers. Bend 2 programs are typed, pass a termination check and compile through BendRT. Both compilers install a command called `bend`, both read `.bend` files, and a Bend 1 file does not get past line 2 of a Bend 2 parse.

To see what that means for real code, we took the parallel sum from the Bend 1 README and ran it on both compilers. In our tests:

- **Bend 2.0.41 rejected the file three times before it ran**: first for the untyped `def`, then for `if`, then because the midpoint recursion did not pass the termination check. Each fix only uncovered the next error.
- **The working port needs either `@unsafe` or a depth argument.** The `@unsafe` version runs, but its check prints `SOME PROOFS FAIL`. The depth version passes `--check-only` and `--verdict`.
- **The same sum prints a different number on each compiler.** Bend 1 printed `5908768`; the `U32` port printed `1784293664`. Both wrapped: Bend 1 at 24 bits, `U32` at 32. Switching the port to `Nat` printed the exact answer, `500000500000`.
- **A depth argument that is one level too small still runs.** It printed `151865856`, with exit code 0 and no warning.

**Checked December 17, 2026:**

- Bend **2.0.41** Linux x64 from the [official release](https://github.com/bendlang/bend/releases/tag/v2.0.41). The archive's SHA-256, `dd76436bd4f9fca944ca3a9afe5c4bfeb1d0049ec82186f174da470ffb73e25b`, matched the published digest.
- Bend 1 as the [Bend 1 README](https://github.com/bendlang/bend/blob/17e3cfe4e85f9011333954a922dfb1cc89135213/README.md#install-bend) installs it: `bend-lang` **0.2.38** and `hvm` **2.0.22**, built with `cargo install --locked` into a separate folder. These are the newest versions of both crates on crates.io.
- Debian clang 19.1.7 for Bend 2's native build, on Linux x64.
- Not tested: CUDA or any GPU, macOS, and speed. We report printed results only; none of the commands below is a benchmark.

## Bend 1 and Bend 2 side by side

The Bend 1 column comes from the [Bend 1 README](https://github.com/bendlang/bend/blob/17e3cfe4e85f9011333954a922dfb1cc89135213/README.md) and [Bend 1 guide](https://github.com/bendlang/bend/blob/17e3cfe4e85f9011333954a922dfb1cc89135213/GUIDE.md). The Bend 2 column comes from the [Bend 2.0.41 guide](https://github.com/bendlang/bend/blob/v2.0.41/guide/GUIDE.md) and `bend --help`. Rows marked *tested* were run for this article.

| | Bend 1 (0.2.38, HVM2) | Bend 2 (2.0.41, BendRT) |
| --- | --- | --- |
| Install | `cargo install hvm`, then `cargo install bend-lang` | Official `install.sh`, or a release archive |
| Print the version (*tested*) | `bend --version` → `bend-lang 0.2.38` | `bend version` → `bend 2.0.41` |
| Run a file | `bend run`, `run-rs`, `run-c` or `run-cu` | `bend file.bend` |
| Native output | `gen-c` and `gen-cu` emit C or CUDA | `-o app` builds a binary; `-o app.c` emits C |
| GPU | Choose the CUDA runner, `run-cu` | Mark a call with `!`, as in `f!(x)` |
| Numbers | `u24`, `i24`, `f24` | `Nat`, `U32`, `F32` |
| Types | None required | Every `def` needs parameter and return types |
| Branching | `if`/`else`, `switch`, `match` | `match` only; the guide says there is no `if` yet |
| Recursion | Any recursion | Must shrink an input, or be marked `@unsafe` |
| Building structures | `bend`/`fork` loops | Recursion with parallel calls: `a b = f(x) g(y)` |
| Proofs | None | `law` claims checked by `bend file.bend --check-only` and `--verdict` |

The version row is the fastest way to tell which compiler you have. In our run, each compiler rejected the other's version command: Bend 2 answered `unknown option --version` and Bend 1 answered `unrecognized subcommand 'version'`.

## 1. Keep the two compilers apart

Both projects install an executable named `bend`. Cargo puts Bend 1's in `~/.cargo/bin`; the [Bend 2 installer](https://bend-lang.com/install.sh) puts Bend 2's in `~/.bend/bin` unless `BEND_HOME` is set. Whichever folder comes first on your `PATH` wins.

We installed Bend 1 into its own folder rather than `~/.cargo/bin`, so it could not shadow anything:

```bash
cargo install --locked --root ./bend1 hvm bend-lang
./bend1/bin/bend --version
```

If you only want Bend 2, you do not need Rust, Cargo or HVM at all. A tutorial that starts with `cargo install bend-lang` is a Bend 1 tutorial.

## 2. Run the Bend 1 program on Bend 1

This is `parallel_sum.bend` from the Bend 1 README, unchanged:

```bend
# Defines the function Sum with two parameters: start and target
def Sum(start, target):
  if start == target:
    # If the value of start is the same as target, returns start.
    return start
  else:
    # If start is not equal to target, calculate the midpoint (half),
    # then recursively call Sum on both halves.
    half = (start + target) / 2
    left = Sum(start, half)  # (Start -> Half)
    right = Sum(half + 1, target)
    return left + right

# A parallelizable sum of numbers from 1 to 1000000
def main():
  # This translates to (((1 + 2) + (3 + 4)) + ... (999999 + 1000000)...)
  return Sum(1, 1_000_000)
```

Bend 1's `bend run`, `bend run-rs` and `bend run-c` each printed the same result:

```text
Result: 5908768
```

That is not the sum of 1 to 1,000,000. The README's sequential example warns that the sum "will overflow the maximum value of a number in Bend". The Bend 1 guide gives the reason: its built-in numbers are 24-bit. In Python, `500000500000 % 2**24` is `5908768`, which matches.

## 3. Run the same file on Bend 2

On Bend 2.0.41, `bend parallel_sum.bend` stops at the first `def` and exits with code 1:

```text
SOME PROOFS FAIL
Error:
- expected : '->' (a def with no return type fills a law; no law named Sum is in scope)
- observed : ':'
```

A Bend 2 `def` without `-> Type` is read as the proof of a law. Since there is no law called `Sum`, the parser stops. Old run commands fail as well: `bend run-c parallel_sum.bend` was read as a file called `run-c` (`no such file: run-c`), and `-s` was an unknown option.

The reverse also fails. Bend 1 could not parse the typed port in section 6; it stopped at the first parameter with `expected: Variable name`.

## 4. Add types: `if` is the next error

Adding types and Bend 2's `(expr : U32)` operator syntax is not enough:

```python
import Base

def Sum(+start: U32, +target: U32) -> U32:
  if U32.is_eq(start, target):
    start
  else:
    ...
```

Bend 2 stopped at the end of the `if` line with `expected : '='`. The [Bend 2.0.41 guide](https://github.com/bendlang/bend/blob/v2.0.41/guide/GUIDE.md#recursion-and-termination) says there is no `if` syntax yet and suggests matching on `True{}` and `False{}` instead.

The same section adds a second constraint: a `match` inspects a parameter, never a computed value. You cannot write `match U32.is_eq(start, target):`. We passed the comparison in as a `Bool` parameter called `same`, computed by the caller. The `+` before `start` and `target` lets the function use them more than once; Bend 2 values are otherwise used at most once.

## 5. Midpoint recursion fails the termination check

With `if` replaced, the file parses. It is then rejected by the termination check:

```python
import Base

def Sum(same: Bool, +start: U32, +target: U32) -> U32:
  match same:
    case True{}:
      start
    case False{}:
      +half = ((start + target) / 2 : U32)
      left right = Sum(U32.is_eq(start, half), start, half) Sum(U32.is_eq((half + 1 : U32), target), (half + 1 : U32), target)
      (left + right : U32)
```

```text
- expected : a call smaller than Sum(False{}, start, target) (arguments are read left to right: each passed unchanged until one shrinks)
- observed : Sum(U32.is_eq(start, U32.div(U32.add(start, target), 2)), start, U32.div(U32.add(start, target), 2))
```

Bend 2 accepts a recursive call only when, reading left to right, an argument is a smaller piece of its parameter, obtained through pattern matching. A computed midpoint is a new number, not a piece of `start` or `target`, so the checker cannot see that the range shrinks. Bend 1 ran the same recursion without complaint.

The `left right = f(a) g(b)` line is Bend 2's parallel call. It replaces the two separate `left =` and `right =` lines of the Bend 1 version, which needed no marking: the Bend 1 README says that if your code can run in parallel, it will.

## 6. Two working ports

**Option A: mark the def `@unsafe`.** Put `@unsafe` before `def Sum` and add an `IO` entry point:

```python
def main() -> IO(Unit):
  do IO<Unit>:
    IO.print(U32.show(Sum(False{}, 1, 1000000)))
```

`bend sum.bend` printed `1784293664` and exited 0. `bend sum.bend --check-only` exited 1:

```text
SOME PROOFS FAIL
Error: 2 defs rely on unsafe or foreign code:
defs that depend on @unsafe: Sum, main
```

That is acceptable for a quick experiment. It also means nothing in the file that depends on `Sum` can be part of a passing proof.

**Option B: count levels with a `Nat` argument.** Give the recursion a value that does shrink. Each split halves the range, and 2^20 is larger than 1,000,000, so 20 levels are enough:

```python
import Base

# fuel counts the levels left; 20 levels cover 1..1,000,000 (2^20 > 10^6)
def Sum(+fuel: Nat, same: Bool, +start: U32, +target: U32) -> U32:
  match fuel same:
    case 0n _:
      start
    case 1n+p True{}:
      start
    case 1n+p False{}:
      +half = ((start + target) / 2 : U32)
      +next = (half + 1 : U32)
      left right = Sum(p, U32.is_eq(start, half), start, half) Sum(p, U32.is_eq(next, target), next, target)
      (left + right : U32)

def main() -> IO(Unit):
  do IO<Unit>:
    IO.print(U32.show(Sum(20n, False{}, 1, 1000000)))
```

Here `fuel` comes first and each call passes `p`, its smaller piece, so the check accepts it. On Bend 2.0.41:

| Command | Result |
| --- | --- |
| `bend sum.bend` | `1784293664`, exit 0 |
| `bend sum.bend --check-only` | `ALL PROOFS CHECK`, exit 0 |
| `bend sum.bend --verdict` | `ALL PROOFS CHECK`, exit 0 |
| `bend sum.bend -o sum`, then `./sum +RTS --threads 1`, `2` and `4` | `1784293664` each time |

As a small check, `Sum(4n, False{}, 1, 10)` printed `55`. The port writes `1000000` without underscores because Bend 2 rejected `1_000_000` with `expected : a numeric literal`.

The [CPU parallelism guide](/blog/bend-2-cpu-parallelism) covers the next step: checking that a parallel split computes the same thing as a sequential one before you trust it.

## 7. Why the two answers differ, and the fuel trap

The answers differ only in number width. A one-line test makes it visible: Bend 1 printed `0` for `16777215 + 1`; Bend 2 printed `16777216` for `(16777215 + 1 : U32)`. `U32` wraps later, at 2^32, which is why the port printed `1784293664`, or `500000500000 % 2**32`.

Bend 2 has no 64-bit integer. Its [README limitations](https://github.com/bendlang/bend/blob/v2.0.41/README.md#limitations) list `Nat`, `U32` and `F32` as the only number types, and say compiled `Nat` arithmetic stops the program if a result exceeds 2^48−1. The true sum is well below that, so we changed `start`, `target` and the arithmetic in Option B to `Nat`: `(start + target) / 2n : Nat`, `Nat.is_eq`, `Nat.show`, and `Sum(20n, False{}, 1n, 1000000n)`. That version printed `500000500000` from `bend sum.bend` and from a native build at two threads, and passed `--check-only` and `--verdict`.

So a ported program that "works" can still print a different number from the tutorial it came from, and the tutorial's number may itself be a wrapped one. Before you call a port correct, compute the expected answer some other way and decide which type you meant.

The fuel version has its own trap. With `19n` instead of `20n`, the program still ran, exited 0 and printed `151865856`. When the levels run out, the `0n` case returns `start`, so a range that still holds two numbers counts only its first. A Python model of the same recursion gave the same wrong value, so this is the program's fault, not the compiler's. If you use fuel, derive it from the input size, and test a case small enough to add by hand.

## 8. How to spot a Bend 1 tutorial

Check these before copying code from a blog post, video or older repository. Each one is a Bend 1 marker that failed, or does not exist, on Bend 2.0.41 in our tests or in its guide:

- `cargo install hvm` or `cargo install bend-lang` in the setup.
- `bend run-c`, `run-rs`, `run-cu`, `gen-c` or `gen-cu`.
- `def main():` or any `def` without `-> Type`.
- `if`/`else`, `switch`, or a `bend x = 0:` loop with `fork`. On Bend 2 the [Bend 1 guide's tree example](https://github.com/bendlang/bend/blob/17e3cfe4e85f9011333954a922dfb1cc89135213/GUIDE.md) stopped on `def main():`, as in section 3.
- `u24`, `i24` or `f24`, or numbers written with underscores.
- Speedups described as interactions per second (`ITRS`, `MIPS`). Bend 1's `-s` flag printed them; the [BendRT design document](https://github.com/bendlang/bend/blob/v2.0.41/bend2/docs/BendRT/main.typ) says Bend 2's runtime has no interaction nets.

A `.bend` extension or the name "Bend" tells you nothing on its own. The [introduction to Bend 2 projects](/blog/bend-programming-language) has more on that difference, and the [Awesome Bend](/projects/awesome-bend/) listing collects packages and learning material with version notes.

## Where to start with Bend 2

If you came from Bend 1, start with the current guide rather than porting files line by line: `bend guide` prints the one bundled with your compiler. Then:

- Try Bend 2 in a browser with the [Bend 2 pocket workshop](/projects/bend-2-pocket-workshop/), no install needed.
- Read the [CPU parallelism guide](/blog/bend-2-cpu-parallelism) before trusting a parallel split.
- Write your first law with the [proof workflow guide](/blog/bend-2-proof-workflow).
- Browse [projects built with Bend 2](/) to see what typed, terminating code looks like at larger sizes.

**FAQ**

**Can Bend 2 run Bend 1 programs?** No. In our tests it stopped at the first untyped `def`. The official Bend 2 README lists this under its [limitations](https://github.com/bendlang/bend/blob/v2.0.41/README.md#limitations): Bend 1 programs and HVM do not carry over.

**Is HVM2 the same as Bend 2?** No. HVM2 is the runtime Bend 1 installs with `cargo install hvm`. Its "2" refers to HVM, not to Bend 2.

**Does Bend 2 still parallelize recursion automatically?** Not implicitly. You write parallel calls as `a b = f(x) g(y)`, and the guide asks you to keep the two sides roughly balanced.
