---
title: "Bend 2 JSON: Five Parsers Tested on the Same Files"
description: "Bend 2 has no built-in JSON. We ran five parser libraries on the same files: what each accepts, how fast it is, and a program to read your own JSON."
published_at: 2026-12-26
updated_at: 2026-12-30
author: Built with Bend
keywords: [Bend 2 JSON, Bend parse JSON, Bend 2 JSON parser, ezjson, bend-kit json]
topics: [Bend 2, JSON, Libraries]
---

**Bend 2 has no JSON parser in its standard library, so you import one. Start with [ezjson](/projects/ezjson/) for most programs, and use the strict parser in [bend-kit](/projects/bend-kit/) when the JSON comes from strangers.**

We found five JSON libraries among the projects in our directory and gave them all the same files. All five read ordinary JSON correctly. They disagree about broken input, repeated keys and large files:

| Library | Install | Pick it for | Watch out for |
| --- | --- | --- | --- |
| [ezjson](/projects/ezjson/) 1.5.0.0 | Hub import | Simple helpers for reading values, plus pretty printing | Printing deeply nested data is very slow |
| [bend-kit](/projects/bend-kit/) json 0.8.0.0 | Hub import | Speed, a nesting limit, refusing repeated keys | Alpha release; text comes back as bytes, not `String` |
| [bend_json](/projects/bend_json/) | Copy the file | One small file, with a round trip proved for every value | No licence file |
| [bend-json](/projects/bend-json/) 1.1.0.0 | Hub import | Matching the output of Haskell’s aeson | Accepts some invalid JSON |
| [Bend2-libs](/projects/bend2-libs/) | Copy the file | Many documents at once on a GPU | No function to look up a key, no licence file |

