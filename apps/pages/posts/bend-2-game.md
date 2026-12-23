---
title: "Make a Game in Bend 2: Draw, Time, Test"
description: "Build a small Bend 2 game with App.run, keep its speed the same on any screen, and test it without opening a window. Run on Bend 2.0.41."
published_at: 2026-12-23
author: Built with Bend
keywords: [Bend 2 game, make a game in Bend 2, Bend App.run, Bend App.play, Bend 2 graphics]
topics: [Bend 2, Game development, Testing]
---

**To make a game in Bend 2, write two functions and pass them to `App.run`.** `view` turns your game's state into an image. `tick` takes the keys and clicks since the last frame and returns the next state, or `None` to quit. `App.run` opens a window and calls both once per frame.

This guide builds a complete game in one file: a basket catches falling stars. Three results from running it are worth knowing before you design your own:

- **A frame is not a fixed amount of time.** The same 300 frames took about 5.0 seconds on a display reporting 60 Hz and 2.5 seconds on one reporting 120 Hz. A game that moves a set distance per frame runs twice as fast on the second screen.
- **`App.play` tests a game without a window.** It feeds scripted events to `tick` and returns the final state. It never calls `view`, so it does not check your drawing.
- **`bend main.bend` cannot open a window.** You have to build a native program first.

**Checked December 23, 2026** with the official Bend **2.0.41** Linux x64 release, Debian clang 19.1.7 and Node.js 24.22.1. The game ran on Xvfb, a virtual X11 display, where we sent real key events and read back the pixels. We did not test macOS, a physical monitor, sound or GPU drawing.

These are Bend 2 instructions. Bend 1 is a different language; see the [Bend 1 vs Bend 2 comparison](/blog/bend-1-vs-bend-2).

## What you need

