---
title: "Advent of Code in Bend 2: Read, Solve, Check"
description: "Solve Advent of Code in Bend 2 without crashing on your input: a tested starter program, sample answers as laws, and three 2026 repositories to read."
published_at: 2026-12-24
author: Built with Bend
keywords: [Bend 2 Advent of Code, Advent of Code Bend, Bend 2 read input, Bend 2 split lines, Bend 2 parse text]
topics: [Bend 2, Advent of Code, Text parsing]
---

**To solve Advent of Code in Bend 2, read your input from a file, split it with a tail-recursive function, and write the sample's answer as a law.** Bend then checks your solution against the sample every time you run the proof file.

The first two steps matter more than they look. We tried the obvious shortcuts on Bend 2.0.41, and both broke at sizes a real puzzle input can reach:

| Shortcut | Worked at | Failed at |
| --- | --- | --- |
| Paste the input into the source as one string, then build with `-o` | 6,000 characters | 6,500 characters |
| Split a file with `String.lines`, using `bend day.bend` | 28,000 characters | 30,000 characters |

These are results from our machine, not fixed limits. The starter program below avoids both.

**Checked December 24, 2026** with the official Bend **2.0.41** Linux x64 release and Debian clang 19.1.7. We did not test macOS, a GPU or the `--verdict` proof kernel. Our example puzzle and its inputs are made up, because Advent of Code [asks people not to copy its puzzle text or inputs](https://adventofcode.com/2026/about).

## Why pasted input fails

A string literal is the quickest way to get data into a program. `bend day.bend` and `--check-only` accepted a 30,000-character literal in our test. Building a native program did not:

```text
Error: the machine stack overflowed (a deep recursion, or a literal too large to expand)
```

This is easy to hit in real code. [Advent of Code in Bend 2](/projects/advent-of-code-in-bend-2/) keeps each day's data in a Bend module. Eight of its twelve days run with `bend` or pass its checker but stopped with this error when we built them with `-o`. Seven of those eight hold a literal of more than 6,800 characters. We cut the Day 1 literal from 8,019 characters to 2,000 in a copy, and that build succeeded.

So keep the sample in the source if you like, and read the real input from a file.

## Why `String.lines` fails on a long file

[`String.lines` calls `String.split`](https://github.com/bendlang/bend/blob/v2.0.41/bend2/base.bend#L2399-L2407), which calls itself once per character and builds the result on the way back. Each character waits on the stack. We gave it files of three-digit numbers, one per line:

| File size | `String.lines` with `bend day.bend` | `String.lines` in a native build | Tail-recursive split, both ways |
| --- | --- | --- | --- |
| 20 KB | works | works | works |
| 80 KB | `memory fault (machine stack overflow?)` | works | works |
| 2 MB | `memory fault (machine stack overflow?)` | works | works |

Raising the shell's stack limit to 64 MB did not rescue the 80 KB run.

`String.lines` also returns one extra, empty line when the file ends with a newline, as most do. Our 100-line file came back as 101 lines. If you turn a missing number into 0, that empty line becomes a 0 you never had.

The fix is a function that carries its result along and calls itself last. JosePedroDias wrote one for [Advent of Code 2026 in Bend](/projects/advent-of-code-2026-in-bend-josepedrodias/) after [several days each needed it](https://github.com/JosePedroDias/aoc-bend-2026/blob/0179e7564f52c4379a219164a2773779c00313f9/lib/text.bend). The version below follows the same idea.

## A starter program you can reuse

The made-up puzzle: each line names a tree and an amount. Part 1 is the total. Part 2 is the largest amount. Save this as `day.bend`:

```text
import Base

# ---- text to lines, without a deep stack ----

def line.add(cur: List<&2, Char>, out: List<&2, String>) -> List<&2, String>:
  match cur:
    case Nil{}:
      out
    case _:
      String.from_list(List.reverse(&2, Char, cur)) <> out

def lines.go(s: String, cur: List<&2, Char>, out: List<&2, String>) -> List<&2, String>:
  match s:
    case SNil{}:
      line.add(cur, out)
    case SCon{'\n', t}:
      lines.go(t, Nil{}, line.add(cur, out))
    case SCon{c, t}:
      lines.go(t, c <> cur, out)

def lines(s: String) -> List<&2, String>:
  List.reverse(&2, String, lines.go(s, Nil{}, Nil{}))

# ---- one line to one number ----

def amount.of(parts: List<&2, String>) -> Maybe<&2, U32>:
  match parts:
    case _ <> n <> Nil{}:
      U32.read(n)
    case _:
      None{}

def amount(line: String) -> Maybe<&2, U32>:
  amount.of(String.split(String.trim(line), ' '))

# ---- both answers in one pass ----

type Answer is Data:
  Answer{total: U32, most: U32}
  BadLine{number: U32}

def add(got: Maybe<&2, U32>, n: U32, acc: Answer) -> Answer:
  match got acc:
    case Some{+v} Answer{total, most}:
      Answer{(total + v : U32), U32.max(most, v)}
    case None{} Answer{_, _}:
      BadLine{n}
    case _ BadLine{first}:
      BadLine{first}

def solve.go(xs: List<&2, String>, +n: U32, acc: Answer) -> Answer:
  match xs:
    case Nil{}:
      acc
    case x <> rest:
      solve.go(rest, (n + 1 : U32), add(amount(x), n, acc))

def solve(s: String) -> Answer:
  solve.go(lines(s), 1, Answer{0, 0})

def show(a: Answer) -> String:
  match a:
    case Answer{total, most}:
      "part 1: " ++ U32.show(total) ++ "\npart 2: " ++ U32.show(most)
    case BadLine{n}:
      "no amount on line " ++ U32.show(n)

# ---- read the file named on the command line ----

def path.of(got: Maybe<&1, String>) -> String:
  match got:
    case Some{p}:
      p
    case None{}:
      "sample.txt"

def finish(got: File & Result<&1, &1, U32 & String, String>) -> IO(String):
  (file, result) = got
  do IO<String>:
    File.close(file)
    text : String <- IO.pass(String, result)
    return text

def read(path: String) -> IO(String):
  do IO<String>:
    file : File <- IO.try(File, File.open(path, "r"))
    got : File & Result<&1, &1, U32 & String, String> <- File.read(file, 1000000)
    finish(got)

def main() -> IO(Unit):
  do IO<Unit>:
    args : List<String> <- IO.args()
    text : String <- read(path.of(List.get(&1, String, args, 1n)))
    IO.print(show(solve(text)))
```

Create a sample and run it:

```bash
printf 'oak 12\nelm 7\nash 20\n' > sample.txt
bend day.bend
```

```text
part 1: 39
part 2: 20
```

For your own input, pass the path. Build a native program when a day gets slow:

```bash
bend day.bend input.txt
bend day.bend -o day
./day input.txt
```

A generated file of 20,000 lines (178 KB) gave the right total and maximum both ways. It took about 0.4 seconds with `bend` and 0.01 seconds as a native program.

### Read it from the bottom up

If Bend is new to you, start at `main` and follow the data:

- **`main`** takes the second command-line argument, or `sample.txt` when there is none, and reads that file.
- **`lines`** walks the text one character at a time. `cur` holds the current line and `out` holds the finished ones. Both are built back to front, because adding to the front of a list is cheap, and each is reversed once at the end.
- **`solve.go`** takes one line per step. Its recursive call is the last thing it does, so 20,000 lines need no more stack than three.
- **`add`** keeps the first bad line it meets and ignores everything after it.

Two bits of notation cause most first-day errors. A variable in Bend [may be used once](https://github.com/bendlang/bend/blob/v2.0.41/guide/GUIDE.md), and a `+` in front, as in `+n`, lets you use it again. Without that `+`, our program stopped with `n (consumed more than once)`. The `&2` in `List<&2, String>` says the same about the items in a list.

Bend also has no `if`. You match on a value, and the value has to be a parameter or come from a pattern. That is why small helpers such as `amount.of` and `path.of` exist: each one receives a computed value so that it can match on it.

### Change it for your puzzle

Change three things:

1. **`amount`** turns one line into the value you need. `String.split` is fine here, because one line is short.
2. **`Answer` and `add`** hold what you carry from line to line.
3. **`File.read`'s limit** is 1,000,000 bytes here. Raise it if your input is larger.

`BadLine` is worth keeping. A puzzle input you have misread should stop with a line number, not count as 0. The number skips blank lines, because `lines` drops them.

## When blank lines separate groups

Some puzzles use a blank line to end one group and start the next. For those, keep the blank lines. Add this function above `lines.go`:

```text
def line.keep(cur: List<&2, Char>, out: List<&2, String>) -> List<&2, String>:
  String.from_list(List.reverse(&2, Char, cur)) <> out
```

In the `case SCon{'\n', t}` branch of `lines.go`, call `line.keep` instead of `line.add`. Leave the other call alone, so a newline at the end of the file still adds nothing. Then add these below `lines`:

```text
def group.add(cur: List<&2, String>, out: List<&2, List<&2, String>>) -> List<&2, List<&2, String>>:
  match cur:
    case Nil{}:
      out
    case _:
      List.reverse(&2, String, cur) <> out

def groups.put(line: String, cur: List<&2, String>, out: List<&2, List<&2, String>>) -> List<&2, String> & List<&2, List<&2, String>>:
  match line:
    case SNil{}:
      (Nil{}, group.add(cur, out))
    case _:
      (line <> cur, out)

def groups.go(xs: List<&2, String>, st: List<&2, String> & List<&2, List<&2, String>>) -> List<&2, List<&2, String>>:
  match xs st:
    case Nil{}, (cur, out):
      List.reverse(&2, List<&2, String>, group.add(cur, out))
    case x <> rest, (cur, out):
      groups.go(rest, groups.put(x, cur, out))

def groups(s: String) -> List<&2, List<&2, String>>:
  groups.go(lines(s), (Nil{}, Nil{}))
```

`groups("oak 1\nelm 2\n\nash 3\n")` gives `[["oak 1", "elm 2"], ["ash 3"]]`. We checked that as a law, along with a text that has blank lines at the start, at the end and two in a row. Those make no empty groups.

## Pick a number type before you start

| Type | Largest value | Past the limit |
| --- | --- | --- |
| `U32` | 4,294,967,295 | Adding 1 gives 0, with no error |
| `Nat` | 281,474,976,710,655 as text for `Nat.read` | `Nat.read` returns `None` |

`U32` has no negative numbers: `0 - 1` gave 4,294,967,295. `U32.read` returned `None` for `-5`, `+5`, an empty string and 4294967296. In the starter program each of those becomes a `BadLine`, which is what you want. If your input has signs, take the sign off first and keep it separately.

Puzzle totals often pass the `U32` limit. `Nat` gives you more room, and JosePedroDias [built a 64-bit integer from two `U32` values](https://github.com/JosePedroDias/aoc-bend-2026/blob/0179e7564f52c4379a219164a2773779c00313f9/lib/big.bend) for four of its days.

## Turn the sample into a law

Every puzzle gives you a sample and its answer. In Bend you can state that as a law. Save this as `LAWS.bend`:

```text
import Base
import ./day.bend as Day

law the_sample_answers:
  {Day.solve("oak 12\nelm 7\nash 20\n") == Day.Answer{39, 20} : Day.Answer}

law a_bad_line_is_reported:
  {Day.solve("oak 12\nelm\nash 20\n") == Day.BadLine{2} : Day.Answer}
```

And this as `PROOF.bend`:

```text
import Base
import ./LAWS.bend as Laws

def Laws.the_sample_answers():
  {==}

def Laws.a_bad_line_is_reported():
  {==}
```

`bend PROOF.bend` printed `ALL PROOFS CHECK`. When we changed the expected total to 38, it named the law that failed and showed both values:

```text
- expected : day.Answer{39, 20}
- observed : day.Answer{38, 20}
Location: Laws.the_sample_answers
```

The note under the error says the left side of the law is "expected". Here that is the value your code computed.

These laws test two inputs. They do not show that the solution is right for every input. For that you need a law with a variable in it, which the [proof workflow guide](/blog/bend-2-proof-workflow) covers.

## A routine for each day

1. Copy the starter into a new folder, and save the puzzle's sample as `sample.txt`.
2. Write the sample's answer as a law before you solve anything. It fails, and that is your target.
3. Change `amount`, `Answer` and `add` until `bend PROOF.bend` passes.
4. Run `bend day.bend input.txt`. If it reports a bad line, open that line before you change any code.
5. When part 2 arrives, add its sample answer as a second law. The first one tells you if part 1 breaks while you work.
6. If a run takes more than a few seconds, build with `-o` before you look for a faster method.

Day 1 of 2026 asks how often each number appears. For counting like that, Bend's `Map` returns a default you choose when a key is missing, and the [map lookup guide](/blog/bend-2-map-lookup) shows how to tell that default from a stored value.

## Three 2026 repositories to read

We cloned each one on December 24 and ran it on Bend 2.0.41. We did not submit answers or compare them with the official ones.

| Repository | What is in it | What we saw |
| --- | --- | --- |
| [JosePedroDias](/projects/advent-of-code-2026-in-bend-josepedrodias/) at [`0179e75`](https://github.com/JosePedroDias/aoc-bend-2026/tree/0179e7564f52c4379a219164a2773779c00313f9) | All 12 days, written by an AI agent the author directed. Laws for each day, shared helpers and a drawing library. | All 12 built and ran on their samples. All 12 proof files passed. Day 7 part 2 reports its sample as unresolved. |
| [fjouault](/projects/advent-of-code-in-bend-2/) at [`5223158`](https://github.com/fjouault/AdventOfCodeInBend2/tree/522315857086fdae39ba5198177dd45770924afc) | All 12 days. The author says the solutions and libraries were written without AI. Reusable grids, sets, maps and parsers. | Four days built with `-o`; eight hit the literal limit above. |
| [larok00](/projects/advent-of-bend-2026-larok00/) at [`84f1057`](https://github.com/larok00/advent-of-bend-2026/tree/84f1057b3b2c70d2570e6b2fc10206f639529214) | Day 1 only, written with AI. It counts two halves of the input separately and proves laws about the counting. | Ran on our copy of the sample, and its proof file passed. |

Start with JosePedroDias to see how samples become laws, and with fjouault for code a person wrote by hand. The larok00 proof is the one to open if you want laws that go beyond the sample.

One more listing, [Advent of Code Day 12 in Bend](/projects/advent-of-code-day-12-in-bend/), is written in Bend 1. That is a different language, and its code will not run on Bend 2. See the [Bend 1 vs Bend 2 comparison](/blog/bend-1-vs-bend-2).

## Errors we hit

| Message | Cause | Fix |
| --- | --- | --- |
| `the machine stack overflowed (... a literal too large to expand)` | A long string literal in a native build | Read the data from a file |
| `memory fault (machine stack overflow?)` | `String.lines` on a long file under `bend day.bend` | Use a tail-recursive split, or build with `-o` |
| `a def whose body is implemented before the def is used` | Two functions that call each other | Merge them into one, and pass the state along |
| `n (consumed more than once)` | Used a variable twice | Write `+n` where it is declared |
| `No such file or directory` | Wrong path, or running from another folder | Pass the path as an argument |

Before you publish your own repository, add `input.txt` to `.gitignore`. Then [submit it to the directory](/submit/), or read the [file I/O guide](/blog/bend-2-file-io) if a puzzle needs more than one read.