To copy a library, save its file ([`json.bend`](https://github.com/gramrconsulting/bend_json/blob/124176e10905431efd3c82e955c71d66be3fd3e9/json.bend) for bend_json, [`libs/JSON.bend`](https://github.com/qasimkamran/Bend2-libs/blob/898440de9c1084636d5d578ac134707fc77ae79e/libs/JSON.bend) for Bend2-libs) next to your program and write `import ./json.bend as Json`, using the name you saved. With no licence file, ask the author before you publish code that includes it.

**Checked December 26, 2026** with the official Bend **2.0.41** Linux x64 release and Debian clang 19.1.7. We did not test macOS, a GPU or JavaScript output.

## Read a JSON file

Save this as `order.json`:

```json
{
  "id": 12345678901234567890,
  "customer": "Šárka",
  "items": [
    {"name": "notebook", "qty": 3, "price": 2.50},
    {"name": "pen", "qty": 10, "price": 0.80}
  ]
}
```

This program prints the customer and adds up the quantities. Save it as `order.bend`:

```text
import Base
import ezjson@1.5.0.0/main.bend as Json
import ezjson@1.5.0.0/src/value.bend as Value

# ---- add up "qty" over the items ----

def add(qty: Maybe<&2, U32>, sum: Maybe<&2, U32>) -> Maybe<&2, U32>:
  match qty sum:
    case Some{q} Some{s}:
      Some{(q + s : U32)}
    case _ _:
      None{}

def total(items: List<&2, Value.Json>, sum: Maybe<&2, U32>) -> Maybe<&2, U32>:
  match items:
    case Nil{}:
      sum
    case item <> rest:
      total(rest, add(Json.as_u32(Json.get(item, "qty")), sum))

# ---- turn each answer into text ----

def customer(got: Maybe<&2, String>) -> String:
  match got:
    case Some{name}:
      name
    case None{}:
      "missing, or not a string"

def quantity(got: Maybe<&2, U32>) -> String:
  match got:
    case Some{n}:
      U32.show(n)
    case None{}:
      "an item has no whole-number qty"

def report(got: Maybe<&2, Value.Json>) -> String:
  match got:
    case None{}:
      "not valid JSON"
    case Some{+doc}:
      "customer: " ++ customer(Json.as_str(Json.get(doc, "customer")))
        ++ "\nitems: " ++ quantity(total(Json.items(Json.get(doc, "items")), Some{0}))

# ---- read the file named on the command line ----

def path.of(got: Maybe<&1, String>) -> String:
  match got:
    case Some{p}:
      p
    case None{}:
      "order.json"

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
    IO.print(report(Json.parse(text)))
```

Run it. Bend downloads ezjson the first time:

```bash
bend order.bend
```

```text
customer: Šárka
items: 13
```

For your own file, pass its path: `bend order.bend other.json`. To build a native program, use `bend order.bend -o order`. To add options such as `--help`, see [how to build a command-line tool in Bend 2](/blog/bend-2-command-line-tool).

### How it handles bad data

- **`Json.parse`** returns `None` when the text is not valid JSON. `report` turns that into a message.
- **`Json.get`** returns JSON `null` when a key is missing. It does not stop the program. Use `Json.has` when you need to tell a missing key from a real `null`.
- **`Json.as_str` and `Json.as_u32`** return `None` when the value has another type. `as_u32` accepts only plain digits, so `3.0` and `1e3` also give `None`. A customer of `7` printed `missing, or not a string`, and a quantity of `1.5` printed `an item has no whole-number qty`.
- **A missing `items` list counts as 0 items**, because `Json.items` gives an empty list for anything that is not an array.

`report`, `customer` and `quantity` are separate functions for a reason. Bend can only `match` on a parameter or part of one. If you write `match Json.parse(text):` directly, you get:

```text
a match cannot scrutinize a computed value: give it its own def
```

### Two limits to change

`File.read(file, 1000000)` reads at most 1,000,000 bytes and gives no warning when the file is longer. The JSON is then cut off in the middle, so our 1.2 MB test file printed `not valid JSON`. Raise the number if your files are bigger.

`U32` holds whole numbers up to 4,294,967,295. `as_u32` returns `None` for anything larger, but adding two valid quantities can still go past the limit and wrap around to a small number. Our test of 4,294,967,295 plus 1 printed 0.

## Write JSON

Build a value and print it. The library adds the quotes and escapes:

```text
def reply(name: String, count: U32) -> Value.Json:
  Json.obj([
    ("customer", Json.str(name)),
    ("count", Json.num(U32.show(count))),
    ("tags", Json.arr([Json.str("new"), Json.null()]))])
```

`Json.print(reply("Ann \"A\" Lee", 13))` gives:

```json
{"customer":"Ann \"A\" Lee","count":13,"tags":["new",null]}
```

`Json.pretty` prints the same data over several lines. Numbers go in as text, and text that is not a valid JSON number becomes `null`. `Json.num("1,5")` did that without an error.

## What each library accepts

We gave each library 26 small files. They all refused trailing commas, comments, single quotes, `NaN`, a missing closing quote, two documents in one file, an empty file, and a byte order mark at the start. These are the differences that matter most:

| Input | ezjson | bend-kit | bend_json | bend-json | Bend2-libs |
| --- | --- | --- | --- | --- | --- |
| `[01]` (invalid) | Refuses | Refuses | Refuses | **Accepts** | Refuses |
| A raw tab inside a string (invalid) | Refuses | Refuses | Refuses | **Accepts** | Refuses |
| `"\ud800"`, half of a character pair (allowed, but unsafe) | Refuses | Replaces with `�`; its strict parsers refuse | Replaces | Replaces | Replaces |
| Which `a` you get from `{"a":1,"a":2}` (allowed, but discouraged) | First | **Last** | First | First | No lookup |

**Repeated keys matter if two programs read the same message.** If one checks the first `a` and the other uses the last, they act on different values. JavaScript and Python both keep the last. ezjson keeps the first.

**Numbers keep their digits in all five.** `12345678901234567890` and `2.50` came back exactly as written, where JavaScript would round the first one. bend_json and bend-json do tidy exponents: `1E+05` becomes `1e05`. In ezjson, read such a number with `as_num`, which gives you its text.

## Use the strict parser for untrusted input

bend-kit has a parser that refuses repeated keys and anything nested deeper than a limit you choose. This one accepts 64 levels and refuses 65:

```text
import Base
import bend-kit-json@0.8.0.0/json.bend as Json
import bend-kit-bytes@0.4.0.0/bytes.bend as Bytes
import bend-kit-encoding@0.6.0.0/encoding.bend as Encoding

def text(got: Maybe<&1, Json.Val>) -> String:
  match got:
    case Some{Json.Str{bytes}}:
      Encoding.utf8.decode(bytes)
    case _:
      "missing, or not a string"

def customer(got: Maybe<&1, Json.Val>) -> String:
  match got:
    case Some{doc}:
      text(Json.get(doc, "customer"))
    case None{}:
      "refused"

def parse(body: String) -> Maybe<&1, Json.Val>:
  Json.parse.strict.unique.bytes(Json.utf8(body), 64)

def main() -> IO(Unit):
  do IO<Unit>:
    IO.print(customer(parse("{\"customer\": \"Šárka\"}")))
    IO.print(customer(parse("{\"customer\": \"A\", \"customer\": \"B\"}")))
```

It prints `Šárka`, then `refused`. Use the name with `unique` in it: `Json.parse.strict.bytes` limits nesting and refuses half pairs, but it accepts repeated keys.

Strings are UTF-8 bytes in this library. Turn them into text with `Encoding.utf8.decode`. `Bytes.to_string` looks like the right function, but it makes one character per byte and gave us `Å Ã¡rka`.

## Speed and size

We parsed a list of 40,000 user records (6.3 MB) and printed it back. These are medians of seven runs of the native programs on one shared Linux server, so compare the rows and don’t treat them as a promise:

| Library | Time | Memory |
| --- | --- | --- |
| bend-kit | 0.40 s | 135 MB |
| bend_json | 0.58 s | 163 MB |
| bend-json | 0.62 s | 157 MB |
| Bend2-libs | 1.18 s | 250 MB |
| ezjson | 1.60 s | 376 MB |

Reading and printing the file without parsing it took 0.11 s and 104 MB. Bend2-libs is built to spread many documents over a GPU, and this test uses one document on a CPU.

**Build a native program for big files.** With plain `bend file.bend`, Bend2-libs stopped with `memory fault (machine stack overflow?)` on a 153 KB file. ezjson and bend_json handled a 1.5 MB file but crashed the same way on the 6.3 MB one. bend-kit and bend-json handled both. All five handled 6.3 MB as native programs.

**Don’t print deeply nested data with ezjson.** At 10,000 nested arrays, printing took about 1 second. At 20,000 it took 4, and at 50,000 it took 26. Parsing the same 50,000 levels took 0.02 seconds, so the parser is not the problem. Normal data is nowhere near that deep, but a stranger can send it. Limit the size of what you accept if you print it back.

## What the proofs cover

All five projects include laws about their own code. We ran each main proof file with `--check-only`:

- **ezjson, bend_json and bend-json pass** on Bend 2.0.41. bend_json proves that printing any value and parsing it again gives the same value. ezjson proves nearly the same: the printed text must be under about 4.29 billion characters, and half of a character pair comes back as `�`. bend-json lists that law as [not done yet](https://github.com/hhefesto/bend-json/blob/c0b524a0ab06c8231082dcf45401f9799698af0f/README.md).
- **bend-kit’s json proofs pass on 2.0.40 but stop on 2.0.41.** The error is in a package it imports, and comes from [a change to `Nat.div`](/blog/bend-2-formal-verification#nat-div-fix) that broke many proofs. The parser itself still builds and runs.
- **Bend2-libs’ full proof file fails on both versions**, in proofs for its encryption code. We took those out of a copy, and the JSON and URL proofs passed on both. They include a round trip for any JSON value.

We did not run `--verdict`, Bend’s second check with a separate kernel.

## Next steps

- [Bend 2 file I/O](/blog/bend-2-file-io) explains opening, reading and closing the file.
- [Bend 2 HTTP server](/blog/bend-2-http-server) shows where a JSON request body would come from.
- [Bend 2 databases](/blog/bend-2-database) compares SQLite, Postgres and key-value projects for keeping the data.
- [Bend 2 packages](/blog/bend-2-package-imports) covers hub imports and how to pin a version.
- [All Bend 2 libraries](/category/libraries/) lists parsers for other formats, such as [eztoml](/projects/eztoml/) for TOML.

**Sources.** The commits we tested: [ezjson](https://github.com/Emerging-Patterns/ezjson/tree/b554875974d9aae2799b364ff3208b861668a75b), [bend-kit](https://github.com/paymog/bend-kit/tree/ab3b63fdcb7f508aa93db56b6779c98194f5382a/json), [bend_json](https://github.com/gramrconsulting/bend_json/tree/124176e10905431efd3c82e955c71d66be3fd3e9), [bend-json](https://github.com/hhefesto/bend-json/tree/c0b524a0ab06c8231082dcf45401f9799698af0f) and [Bend2-libs](https://github.com/qasimkamran/Bend2-libs/tree/898440de9c1084636d5d578ac134707fc77ae79e). The JSON rules are in [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259).
