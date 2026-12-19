---
title: "Bend 2 Custom Effects: Call C and JavaScript"
description: "Write a Bend 2 custom effect with C and JavaScript twins, link your own C library and keep proofs passing. Tested on Bend 2.0.41, including the errors you will hit."
published_at: 2026-12-16
updated_at: 2026-12-19
author: Built with Bend
keywords: [Bend 2 custom effects, Bend 2 FFI, call C from Bend, Bend io_eff, Bend foreign effects]
topics: [Bend 2, C, JavaScript, Effects]
---

**A Bend 2 custom effect is how Bend code calls into C or JavaScript.** You declare a def whose type is `IO(R)` and whose body is two imports: a `.c` file for native builds and a `.js` file for the JavaScript side. Each file registers a host function with `io_eff(CID(Name), ...)`. That is the whole mechanism, and it is how every effect in Bend's own Base library is built, according to the official [EFFECTS.md for Bend 2.0.41](https://github.com/bendlang/bend/blob/v2.0.41/guide/EFFECTS.md).

The syntax is short; the pitfalls show up only when you run it. In our tests on Bend 2.0.41:

- **A program that imports a custom effect fails `--check-only` and `--verdict` with exit code 1**, even when no law touches the effect. Keep laws in files that do not import one.
- **`bend file.bend -o file` cannot link your C library.** It runs a fixed clang command. Emit the C with `-o file.c` and run clang yourself.
- **The C side receives UTF-8 bytes. A JavaScript twin that walks `charCodeAt` does not.** In our hash example, both sides agreed on ASCII strings and disagreed on `"é"` until we encoded the JavaScript string as UTF-8.

The official EFFECTS.md opens with a note that an AI wrote it from the runtime's source and a human will revise it later. Everything below was run, apart from the catalog project section, which is based on source reading.

**Checked December 16, 2026:**

