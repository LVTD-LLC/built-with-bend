---
title: "Bend 2 Command-Line Tool: Arguments, Exit Codes, Build"
description: "Build a command-line tool in Bend 2: read arguments, return exit codes and compile a native program. We wrote the same tool in plain Bend, shake and bend-cli."
published_at: 2026-12-29
author: Built with Bend
keywords: [Bend 2 CLI, Bend 2 command line arguments, compile Bend, IO.args, shake, bend-cli]
topics: [Bend 2, Command line, Libraries]
---

**`IO.args` gives a Bend 2 program its command-line arguments, `IO.die` stops it with an exit code, and `bend tool.bend -o tool` compiles it to a native program.** For one or two options, that is all you need. For more, use a library: [bend-cli](https://github.com/viridale/bend-cli) or [shake](/projects/shake/).

We wrote the same small tool all three ways on Bend 2.0.41 and ran each one with the same 32 sets of arguments. The tool prints a text one or more times:

```bash
say hi --times 2 --upper
```

```text
HI
HI
```

| | Plain Bend | shake 0.10.0.0 | bend-cli 0.3.1.0 |
| --- | --- | --- | --- |
| Lines, without blank ones | 91 | 46 | 32 |
| `--times=3`, `-n3`, `-un 2` | You write it | Yes | Yes |
| `--` before a text such as `-5` | You write it | Yes | Yes |
| Suggests `--times` for `--tmes` | You write it | Yes | Yes |
| Checks that a value is a number | You write it | You write it | Yes |
| The same option given twice | Up to you; ours uses the last | Refused, unless you allow it | Uses the last |
| `say hi --help` | Up to you; ours shows help | **Refused** | Shows help |
| Time to build | 5 s | 7 s | 34 s |
| Time to run from source | 2.1 s | 0.4 s | 2.1 s |
| Program size | 153 KB | 419 KB | 1.9 MB |

**Our pick is bend-cli** for a tool other people will use, because it checks numbers and answers `--help` in more places. Pick shake if build time or program size matters more to you. It built in a fifth of the time and made a program less than a quarter of the size.

## Read the arguments

`IO.args` returns a list of words. The first word is the program itself, so your own arguments start at the second. Save this as `count.bend`:

```text
import Base

def total.go(xs: List<String>, n: Nat) -> Nat:
  match xs:
    case Nil{}:
      n
    case _ <> rest:
      total.go(rest, 1n+n)

def main() -> IO(Unit):
  do IO<Unit>:
    args : List<String> <- IO.args()
    IO.print(Nat.show(total.go(args, 0n)))
```

```bash
bend count.bend -- a "b c" --x
```

It prints `4`: the program, `a`, `b c` and `--x`.

**Put `--` before your arguments when you run a `.bend` file.** Without it, `bend` reads the options itself. `bend say.bend hi --times 2` stopped with `bend: unknown option --times`, and `bend say.bend hi --help` printed the help for `bend`, not for our tool. A compiled program does not need the `--`.

## Write it in plain Bend

Keep the part that reads the words separate from the part that prints. `parse` below turns words into one `Step` and does nothing else, so you can test it without running the tool. Make a folder called `plain` and save this in it as `say.bend`:

```text
import Base

type Step is Data:
  Say{times: Nat, upper: Bool, text: Maybe<&2, String>}
  Help{}
  Wrong{why: String}

def usage() -> String:
  "usage: say [--upper] [--times <N>] <TEXT>"

# ---- turn the words into one Step, touching nothing outside ----

def set.times(got: Maybe<&2, Nat>, s: Step) -> Step:
  match got s:
    case Some{n} Say{_, upper, text}:
      Say{n, upper, text}
    case None{} Say{_, _, _}:
      Wrong{"--times needs a whole number"}
    case _ other:
      other

def set.upper(s: Step) -> Step:
  match s:
    case Say{times, _, text}:
      Say{times, True{}, text}
    case other:
      other

def set.text(dash: Bool, +w: String, s: Step) -> Step:
  match dash s:
    case True{} Say{_, _, _}:
      Wrong{"unknown option " ++ w}
    case False{} Say{times, upper, None{}}:
      Say{times, upper, Some{w}}
    case False{} Say{_, _, Some{_}}:
      Wrong{"one <TEXT> only; put quotes around it"}
    case _ other:
      other

def finish(s: Step) -> Step:
  match s:
    case Say{_, _, None{}}:
      Wrong{"missing <TEXT>"}
    case other:
      other

def parse.go(words: List<&2, String>, s: Step) -> Step:
  match words:
    case Nil{}:
      finish(s)
    case "--help" <> _:
      Help{}
    case "--upper" <> rest:
      parse.go(rest, set.upper(s))
    case "--times" <> Nil{}:
      Wrong{"--times needs a whole number"}
    case "--times" <> (n <> rest):
      parse.go(rest, set.times(Nat.read(n), s))
    case +w <> rest:
      parse.go(rest, set.text(String.starts_with(w, "-"), w, s))

def parse(words: List<&2, String>) -> Step:
  parse.go(words, Say{1n, False{}, None{}})

# ---- act on the Step ----

def shout(upper: Bool, text: String) -> String:
  match upper:
    case True{}:
      String.to_upper(text)
    case False{}:
      text

def output(times: Nat, upper: Bool, text: String) -> String:
  String.repeat(shout(upper, text) ++ "\n", times)

def run(s: Step) -> IO(Unit):
  match s:
    case Say{times, upper, Some{text}}:
      IO.write(output(times, upper, text))
    case Say{_, _, None{}}:
      IO.exit(2)
    case Help{}:
      IO.print(usage())
    case Wrong{why}:
      IO.die(Unit, 2, "say: " ++ why ++ "\n" ++ usage())

# IO.args gives use-once words; this copy can be reused
def reusable(xs: List<String>) -> List<&2, String>:
  match xs:
    case Nil{}:
      Nil{}
    case w <> rest:
      w <> reusable(rest)

# the first word is the program itself, so drop it
def words(args: List<String>) -> List<&2, String>:
  match args:
    case Nil{}:
      Nil{}
    case _ <> rest:
      reusable(rest)

def main() -> IO(Unit):
  do IO<Unit>:
    args : List<String> <- IO.args()
    run(parse(words(args)))
```

```bash
bend say.bend -- hi --times 2 --upper
```

Four things are easy to miss:

- **`match` can compare text.** `case "--upper" <> rest` matches a list whose first word is `--upper`.
- **`String.starts_with` takes the text first**, then the start you are looking for.
- **`Nat.read` returns `None` for bad input.** `x`, `-1` and an empty string all gave our error message.
- **`String.to_upper` changes only the letters A to Z.** `žluť` came out as `žLUť`.

This version does not accept short options, `--times=2` or `--`. You can add each one, but that is the work a library saves you.

## Return the right exit code

Scripts look at the exit code to see if a tool worked: 0 means yes, anything else means no.

- **`IO.die(Unit, 2, "message")`** writes the message to standard error and exits with 2. Many tools use 2 for wrong arguments.
- **`IO.exit(2)`** exits with 2 and prints nothing.
- **`IO.print_err("message")`** writes to standard error and continues.
- **Reaching the end of `main`** exits with 0.

Print results with `IO.print` or `IO.write`, which use standard output. `IO.print` adds a new line at the end and `IO.write` does not. Then `say hi > out.txt` saves the result, and an error still appears on the screen.

Bend also reports output it could not write. With standard output sent to a full disk (`/dev/full` on Linux), all three tools printed `bend: a short write on a standard stream` and exited with 1.

## Compile it to a native program

```bash
bend say.bend -o say
./say hi --times 2
```

This needs clang 14 or newer. Without clang, `bend` stops and prints the install command for Debian, Ubuntu and macOS. The ending of the output name decides what you get. For example, `-o say.js` writes JavaScript, `-o say.c` writes C, and a name with no ending gives a native program. Our `say.js` gave the same answers under Node 24.

**Compile a tool you plan to use.** Each run of `bend say.bend` took about 2 seconds for the plain version. The compiled one started and finished in about 1 millisecond, and so did the two library versions.

**Check the target machine before you copy the program there.** A program built on Linux still uses the system's C library. Ours, built on Debian 13, needs glibc 2.38 or newer. To support an older Linux, build it on that older system.

Compiled Bend programs also have options of their own, for example to limit the number of threads. They go between two markers, `+RTS` and `-RTS`, and your tool never sees them:

```bash
./say +RTS --threads 1 -RTS hi
```

This also means that `say -- +RTS` does not print `+RTS`. `say --RTS +RTS` does.

## Use bend-cli for a complete tool

[bend-cli](https://github.com/viridale/bend-cli) needs Bend 2.0.41 or newer. You describe each option with the same text you would write in a help page. Make a new folder called `cli` and save this in it as `app.bend`:

```text
import Base
import cli@0.3.1.0/cli.bend as Cli

type Say is Data:
  Say{times: Nat, upper: Bool, text: String}

def cli() -> Cli.Cmd:
  Cli.cmd("say", "Print a text one or more times", [
    Cli.version("1.0.0"),
    Cli.arg("-u, --upper", "Print in capitals", []),
    Cli.arg("-n, --times <N>", "How many times", [Cli.as_nat(), Cli.default("1")]),
    Cli.arg("<TEXT>", "What to print", []),
  ])

def decode(+m: Cli.Matches) -> Cli.Dec(Say):
  do Cli.Dec<Say>:
    times : Nat <- Cli.nat(m, "times")
    upper : Bool <- Cli.flag(m, "upper")
    text : String <- Cli.str(m, "text")
    return Say{times, upper, text}

def shout(upper: Bool, text: String) -> String:
  match upper:
    case True{}:
      String.to_upper(text)
    case False{}:
      text

def plan(+t: Cli.Term, s: Say) -> Cli.Ran:
  match s:
    case Say{times, upper, text}:
      Cli.Ran{0, String.repeat(shout(upper, text) ++ "\n", times), ""}
```

And this, in the same folder, as `main.bend`:

```text
import Base
import ./app.bend as App
import cli@0.3.1.0/run.bend as Run

def main() -> IO(Unit):
  Run.planned(~App.Say, ~App.decode, ~App.plan, App.cli())
```

```bash
bend main.bend -o say
./say --times x hi
```

```text
error: invalid value 'x' for '--times <N>': expected a whole number from 0 to 281474976710655

Usage: say [OPTIONS] <TEXT>

For more information, try '--help'.
```

`plan` returns the exit code, the output and the error text as one value, `Cli.Ran`. Nothing is printed until the library does it. The library can also write shell completions and man pages, which we did not test.

The cost is the build. It took 32 to 37 seconds each time on our server, against 5 for plain Bend. While you are changing the code, run it with `bend main.bend -- hi`, which took 2 to 3 seconds.

## Use shake for a faster build

[shake](/projects/shake/) takes a list of options and hands back what it found. Make a new folder called `shake` and save this in it as `say.bend`:

```text
import Base
import shake@0.10.0.0/main.bend as Shake

def spec() -> Shake.Cli:
  Shake.app("say", "Print a text one or more times.", Some{"1.0.0"}, [
    Shake.flag("upper", Some{"u"}, Some{"upper"}, "Print in capitals"),
    Shake.opt("times", Some{"n"}, Some{"times"}, "How many times", False{},
      Some{"1"}, []),
    Shake.pos("text", "What to print", True{}, None{}, []),
  ], [])

def value(+m: Shake.Matched, +name: String) -> String:
  Maybe.default(&2, String, Shake.get(m, name), "")

def shout(upper: Bool, text: String) -> String:
  match upper:
    case True{}:
      String.to_upper(text)
    case False{}:
      text

# shake hands every value back as text, so the number is ours to check
def say(times: Maybe<&2, Nat>, line: String) -> IO(Unit):
  match times:
    case Some{n}:
      IO.write(String.repeat(line ++ "\n", n))
    case None{}:
      IO.die(Unit, 2, "say: --times needs a whole number")

def refuse(ver: Maybe<&2, String>, +e: Shake.ParseErr) -> IO(Unit):
  match ver:
    case Some{text}:
      IO.print(text)
    case None{}:
      IO.die(Unit, 2, String.trim_end(Shake.err_text(spec(), e)))

def failed(ask: Maybe<&2, List<&2, String>>, +e: Shake.ParseErr) -> IO(Unit):
  match ask:
    case Some{path}:
      IO.write(Shake.help(spec(), path))
    case None{}:
      refuse(Shake.version_of(spec(), e), e)

def run(got: Result<&2, &2, Shake.ParseErr, Shake.Matched>) -> IO(Unit):
  match got:
    case Done{+m}:
      say(Nat.read(value(m, "times")), shout(Shake.on(m, "upper"), value(m, "text")))
    case Fail{+e}:
      failed(Shake.help_path(e), e)

def main() -> IO(Unit):
  do IO<Unit>:
    words : List<&2, String> <- Shake.argv()
    run(Shake.parse(spec(), words))
```

```bash
bend say.bend -o say
./say hi --times 2
```

Two differences can surprise your users:

- **`--help` works only before the first text, and not after a mistake.** `say --upper --help` shows the help, but `say hi --help` stops with `unexpected argument '--help' found`. This is [a rule in shake's specification](https://github.com/Emerging-Patterns/shake/blob/07fa64b96995853b2ffe96d109610d9eb86d9ea8/docs/SPEC.md), not a bug.
- **The word `help` is taken.** `say help` shows the help page instead of printing `help`. `say -- help` prints it.

Values come back as text, so check numbers yourself, as `say` does here with `Nat.read`.

## Read piped input

We found no function in Bend's standard library for standard input. On Linux you can open it as a file. Save this as `up.bend`:

```text
import Base

def finish(got: File & Result<&1, &1, U32 & String, String>) -> IO(String):
  (file, result) = got
  do IO<String>:
    File.close(file)
    text : String <- IO.pass(String, result)
    return text

def stdin(max: U32) -> IO(String):
  do IO<String>:
    file : File <- IO.try(File, File.open("/dev/stdin", "r"))
    got : File & Result<&1, &1, U32 & String, String> <- File.read(file, max)
    finish(got)

def main() -> IO(Unit):
  do IO<Unit>:
    text : String <- stdin(1000000)
    IO.write(String.to_upper(text))
```

```bash
bend up.bend -o up
echo "a b" | ./up
```

This prints `A B`. It also waited for input that arrived a second late.

**The number in `stdin(1000000)` is a hard limit, counted in bytes.** We piped in 3,000,000 bytes and got 1,000,000 back, with no error and exit code 0. Set it above the largest input you expect, and remember that a letter such as `é` takes two bytes. The [file I/O guide](/blog/bend-2-file-io) explains opening, reading and closing in more detail. We did not try this on macOS.

## Test the arguments with laws

Because `parse` only turns words into a value, you can state what it must return. Save this as `LAWS.bend` in the `plain` folder:

```text
import Base
import ./say.bend as Say

law reads_every_option:
  {Say.parse(["hi", "--times", "3", "--upper"])
    == Say.Say{3n, True{}, Some{"hi"}} : Say.Step}

law refuses_a_typo:
  {Say.parse(["--tmes", "3", "hi"])
    == Say.Wrong{"unknown option --tmes"} : Say.Step}

law help_wins_over_a_typo:
  {Say.parse(["--tmes", "--help"]) == Say.Help{} : Say.Step}
```

And this as `PROOF.bend`, also in `plain`:

```text
import Base
import ./LAWS.bend as Laws

def Laws.reads_every_option():
  {==}

def Laws.refuses_a_typo():
  {==}

def Laws.help_wins_over_a_typo():
  {==}
```

```bash
bend PROOF.bend
```

The first line it prints is `ALL PROOFS CHECK`. The second suggests `--verdict`, a stricter check that we did not run here. When we changed one law to expect the wrong answer, the check failed and exited with 1, so you can run it in CI. These laws are examples, like unit tests: each covers one set of arguments. To prove a rule for every input, start with [your first Bend 2 law and proof](/blog/bend-2-proof-workflow).

bend-cli can go one step further. `Cli.invoke` returns the exit code and the exact text the tool would print, so a law can cover both. Save this as `LAWS.bend` in the `cli` folder and prove it the same way:

```text
import Base
import ./app.bend as App
import cli@0.3.1.0/cli.bend as Cli

law definition_is_sound:
  {Cli.check(~App.Say, ~App.decode, App.cli()) == [] : List<&2, Cli.Problem>}

law prints_twice:
  {Cli.invoke(~App.Say, ~App.decode, ~App.plan, App.cli(), Cli.host(80n),
    ["hi", "--times", "2"]) == Cli.Ran{0, "hi\nhi\n", ""} : Cli.Ran}
```

`Cli.check` looks for mistakes in the definition itself, such as reading an option that does not exist. Both laws passed.

## Next steps

- [Bend 2 JSON](/blog/bend-2-json) has a program that reads a JSON file named on the command line.
- [Bend 2 packages](/blog/bend-2-package-imports) explains imports such as `shake@0.10.0.0` and how to pin them.
- [snap](/projects/snap/) runs other programs from Bend, if your tool needs to call one.
- [Bend 2 developer tools](/category/tools/) lists tools that people have already built.

**How we tested.** December 29, 2026, on one shared Linux x64 server with 12 cores, Bend 2.0.41 and clang 19. Build times are the middle of three runs, and start-up time is the middle of 60. We did not test macOS, and we did not run the two libraries' own proofs. Sources: [the Bend 2.0.41 guide](https://github.com/bendlang/bend/blob/v2.0.41/guide/GUIDE.md), [bend-cli at 5d7f6c2](https://github.com/viridale/bend-cli/tree/5d7f6c27aa8df046bb012d86bfb46cc75ce79067) and [shake at 07fa64b](https://github.com/Emerging-Patterns/shake/tree/07fa64b96995853b2ffe96d109610d9eb86d9ea8).