- **Bend 2.** The [official README](https://github.com/bendlang/bend/blob/v2.0.41/README.md) installs it with `curl -fsSL https://bend-lang.com/install.sh | sh`. `bend version` prints what you have.
- **clang.** The [Bend 2.0.41 guide](https://github.com/bendlang/bend/blob/v2.0.41/guide/GUIDE.md#tooling) asks for clang 14 or newer, and 19 or newer for programs that use a `!` call. `App.run` makes one itself, in [Base's `App.turn`](https://github.com/bendlang/bend/blob/v2.0.41/bend2/base.bend#L3519-L3527), so plan on clang 19.
- **On Linux, `libx11-dev`.** The guide lists it for any program with a window. You also need a desktop session.

You do not need a GPU. Our build printed `no CUDA toolkit` and `! runs on the CPU`, then worked.

## 1. Write the rules

The field is 16 cells wide and 16 high. The state is plain data: where the basket and the star are, the score and the misses. Save this as `main.bend`. The next two sections add to the same file.

```text
import Base

# basket: its left cell, 0 to 13. x, y: the star's cell, 0 to 15.
type Game is Data:
  Game{basket: U32, x: U32, y: U32, score: U32, missed: U32}

# last: when the star last fell or was due to, in milliseconds.
type Timed is Data:
  Timed{last: Nat, game: Game}

# Rules
# -----

def Game.new() -> Game:
  Game{6, 7, 1, 0, 0}

def Game.score(g: Game) -> U32:
  Game{basket, x, y, score, missed} = g
  score

def Game.move(+code: U32, g: Game) -> Game:
  Game{+basket, x, y, score, missed} = g
  +left = Bool.pick(U32, (basket > 0 : U32), (basket - 1 : U32), basket)
  +right = Bool.pick(U32, (basket < 13 : U32), (basket + 1 : U32), basket)
  Game{Bool.pick(U32, U32.is_eq(code, 63234), left,
    Bool.pick(U32, U32.is_eq(code, 63235), right, basket)), x, y, score, missed}

def Game.event(e: Event, g: Game) -> Maybe<Game>:
  match e:
    case Key{27, True{}}:
      None{}
    case Close{}:
      None{}
    case Key{code, True{}}:
      Some{Game.move(code, g)}
    case _:
      Some{g}

def Game.events(events: List<Event>, g: Game) -> Maybe<Game>:
  match events:
    case []:
      Some{g}
    case e <> rest:
      Maybe.bind(&1, Game, Game, Game.event(e, g), g2 => Game.events(rest, g2))

def Game.over(missed: U32) -> Bool:
  (missed >= 3 : U32)

# Below the last row, the star is caught or missed and a new one starts.
def Game.fall(+g: Game) -> Game:
  Game{+basket, +x, +y, +score, +missed} = g
  +low = (y >= 15 : U32)
  +hit = (low && (x >= basket) && (x < basket + 3) : U32)
  Bool.pick(Game, Game.over(missed), g,
    Game{basket, Bool.pick(U32, low, ((x * 5 + 7) % 16 : U32), x),
      Bool.pick(U32, low, 1, (y + 1 : U32)),
      (score + Bool.to_u32(hit) : U32),
      (missed + Bool.to_u32(Bool.and(low, Bool.not(hit))) : U32)})
```

A few choices here need explaining:

- **There is no `if` yet**, as the guide says. `Bool.pick(U32, test, a, b)` chooses between two values. Use `match` when the branches are longer.
- **Keys arrive as numbers.** The left and right arrows are 63234 and 63235, and Esc is 27. Holding an arrow on our X11 display sent repeated key-down events, so the basket kept moving.
- **The star columns are predictable on purpose.** `(x * 5 + 7) % 16` visits all 16 columns before repeating and gives the same stars every run, which makes testing easy. For real randomness, call Base's `IO.random_u32()` in `tick` and pass the number to your rules, the way section 2 passes the time.

## 2. Use the clock, not the frame count

On Linux, Bend [paces a window at the rate the display reports](https://github.com/bendlang/bend/blob/v2.0.41/bend2/effs/window.c#L1049-L1070), and uses 60 Hz when it reports none. We measured that with a small program that counts 300 frames. We replaced the library that reports the refresh rate, so this shows Bend's pacing and not a real 120 Hz monitor:

| Reported rate | Run 1 | Run 2 |
| --- | --- | --- |
| 60 Hz | 5,504 ms | 5,018 ms |
| 120 Hz | 2,526 ms | 2,524 ms |

The official [Pong demo](https://github.com/bendlang/bend/blob/v2.0.41/demos/app_pong_game_2d/main.bend) moves its ball 3 pixels per frame. That is fine for a demo, but it means the ball's speed depends on the screen.

The fix is to store when the star last fell and read the clock in `tick`. Add this to `main.bend`:

```text
# Time
# ----

# Events first, then one row of falling if 200 ms have passed.
def Timed.fall(due: Bool, last: Nat, g: Game) -> Timed:
  match due:
    case True{}:
      Timed{Nat.add(200n, last), Game.fall(g)}
    case False{}:
      Timed{last, g}

def Timed.step(now: Nat, events: List<Event>, t: Timed) -> Maybe<Timed>:
  Timed{+last, g} = t
  Maybe.bind(&1, Game, Timed, Game.events(events, g),
    g2 => Some{Timed.fall(Nat.is_ge(now, Nat.add(200n, last)), last, g2)})

def Timed.tick(events: List<Event>, t: Timed) -> IO(Maybe<Timed>):
  do IO<Maybe<Timed>>:
    now : Nat <- IO.now()
    return Timed.step(now, events, t)
```

We ran a copy of the finished game that logs each fall, for nine seconds at each rate. The star fell 44 times in both runs. The average gap was 200.3 ms at 60 Hz and 200.0 ms at 120 Hz.

The split between `Timed.step` and `Timed.tick` matters as much as the clock. `Timed.tick` reads the time and does nothing else. `Timed.step` is given the time as an argument, so a test can choose it. A star falls on the first frame after 200 ms have passed, so a step can be about a frame late. `Timed.fall` then adds 200 ms to the time the step was *due*, not to the time it happened, so small delays do not add up.

## 3. Draw the frame

An `Image` in Bend is either `Pix{color}`, one flat square, or `Qua{...}`, a square split into four smaller ones. A 16 by 16 field is four splits deep. Add the last part of `main.bend`:

```text
# Draw
# ----

# The color of one cell. Row 0 shows the score, and misses from the right.
def Game.color(+x: U32, +y: U32, g: Game) -> U32:
  Game{+basket, sx, sy, score, missed} = g
  +top = U32.is_eq(y, 0)
  Bool.pick(U32, Bool.and(top, (x < score : U32)), 5025616,
    Bool.pick(U32, Bool.and(top, (x + missed > 15 : U32)), 15022389,
      Bool.pick(U32, Bool.and(U32.is_eq(x, sx), U32.is_eq(y, sy)), 16763904,
        Bool.pick(U32, (U32.is_eq(y, 15) && (x >= basket) && (x < basket + 3)
          : U32), 16777215, 1713022))))

# Splits the square at (x, y) in four until it is one cell.
def Game.draw(d: Nat, +x: U32, +y: U32, +g: Game) -> Image:
  match d:
    case 0n:
      Pix{Game.color(x, y, g)}
    case 1n+(+e):
      +h = U32.shln(1, e)
      Qua{Game.draw(e, x, y, g), Game.draw(e, (x + h : U32), y, g),
        Game.draw(e, x, (y + h : U32), g),
        Game.draw(e, (x + h : U32), (y + h : U32), g)}

def Timed.view(t: Timed) -> Timed & Image:
  Timed{last, +g} = t
  (Timed{last, g}, Game.draw(4n, 0, 0, g))

def main() -> IO(Unit):
  do IO<Unit>:
    now : Nat <- IO.now()
    App.run(~Timed, ~App{Timed.view, Timed.tick}, "Catch", 512, 512,
      Timed{now, Game.new()})
```

Colors are plain decimal numbers. `0xFFCC00` is a syntax error in Bend 2.0.41, so the yellow star is 16763904.

`view` returns the state next to the image because a Bend value can be used only once by default. Handing it back is how `App.run` still has a state to pass to `tick`.

Now build and play:

```bash
bend main.bend --check-only
bend main.bend -o catch
./catch
```

The check should print `ALL PROOFS CHECK`, followed by a reminder about `--verdict`, which section 5 uses. Move with the left and right arrows and quit with Esc. After three misses the star stops, and there is no restart. The green score bar is full at 16.

<figure style="margin:2rem 0;">
<svg role="img" aria-labelledby="bend-2-game-title bend-2-game-desc" viewBox="0 0 320 320" style="display:block;width:100%;max-width:320px;height:auto;margin:auto;">
<title id="bend-2-game-title">The Catch game after four stars</title>
<desc id="bend-2-game-desc">A dark blue 16 by 16 field. Two green cells at the top left show the score, two red cells at the top right show misses, a yellow star is falling, and a white basket three cells wide sits on the bottom row.</desc>
<rect width="320" height="320" fill="#1a237e"/>
<rect x="0" y="0" width="20" height="20" fill="#4caf50"/>
<rect x="20" y="0" width="20" height="20" fill="#4caf50"/>
<rect x="280" y="0" width="20" height="20" fill="#e53935"/>
<rect x="300" y="0" width="20" height="20" fill="#e53935"/>
<rect x="220" y="200" width="20" height="20" fill="#ffcc00"/>
<rect x="160" y="300" width="20" height="20" fill="#fff"/>
<rect x="180" y="300" width="20" height="20" fill="#fff"/>
<rect x="200" y="300" width="20" height="20" fill="#fff"/>
</svg>
<figcaption style="color:var(--muted);">Redrawn from a captured frame: two caught, two missed, a fifth star falling.</figcaption>
</figure>

**Keep the window's sides equal and a power of two**, such as 256 or 512. The root of the image covers the next power of two, not your window. When we opened the same game at 300 by 300, the basket was cut off because the image was still 512 pixels wide.

This version draws all 256 cells every frame. For finer graphics, look at how the Pong demo stops splitting as soon as a square is a single color.

## 4. Test the game without a window

Base includes [`App.play`](https://github.com/bendlang/bend/blob/v2.0.41/bend2/base.bend#L3575-L3581), which takes the same `App`, a list of frames and a starting state. The guide does not mention it. Bend has [one short example among its own tests](https://github.com/bendlang/bend/blob/v2.0.41/tests/gfx/app_play.bend), and we did not find it in any of the 15 public game repositories we searched from this directory. Each frame is a list of events, so a test is a script of key presses.

`Timed.tick` reads the real clock, so the test swaps in a `tick` that moves time forward 200 ms per frame. Save this as `tests.bend`:

```text
import Base
import ./main.bend as M

# Every scripted frame comes 200 ms after the last, so each drops the star.
def Fake.tick(events: List<Event>, t: M.Timed) -> IO(Maybe<M.Timed>):
  M.Timed{+last, g} = t
  IO.pure(Maybe<M.Timed>,
    M.Timed.step(Nat.add(200n, last), events, M.Timed{last, g}))

# n frames with the same events. ~ inlines the argument, so it can be reused.
def repeat(~events: List<Event>, n: Nat) -> List<List<Event>>:
  match n:
    case 0n:
      []
    case 1n+p:
      events <> repeat(~events, p)

def press(+code: U32) -> List<Event>:
  [Key{code, True{}}, Key{code, False{}}]

def show(end: Maybe<M.Timed>) -> String:
  match end:
    case None{}:
      "quit"
    case Some{M.Timed{last, M.Game{basket, x, y, score, missed}}}:
      "basket " ++ U32.show(basket) ++ ", star " ++ U32.show(x) ++ ","
        ++ U32.show(y) ++ ", score " ++ U32.show(score) ++ ", missed "
        ++ U32.show(missed)

def verdict(ok: Bool, name: String, got: String) -> IO(Unit):
  match ok:
    case True{}:
      IO.print("ok    " ++ name ++ ": " ++ got)
    case False{}:
      IO.die(Unit, 1, "FAIL  " ++ name ++ ": " ++ got)

def test(name: String, frames: List<List<Event>>, want: String) -> IO(Unit):
  do IO<Unit>:
    end : Maybe<M.Timed> <- App.play(~M.Timed, ~App{M.Timed.view, Fake.tick},
      frames, M.Timed{0n, M.Game.new()})
    +got : String = show(end)
    verdict(String.eq(got, want), name, got)

def main() -> IO(Unit):
  do IO<Unit>:
    test("star reaches the last row", repeat(~[], 14n),
      "basket 6, star 7,15, score 0, missed 0")
    test("first star is caught", repeat(~[], 15n),
      "basket 6, star 10,1, score 1, missed 0")
    test("three misses stop play", repeat(~[], 200n),
      "basket 6, star 11,1, score 1, missed 3")
    test("basket stops at the wall", repeat(~press(63234), 20n),
      "basket 0, star 10,6, score 0, missed 1")
    test("Esc quits", [press(63235), press(27), press(63235)], "quit")
```

Run it with `bend tests.bend`. It needs no display:

```text
ok    star reaches the last row: basket 6, star 7,15, score 0, missed 0
ok    first star is caught: basket 6, star 10,1, score 1, missed 0
ok    three misses stop play: basket 6, star 11,1, score 1, missed 3
ok    basket stops at the wall: basket 0, star 10,6, score 0, missed 1
ok    Esc quits: quit
```

A wrong result stops the run with exit code 1, so it works in CI. We know because our first draft expected the wrong column in the third test, and it failed.

**What this does not cover:** `App.play` never calls `view`. A game that draws nothing would pass. Since `Game.color` is an ordinary function, you can check single cells with it, but look at the real window too.

## 5. Prove two small rules

Tests cover the inputs you thought of. A law covers every input. These two say that Esc quits, and that `Game.move` never changes the score, whatever the key. Save as `LAWS.bend`:

```text
import Base
import ./main.bend as M

# LAW: Esc quits, whatever follows it and whatever the state.
law esc_quits:
  for rest: List<Event>
  for g: M.Game
  {M.Game.events(Key{27, True{}} <> rest, g) == None{} : Maybe<M.Game>}

# LAW: moving the basket never changes the score, whatever the key.
law keys_keep_score:
  for code: U32
  for g: M.Game
  {M.Game.score(M.Game.move(code, g)) == M.Game.score(g) : U32}
```

And `PROOF.bend`:

```text
import Base
import ./main.bend as M
import ./LAWS.bend as Laws

def Laws.esc_quits(rest, g):
  {==}

def Laws.keys_keep_score(code, g):
  match g:
    case M.Game{basket, x, y, score, missed}:
      {==}
```

`bend PROOF.bend` and `bend PROOF.bend --verdict` both reported `ALL PROOFS CHECK`. The first law is about events in the order they arrive: Esc quits when it is next in line, whatever comes after it. Neither law says the game is fun, fair or drawn correctly. The [proof workflow guide](/blog/bend-2-proof-workflow) explains what each check does.

## Errors we hit

| Message | Cause | Fix |
| --- | --- | --- |
| `Window.open: no display (build a native binary...)` | Ran `bend main.bend`, or ran the program with no display | Build with `-o`, then run it from a desktop session |
| `#include <X11/Xlib.h>`, then `clang failed to build` | X11 headers missing on Linux | Install `libx11-dev` |
| `'caught' can't be matched in this position` | Matched a parameter after a local variable was set | Match first, or move the `match` into its own function |
| `code (consumed more than once)` | Used a parameter twice | Write `+code` |
| `expected @_:U32`, `observed @+n:U32` at `App{...}`, in a test app whose state was a `U32` | `tick` marked its state parameter with `+` | Take a plain `n`, then write `+m = n` inside |
| `expected : a numeric literal`, `observed : 'x'` | Wrote a color as `0xFFCC00` | Use the decimal number |

## When to stop using `App.run`

Three larger games in this directory open the window themselves, and each says why in its source:

- **To capture the mouse.** [Bend2Craft](/projects/bend2craft/) notes that [`App.run` "has nowhere to put the pointer grab"](https://github.com/lennix1337/bend2craft/blob/2bd6fb0d612d16b4cade160a40102dfd67b837ba/native/client.bend#L26-L28), which a first-person camera needs.
- **To avoid compiling for the GPU at launch.** [Bendoom](/projects/bendoom/) [writes its own loop](https://github.com/eliesgalvira/bendoom/blob/73935ed2fba1bbe932425bfe179536f98128c513/src/game.bend#L174-L176) because `App.run` drops each frame on the GPU path.
- **To time the drawing.** [Bendcraft](/projects/bendcraft/) [writes the loop out](https://github.com/AdrielSantana/bendcraft/blob/3c7775ae686ba30c5301defd9a497f680c884fa0/main.bend#L28-L30) to measure drawing apart from waiting for the screen.

You can also go a long way without leaving it. The native version of [Survivors](/projects/survivors-bendvy-ecs-example/) [uses `App.run`](https://github.com/dearlordylord/bendvy-ecs-examples/blob/6772569447ffe0dc975327f4679ce365d238dba8/examples/survivors/native.bend) for a game with sound, and its `tick` reads the clock too. We read these projects' source; we did not build them.

**For a browser game**, `App.run` is the wrong tool, because Bend's JavaScript build has no window. Keep the rules and draw with a canvas. `bend main.bend -o catch.mjs` puts `Game.move`, `Game.fall` and `Game.color` on its default export, and we called all three from Node. The [JavaScript guide](/blog/bend-2-javascript) covers how values cross over.

## Checklist for your own game

1. Put every rule in functions that take the state and return the next one.
2. Read the clock only in `tick`, and pass the time to a function you can test.
3. Make the window a square with a power-of-two side.
4. Script the start, a win, a loss, the edges of the field and quitting with `App.play`.
5. Play it in a real window before you share it, because the tests do not see the drawing.

Next, change one thing: speed the star up as the score rises, and add a test for it. For more ideas, browse the [Bend 2 games in the directory](/category/games/) or see [how Bendoom's random table works](/blog/bendoom-random-table). When yours is playable, [submit it](/submit/).