- Bend **2.0.41** Linux x64 from the [official release](https://github.com/bendlang/bend/releases/tag/v2.0.41). The archive's SHA-256, `dd76436bd4f9fca944ca3a9afe5c4bfeb1d0049ec82186f174da470ffb73e25b`, matched the published digest.
- Debian clang 19.1.7 and Node.js 24.22.1. Bun was not installed.
- We repeated the hash example with Bend 2.0.40 and got the same results.
- Not tested: macOS, Bun, GPU programs, graphical windows or audio.

These are Bend 2 instructions. The earlier HVM-based Bend is a different toolchain; the [language introduction](/blog/bend-programming-language) explains the split. If your code was written for Bend 1, start with the [Bend 1 vs Bend 2 comparison](/blog/bend-1-vs-bend-2): the Bend 2 compiler does not parse Bend 1 files.

## Do you need a custom effect?

| You want to | Use | Why |
| --- | --- | --- |
| Read the clock, a file, a socket, the environment or a child process | Base's effects | Check Base first: `bend base IO`, `bend base File`, `bend base TCP` or `bend base Process` |
| Call a C library, or a system call Base does not wrap | A custom effect | The `.c` twin is spliced into your program's C source |
| Call your pure Bend functions from Node or a page | `-o file.mjs`, not an effect | That is the opposite direction; see the [JavaScript boundary guide](/blog/bend-2-javascript) |
| Prove something about the host function | Not possible | The [Bend 2.0.41 guide](https://github.com/bendlang/bend/blob/v2.0.41/guide/GUIDE.md#io-and-concurrency) says only the event loop runs effects, "so proofs, termination and the GPU never touch host code" |

Base covers more than the clock in the official example suggests. `bend base IO.now` shows that Base already has `IO.now() -> IO(Nat)`, backed by the same two clocks. The official `Clock.now` is a teaching example, not a missing feature.

## 1. Run the official clock effect

Save the example from EFFECTS.md as three files in one directory. `main.bend` declares the effect and uses it:

```text
import Base

def Clock.now() -> IO(U32):
  import "./clock.c"
  import "./clock.js"

def main() -> IO(Unit):
  do IO<Unit>:
    t : U32 <- Clock.now()
    IO.print("ms: " ++ U32.show(t))
```

`clock.c` defines the native host function and registers it when the program starts:

```c
Term clock_now_run(Env e, Term* f, IoWork* w) {
  return (Term)(uint32_t)(io_tick() / 1000000ull);
}

static void __attribute__((constructor)) clock_now_use(void) {
  io_eff(CID(Clock.now), clock_now_run);
}
```

`clock.js` registers the JavaScript twin:

```js
function clock_now() {
  return Math.floor(performance.now()) >>> 0;
}

io_eff(CID(Clock.now), clock_now);
```

You never write the effect's id yourself. The compiler replaces `CID(Clock.now)` on each side: with a numeric constant, `CID_Clock_now`, in the generated C, and with the def's name, `"Clock.now"`, in the generated JavaScript.

Run it three ways:

```bash
bend main.bend                   # type-check and run; uses clock.js (see section 4)
bend main.bend -o main && ./main # native binary; uses clock.c
bend main.bend -o main.js && node main.js
```

Our three runs printed `ms: 513`, `ms: 2985957700` and `ms: 69`. The numbers are supposed to differ. EFFECTS.md explains that the C side reads `CLOCK_MONOTONIC`, which on Linux counts from boot, while `performance.now()` counts from process start. Our native value matched the machine's uptime, read from `/proc/uptime` a moment later, of about 34.6 days. Only the difference between two readings means the same thing on every lane. A `U32` count of milliseconds also wraps after 2³² ms, about 49.7 days, which is one reason to prefer Base's `Nat`-valued `IO.now` for real timing.

The guide uses `bun main.js` for the JavaScript build. Node ran this example because `clock.js` uses only standard JavaScript. A twin that loads a native library through `bun:ffi` needs Bun.

## 2. Wrap a function from your own C library

The fixed build command is fine until your `.c` calls code that lives somewhere else. We wrapped a tiny static library to show the failure and the fix. `fnv.c` implements the 32-bit FNV-1a hash, with the offset basis `0x811C9DC5` (2166136261) and prime `0x01000193` (16777619) from the [FNV specification draft](https://datatracker.ietf.org/doc/html/draft-eastlake-fnv):

```c
#include <stddef.h>
#include <stdint.h>

uint32_t fnv1a32(const unsigned char* p, size_t n) {
  uint32_t h = 2166136261u;
  for (size_t i = 0; i < n; i += 1) {
    h ^= p[i];
    h *= 16777619u;
  }
  return h;
}
```

Build it as `libfnv.a`:

```bash
clang -std=c11 -O2 -c fnv.c -o fnv.o
ar rcs libfnv.a fnv.o
```

The effect's C twin, `hash.c`, takes the `String` argument with `io_cstr`, which returns a `malloc`ed copy that the effect must free:

```c
#include <stdint.h>
#include <stdlib.h>

uint32_t fnv1a32(const unsigned char* p, size_t n);

Term hash_fnv1a_run(Env e, Term* f, IoWork* w) {
  u64   len  = 0;
  char* text = io_cstr(e, f[0], &len);
  uint32_t h = fnv1a32((const unsigned char*)text, (size_t)len);
  free(text);
  return (Term)h;
}

static void __attribute__((constructor)) hash_fnv1a_use(void) {
  io_eff(CID(Hash.fnv1a), hash_fnv1a_run);
}
```

`main.bend` declares `Hash.fnv1a` and hashes four strings:

```text
import Base

def Hash.fnv1a(s: String) -> IO(U32):
  import "./hash.c"
  import "./hash.js"

def show(+s: String) -> IO(Unit):
  do IO<Unit>:
    h : U32 <- Hash.fnv1a(s)
    IO.print(s ++ " " ++ U32.show(h))

def main() -> IO(Unit):
  do IO<Unit>:
    show("")
    show("a")
    show("foobar")
    show("é")
```

The native build below does not need `hash.js` yet; section 3 writes it. `show` uses its argument twice, once for the hash and once for the output. Our first draft wrote `s: String`, and the checker refused it with `s (consumed more than once)`. The `+` marks the value as reusable; the guide's [quantities section](https://github.com/bendlang/bend/blob/v2.0.41/guide/GUIDE.md#quantities) explains why.

The usual build fails at link time:

```text
$ bend main.bend -o main
/usr/bin/ld: .../main-e38e11.o: in function `hash_fnv1a_run':
main.c:(.text+0x21): undefined reference to `fnv1a32'
clang: error: linker command failed with exit code 1 (use -v to see invocation)
Error: clang failed to build main
```

The EFFECTS.md section on [building the C yourself](https://github.com/bendlang/bend/blob/v2.0.41/guide/EFFECTS.md#building-the-c-yourself) gives the command `bend` runs, which needs clang 14 or newer. Add your library after the C file:

```bash
bend main.bend -o main.c
clang -std=c11 -O3 main.c -lpthread -lm libfnv.a -o main
./main
```

The binary printed the expected hashes. We checked them against an independent FNV-1a implementation in Python over each string's UTF-8 bytes:

| Input | Python, UTF-8 bytes | Native binary |
| --- | --- | --- |
| `""` | 2166136261 | 2166136261 |
| `"a"` | 3826002220 | 3826002220 |
| `"foobar"` | 3214735720 | 3214735720 |
| `"é"` | 513665217 | 513665217 |

For a shared system library, the same section says to add `-lfoo` after the C file. Either way, a library missing from the build machine stops the build with a link error like the one above. A binary linked to a shared library also refuses to start on a machine without that library. The [catalog projects below](#projects) include one that loads its libraries at runtime instead.

## 3. Make the JavaScript twin hash the same bytes

`bend main.bend` and `-o main.js` use the `.js` twin, so it has to compute the same answer. Our first twin looked plausible:

```js
function hash_fnv1a(s) {
  let h = 2166136261;
  for (let i = 0; i < s.length; i += 1) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h >>> 0;
}

io_eff(CID(Hash.fnv1a), hash_fnv1a);
```

It matched the native binary on the first three strings and returned **1812687940** for `"é"`. The cause is the string's representation. The JavaScript side receives a JavaScript string, and [`charCodeAt` returns UTF-16 code units](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/charCodeAt). The C side receives UTF-8. In the emitted `main.c`, `io_cstr` is a macro over `io_cbuf`, whose comment reads "A String as UTF-8 or a List as bytes". `é` is one UTF-16 code unit but two UTF-8 bytes.

Do not keep that version. Save this one as `hash.js`. It encodes the string first with [`TextEncoder`, which produces UTF-8](https://developer.mozilla.org/en-US/docs/Web/API/TextEncoder):

```js
function hash_fnv1a(s) {
  const bytes = new TextEncoder().encode(s);
  let h = 2166136261;
  for (const b of bytes) {
    h ^= b;
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h >>> 0;
}

io_eff(CID(Hash.fnv1a), hash_fnv1a);
```

With that twin, `bend main.bend`, `node main.js` and the native binary all printed 513665217 for `"é"`.

The general lesson applies to any effect that takes text: **put at least one non-ASCII input in the test you run on every lane.** An ASCII-only test would have passed both versions of this twin.

## 4. Keep laws out of files that import custom effects

Run the checker on the working hash program and it refuses:

```text
$ bend main.bend --check-only
SOME PROOFS FAIL
Error: 3 defs rely on unsafe or foreign code:
defs that depend on foreign effects: Hash.fnv1a, show, main
```

The exit code was 1, and `--verdict` reported the same failure for the clock example. Using only Base's effects is different: a control program that called `IO.now` and `IO.print` printed `ALL PROOFS CHECK` and exited 0. `bend main.bend` still ran the hash program without a warning, so a passing run is not evidence that a file checks.

The fix is structural. We split the program into three files. `host.bend` holds only the effect declaration:

```text
import Base

def Hash.fnv1a(s: String) -> IO(U32):
  import "./hash.c"
  import "./hash.js"
```

`label.bend` holds a pure function and a law about it. The law's type is the equality, and `{==}` proves it because both sides compute to the same term:

```text
import Base

def label(s: String, h: U32) -> String:
  s ++ " " ++ U32.show(h)

def label_empty(h: U32) -> {label("", h) == " " ++ U32.show(h) : String}:
  {==}
```

`main.bend` imports both as modules and does the IO:

```text
import Base
import ./host.bend as host
import ./label.bend as label

def show(+s: String) -> IO(Unit):
  do IO<Unit>:
    h : U32 <- host.Hash.fnv1a(s)
    IO.print(label.label(s, h))

def main() -> IO(Unit):
  do IO<Unit>:
    show("")
    show("a")
    show("foobar")
    show("é")
```

| Command | Result |
| --- | --- |
| `bend label.bend --check-only` | `ALL PROOFS CHECK`, exit 0 |
| `bend label.bend --verdict` | `ALL PROOFS CHECK`, exit 0 |
| `bend main.bend --check-only` and `--verdict` | `SOME PROOFS FAIL`, exit 1, naming `host.Hash.fnv1a`, `show` and `main` |
| `bend main.bend` and the native build | Same hashes as before |

We also tried a file that imports `host.bend` but never calls it. It still failed `--check-only`, naming only `host.Hash.fnv1a`, and the checker printed a hint: "no law or proof uses these defs. Move them to a file this proof does not import, and the proofs will check." The import alone is enough to fail the check.

If your project gates CI on `--check-only` or `--verdict`, run that gate on the law files, never on the file that wires in effects. The [proof workflow guide](/blog/bend-2-proof-workflow) covers what each of those two checks establishes.

## Error messages we triggered

| What we did | Message | Fix |
| --- | --- | --- |
| Kept only `import "./hash.c"`, then ran `bend main.bend` | `a foreign def without a .js import: Hash.fnv1a` | Add the JavaScript twin, or build natively only |
| Kept only `import "./hash.js"`, then built natively | `no .c import: Hash.fnv1a` | Add the C twin |
| Misspelled the name inside `CID(...)` in `hash.c` | `CID(Hash.fnv1) names no constructor or def` | Use the def's full name. The C file was not emitted |
| Built with `-o hash.js` or `-o hash.c` | `-o hash.js is a file the program reads, or a directory` | Choose another output name. Our effect files were unchanged |
| Built natively with an external library | ``undefined reference to `fnv1a32'`` | Emit `-o main.c` and link with clang |
| Used a `String` parameter twice | `s (consumed more than once)` | Mark it reusable with `+s` |

Each failure stopped the build or run with a non-zero exit code, before it could produce a wrong answer. The wrong-answer case in this guide, the UTF-16 twin, produced no error at all.

<span id="projects"></span>

## How catalog projects use custom effects

These directory projects declare their own effects. We read their source at the latest commit on December 16, 2026, linked below, but did not build or run them for this guide.

- **Loading C libraries at runtime:** [bend-kit](/projects/bend-kit/)'s zlib package wraps libz, libzstd and brotli. Its [effect file](https://github.com/paymog/bend-kit/blob/d3edf254d4db0864aab56dcbf3ca709d20eb19e2/zlib/effs/zlib.c) loads them with `dlopen` instead of linking them, and the [package source](https://github.com/paymog/bend-kit/blob/d3edf254d4db0864aab56dcbf3ca709d20eb19e2/zlib/native.bend) documents that a decoder fails with `ENOENT` when its library is missing. That avoids the custom clang step in section 2, but a missing library now shows up as an error result when the program runs. Its JavaScript twins use `bun:ffi`. The [package README](https://github.com/paymog/bend-kit/blob/d3edf254d4db0864aab56dcbf3ca709d20eb19e2/zlib/README.md) keeps the pure codec, laws and proofs free of foreign effects and states that "the proofs do not cover native effects."
- **Reading straight into an array:** [bend-ml](/projects/bend-ml/)'s binary-read package reads model weights with `pread` directly into an `Array<F32>`'s cells, and its C file refuses to compile on a big-endian host. Its [README](https://github.com/nuxyel/bend-ml/blob/29a866545c20127ea5d93b165f928cfef99262ca/binary-read/README.md) says `--verdict` fails for any file that imports it, "used or not," and that an earlier version read through a runtime binding that Bend 2.0.40 removed.
- **A pure core with an IO shell:** [beads_bend](/projects/beads_bend/) is an unreleased, in-progress port of an issue tracker. Its [README](https://github.com/Dicklesworthstone/beads_bend/blob/6432a09bbdc0d810da1f59e4a0ff0f82037c90ac/README.md) says there is no release or binary yet and that the port has not been through its parity gate. The port uses six custom effects for arguments, the working directory, stdin, file removal, exit and wall-clock time. It keeps the core and the shell in separate files so that `PROOF.bend` imports only the core. It also golden-tests the native single-thread, native eight-thread and JavaScript lanes, and pins Bend 2.0.20. The checker message it records for 2.0.20, "All terms check, but N defs rely on unsafe or foreign code," differs from the `SOME PROOFS FAIL` we saw on 2.0.41, so check the behavior of the version you pin.

The bend-ml note matches a warning at the end of EFFECTS.md: the C side uses the runtime's internals, a release may rename any of them, and "there is no ABI promise." Rebuild and rerun your effects after every Bend update. For more projects, browse the [library category](/?category=libraries) or the [developer tools category](/?category=tools).

## Checklist before you ship a custom effect

1. **Check Base first.** Run `bend base IO`, `bend base File`, `bend base TCP` or `bend base Process` and look for an existing effect before writing C.
2. **Write both twins, or decide not to.** A missing `.js` breaks `bend file.bend`; a missing `.c` breaks native builds. Both errors appear before anything runs.
3. **Choose how the library is found.** Link it with your own clang command, or load it at runtime and return a clear failure when it is absent.
4. **Free what you take.** `io_cstr` returns a copy the effect owns. EFFECTS.md documents the ownership rules for handles and work buffers.
5. **Test the same inputs on every lane**, including non-ASCII text and boundary values, and compare the outputs exactly.
6. **Keep laws away from custom-effect imports**, and run `--check-only` or `--verdict` on the law files.
7. **Record the Bend version and rebuild on every update.** There is no ABI promise for the C side.

Effects that use files should also follow the cleanup rules in the [file I/O walkthrough](/blog/bend-2-file-io). Built a Bend 2 library with its own effects? [Submit it to the directory](/submit/).
