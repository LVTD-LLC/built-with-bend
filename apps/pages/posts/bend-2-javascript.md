---
title: "Bend 2 From JavaScript: What Crosses the Boundary"
description: "Compile Bend 2 functions to an ES module, call them from Node and bundle a page. Tested checks for numbers, Booleans, arrays and deep recursion."
published_at: 2026-12-09
updated_at: 2026-12-23
author: Built with Bend
keywords: [Bend 2 JavaScript, Bend 2 ES module, Bend mjs, Bend page bundle, call Bend from JavaScript]
topics: [Bend 2, JavaScript, Web]
---

**You can call Bend 2 from JavaScript without a separate compiler toolchain.** `bend file.bend -o file.mjs` writes an ES module containing the file's non-IO definitions, plus prefixed copies of the definitions it imports. `bend file.bend -o file.js` writes a whole program that starts at `main`. `bend page.html -o dist` bundles a web page whose script imports a `.bend` file. All three are listed in the [Bend 2.0.40 guide's tooling section](https://github.com/bendlang/bend/blob/v2.0.40/guide/GUIDE.md#tooling).

The commands are one line each; the surprises are in what crosses between Bend and JavaScript. On December 9, 2026, we ran the examples below with Bend 2.0.40 and Node.js 24.22.1 on Linux x64. A few results are worth knowing before you put a Bend module behind a JavaScript interface: wrong Boolean shapes are accepted, arrays are modified in place, and a recursive function that works natively can run out of JavaScript stack.

These are Bend 2 instructions, not instructions for the earlier HVM-based Bend. The [language and project introduction](/blog/bend-programming-language) explains the difference. For code written for Bend 1, the [Bend 1 vs Bend 2 port](/blog/bend-1-vs-bend-2) shows what has to change first.

## Choose the JavaScript path

| Your goal | Use | Watch for |
| --- | --- | --- |
| Call pure functions from Node or your bundler | `bend calc.bend -o calc.mjs` writes one default-exported object | Imported files' definitions are exported too, with prefixed names |
| Run a program with `main` under Node | `bend main.bend -o main.js` writes a complete script | Deep non-tail recursion can exhaust the stack |
| Put Bend in a static page | `bend index.html -o dist` writes HTML plus a module chunk | Unused definitions stayed in our bundle |
| Get named exports and TypeScript types | [bend-emit](/projects/bend-emit/) adds `.d.mts` declarations | A third-party tool layered on Bend's output |

One limit applies to every row. The guide states that [the JavaScript target runs sequentially](https://github.com/bendlang/bend/blob/v2.0.40/guide/GUIDE.md#parallelism): parallel calls and GPU calls do not become parallel work in Node or a browser. Use a native build when the point of the code is CPU or GPU execution; the [CPU parallelism guide](/blog/bend-2-cpu-parallelism) has a native check for that.

## Build an ES module and import it

Save this as `calc.bend`. It holds two versions of the same sum so that we can compare them later, plus a string function.

```text
import Base

def square(+x: U32) -> U32:
  (x * x : U32)

def sum_squares(+n: Nat) -> U32:
  match n:
    case 0n:
      0
    case 1n+p:
      (square(U32.from_nat(1n+p)) + sum_squares(p) : U32)

def sum_squares_acc(+n: Nat, acc: U32) -> U32:
  match n:
    case 0n:
      acc
    case 1n+p:
      sum_squares_acc(p, (acc + square(U32.from_nat(1n+p)) : U32))

def greet(name: String) -> String:
  "Hello, " ++ name
```

The `+` before `n` matters. Our first draft used `n: Nat`, and the checker rejected it with `p (consumed more than once)`, because the successor case uses the number twice. Bend's [quantities section](https://github.com/bendlang/bend/blob/v2.0.40/guide/GUIDE.md#quantities) explains the reusable marker.

Check it, then write the module:

```bash
bend calc.bend --check-only
bend calc.bend -o calc.mjs
```

Our check printed `ALL PROOFS CHECK` and `Use --verdict for mathematical validity.` This file states no laws, so that line confirms that the types, quantities and termination checked; it proves nothing about the sums. Now import the module from `use.mjs`:

```js
import calc from "./calc.mjs";

console.log(Object.keys(calc));
console.log(calc.greet("Node"));
console.log(calc.square(12), calc.square(70000));
console.log(calc.sum_squares(10));
console.log(calc.sum_squares_acc(3)(100));
```

`node use.mjs` printed:

```text
[ 'square', 'sum_squares', 'sum_squares_acc', 'greet' ]
Hello, Node
144 605032704
385
114
```

Three details are visible already. The module has a **default export**, an object keyed by Bend name, not named exports. `square(70000)` returned `605032704`, which is 4,900,000,000 modulo 2³²: `U32` arithmetic wraps in JavaScript as it does in Bend. And the wrappers accept partial application: `sum_squares_acc(3)` returned a function, and passing `100` completed the call (100 + 9 + 4 + 1). The ordinary two-argument call, `sum_squares_acc(3, 100)`, returns the same `114`; the later examples use that form.

## Check what crosses the boundary

The [guide's IO section](https://github.com/bendlang/bend/blob/v2.0.40/guide/GUIDE.md#io-and-concurrency) gives the rules in one paragraph: JavaScript can call every non-IO definition, constructors are written as `{$: "Name", field: value}`, a `Nat` is a number, and values cross without a copy. We tested what those rules mean at the edges. Save a second file, `shapes.bend`:

```text
import Base

def bump(a: Array<U32>, i: U32) -> Array<U32>:
  a[i] <- 99

def pick(ok: Bool, +a: U32, b: U32) -> Maybe<U32>:
  match ok:
    case True{}:
      Some{(a / b : U32)}
    case False{}:
      None{}
```

Build it with `bend shapes.bend -o shapes.mjs`, then call both modules with deliberately awkward inputs. Our results:

| Call from JavaScript | Result | What it tells you |
| --- | --- | --- |
| `calc.sum_squares(-1)` or `calc.sum_squares(2.5)` | Throws the string `bend: expected a Nat host number: an integer from 0 to 2^53` | `Nat` parameters are validated at entry |
| `calc.square(-1)`, `calc.square(2.5)`, `calc.square("4")` | `1`, `4`, `16` | `U32` parameters were not validated; `2.5` was truncated to `2` and `"4"` converted |
| `shapes.pick(true, 10, 0)` | `{"$":"Some","value":0}` | `U32` division by zero gave `0`, not an exception |
| `shapes.pick(true, 10, 2)` | `{"$":"Some","value":5}` | Returned constructors use the documented `$` shape |
| `shapes.pick(false, 10, 2)` | `{"$":"None"}` | A `Bool` is a JavaScript boolean |
| `shapes.pick({$: "False"}, 10, 2)` | `{"$":"Some","value":5}` | The constructor-shaped “false” was treated as true, silently |
| `shapes.bump(xs, 1)` with `xs = [1, 2, 3, 4]` | Returned `xs` itself; `xs` became `[1, 99, 3, 4]` | Arrays are passed by reference and written in place |
| `shapes.bump(original.slice(), 1)` | `original` stayed `[1, 2, 3, 4]` | Copy first if the caller keeps the array |

The Boolean row is the one most likely to cause a quiet bug. The guide's constructor rule invites you to pass `{$: "False"}`. For `Bool`, that object is truthy, and the generated code tests truthiness. The [bend-emit README](https://github.com/nohzafk/bend-emit/blob/387bed27441751e252a82b124f8fc3b8fb7fc6b1/README.md) lists the same mapping, `Bool` to `boolean`, in its type table, which is one reason to generate declarations rather than hand-write calls.

The array rows confirm documented behavior rather than a quirk: the guide says an `Array` argument “is the caller's own array, updated in place, so copy it first if you keep it.”

The `U32` rows matter for user input. If a value can come from a form or a query string, convert and validate it in JavaScript before the call; the module will not reject `"4"` for you. Note also that the `Nat` failure is a thrown string, not an `Error` object: in our check, `e instanceof Error` was false and `e.message` was undefined, so log the caught value itself. Strings behaved as expected in our small check: an emoji survived a round trip, while a lone UTF-16 surrogate came back as the replacement character `�`.

## Test recursion depth before you trust the JavaScript build

Here is where the two sums differ. `depth.mjs` called each one at three sizes:

```text
sum_squares 1000 333833500
sum_squares_acc 1000 333833500
sum_squares 10000 RangeError
sum_squares_acc 10000 2670853208
sum_squares 1000000 RangeError
sum_squares_acc 1000000 4151732320
```

The plain recursive version exhausted Node's call stack somewhere between 1,000 and 10,000 levels. In separate fresh processes it handled 5,000 and 7,000 but not 9,000, so treat the ceiling as a property of the engine and its settings, not a number to design around. The JavaScript engine reported the [stack-overflow RangeError](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Errors/Too_much_recursion). The accumulator version finished at a million, because the compiler turned its self-tail call into a `for (;;)` loop in the generated module. The results are the expected sums of squares modulo 2³²; we checked them against the closed formula.

The same limit applies to whole programs. This `main.bend` calls the non-tail version with 100,000:

```text
import Base
import ./calc.bend as C

def main() -> IO(Unit):
  do IO<Unit>:
    IO.print(U32.show(C.sum_squares(100000n)))
```

| How we ran it | Result |
| --- | --- |
| `bend main.bend -o main.js && node main.js` | `bend: memory fault (machine stack overflow?)` |
| `bend main.bend` | The same failure |
| `bend main.bend -o main && ./main` (native) | `1626540144`, the expected value |

The second row surprises people who assume `bend main.bend` means native code. The [effects guide](https://github.com/bendlang/bend/blob/v2.0.40/guide/EFFECTS.md) says an effect's JavaScript file serves both `bend x.bend -o x.js` and plain `bend x.bend`, which matches what we saw: the default run failed exactly like the Node script. If a program passes natively but fails under `bend file.bend`, suspect stack depth before suspecting your logic. Then make the deep loop tail-recursive, or limit the JavaScript build to inputs you have tested. The same rule matters when you write your own effect: [Bend 2 custom effects](/blog/bend-2-custom-effects) need a JavaScript twin for plain runs, and ours gave a different hash from the C side until it encoded text as UTF-8.

## Imports change the export names

Build `main.bend` as a library instead, `bend main.bend -o main_lib.mjs`, and list its keys. `main` disappears because it is IO. The imported file's definitions remain, with a prefix:

```text
[ 'calc:square', 'calc:sum_squares', 'calc:sum_squares_acc', 'calc:greet' ]
```

The prefix is the imported file's name, not the `C` alias. Code that used `lib.square` against `calc.mjs` needs `lib["calc:square"]` against this one. Build each module you intend to expose directly, or wrap it in your own JavaScript file with stable names.

The [Bend JS Loader Tree-Shaking Experiment](/projects/bend-js-loader-tree-shaking-experiment/) documents why this happens and what it costs. Its [README](https://github.com/caiodomingues/poc-bend-treeshake/blob/12a5851a0ef501afedf0fc0019a1cafd4b154cb3/README.md) reports that the 2.0.40 module mode exports every live non-IO definition of the whole import graph as one default object, which bundlers cannot prune. It also points out that this goes beyond the guide's description of `-o f.mjs` as emitting “its” non-IO definitions. In the experiment's scenario where a page uses one definition of a 60-definition library, the minified `Bun.build` bundle was 183.6 KB raw with released 2.0.40 and 3.4 KB with the author's experimental one-line patch. The README's status line reads “evidence gathered, not yet proposed upstream,” so treat the patch as evidence about current behavior, not a fix you have.

## Bundle a page

To call Bend from a browser page, import the `.bend` file directly in a module script. Save `index.html` beside `calc.bend`:

```html
<!doctype html>
<html>
<head><meta charset="utf-8"><title>Bend from a page</title></head>
<body>
<p id="out">loading</p>
<script type="module">
import calc from "./calc.bend";
document.getElementById("out").textContent =
  calc.greet("page") + " / " + calc.sum_squares_acc(10, 0);
</script>
</body>
</html>
```

`bend index.html -o dist` wrote `dist/index.html` (207 bytes) and one minified chunk (931 bytes). It did so on a machine without Bun installed; we did not install any separate bundler for this step. The rewritten HTML loads the chunk as a module. We loaded the chunk in Node with a stub for `document`, and it set the text to `Hello, page / 385`. **We did not open this page in a browser**, so treat the page step as tested only up to that substitute.

The chunk still contained `square` and the unused `sum_squares`. The default export object kept them, consistent with the tree-shaking experiment above. For a four-definition file, that is noise. For a large imported library, measure your bundle.

## Projects that already cross this boundary

These directory entries use Bend's JavaScript output in different ways. We read their published descriptions and READMEs but did not build or run them for this guide.

- **Typed modules:** [bend-emit](/projects/bend-emit/) adds named exports and `.d.mts` TypeScript declarations to Bend's own `.mjs` output. Its README says the generated JavaScript is not independently proved; it depends on Bend's backend and the tool's transformations.
- **A drop-in npm library:** [ot-json1-bend](/projects/ot-json1-bend/) reimplements ShareDB's json1 type in Bend. Its [README](https://github.com/jasonphillips/ot-json1-bend/blob/4ea7b90d4755a32d02b43343edb9aac518e66183/README.md) says it loads as an ES module or through `require`, and that it is somewhat slower and larger in a browser bundle than the original.
- **A decision kernel in an app:** [kami-press](/projects/kami-press/) compiles its laws and proofs into a generated `.mjs` kernel. Its [README](https://github.com/audreyt/kami-press/blob/381dea19df39541c480501a0e82ffa2d110fd0a5/README.md) pins Bend 2.0.16, so its output may differ from what 2.0.40 produces.
- **A page that runs Bend:** [Signal Workbench](/projects/signal-workbench/) runs Bend 2 code compiled to JavaScript in its exact-transform page.
- **A browser runtime layer:** [bend-frp](/projects/bend-frp/) represents views and effects as data and uses a JavaScript runtime to patch the DOM.

If you are building a game, the [Bend 2 game tutorial](/blog/bend-2-game) keeps its rules in functions you can export this way, although its own window needs a native build.

Check the Bend version each project pins before copying a command. For more, browse the [library category](/category/libraries/) or the [developer tools category](/category/tools/).

## Checklist before you ship a Bend module to JavaScript

1. **Record the versions.** Run `bend version` and `node --version`, and rebuild the module when either changes.
2. **Pick the entry file deliberately.** Build the file whose definitions you want to expose; imports add prefixed keys to the export object.
3. **Validate inputs at the edge.** `Nat` is checked; in our test, `U32` was not. Pass real `true`/`false` for `Bool`.
4. **Copy arrays you keep.** The Bend function receives the caller's array and can overwrite it.
5. **Test the deepest input you accept** in the same runtime you deploy. A native pass does not prove the JavaScript build has enough stack.
6. **Don't expect parallel speed** from Node or the browser. Keep a native build for that.
7. **Keep proof and output claims separate.** If your module has laws, their proofs cover the Bend definitions. They do not certify the JavaScript generator, your bundler or the host code around the call.

If your next step is reusing someone else's definitions in that module, the [package import walkthrough](/blog/bend-2-package-imports) shows how to pin a published version first. Built something that uses Bend from JavaScript? [Submit it to the directory](/submit/).
