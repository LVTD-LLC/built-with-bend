---
title: "Bend 2 vs TLA+: One Double-Charge Bug in Both Tools"
description: "We put the same payment bug into a TLA+ model and a Bend 2 proof. See what each tool reports, what a pass means, and which one to start with."
published_at: 2026-12-27
author: Built with Bend
keywords: [Bend 2 vs TLA+, Bend vs TLA+, TLA+ vs Bend 2, model checking vs proof, learn formal verification]
topics: [Bend 2, Proofs, Formal verification, TLA+]
---

**Start with TLA+ when you are still working out a design and want to see how it can break. Use Bend 2 when the rule has to hold for every input and you want it checked on code you can run.** They can also work together: one to find the bug, the other to prove it is gone.

TLA+ describes a system as states and steps. Its checker, TLC, explores the states the model can reach and stops when it finds a broken rule. If it finishes, it has covered them all. Bend 2 is a programming language with a proof checker. You write a rule as a law, then write a proof that the checker accepts or rejects.

| | TLA+ with TLC | Bend 2 |
| --- | --- | --- |
| You write | A model of the system | Code, laws and proofs |
| When the rule is broken | The steps that lead to the bug | The line where your proof stops working |
| A pass means | Nothing this model can do breaks the rule, within the limits you set | The law holds for every input it names |
| Main cost | The number of states can explode | You write the proof yourself |
| What it does not check | Your real code | That the law says what you meant, or anything outside Bend |

This article compares Bend with TLC, the usual way to check a TLA+ model. TLA+ also has a separate proof system, [TLAPS](https://proofs.tlapl.us/), which we did not test. We only look at rules about bad things never happening. TLC can also check that something eventually happens.

Below is one small bug in both tools, then a larger project that did the same with two whole systems. **We ran everything on December 27, 2026**, with Bend 2.0.41 and TLC on Linux x64. The TLA+ 1.8.0 download changes over time; ours reports version 2026.12.27.014309.

## The bug: a payment record that expires

A client sends a charge request. The reply gets lost, so the client sends it again. To avoid charging twice, the payment provider keeps a record of requests it has already handled.

Records are often deleted after a while. Stripe, for example, removes the keys that identify repeated requests in version 1 of its API [once they are at least 24 hours old](https://docs.stripe.com/api/idempotent_requests), and a reused key then counts as a new request.

Our small provider forgets a request after three repeats. The rule is: **one request, at most one charge.** The first delivery charges the customer, the next three are recognised, and the fifth charges again.

## In TLA+: TLC shows the steps

Save this as `Charge.tla`:

```text
---- MODULE Charge ----
EXTENDS Naturals

CONSTANTS MaxDeliveries, Expires

VARIABLES
  deliveries,  \* how often the request has arrived
  left,        \* repeats the provider will still recognise; 0 means no record
  charges      \* how often the customer was charged

Init == deliveries = 0 /\ left = 0 /\ charges = 0

Deliver ==
  /\ deliveries < MaxDeliveries
  /\ deliveries' = deliveries + 1
  /\ IF left = 0
       THEN left' = 3 /\ charges' = charges + 1
       ELSE left' = (IF Expires THEN left - 1 ELSE left) /\ charges' = charges

Spec == Init /\ [][Deliver]_<<deliveries, left, charges>>

ChargedOnce == charges <= 1
====
```

And this as `Charge.cfg`:

```text
SPECIFICATION Spec
INVARIANT ChargedOnce
CHECK_DEADLOCK FALSE
CONSTANTS
  MaxDeliveries = 5
  Expires = TRUE
```

You need Java and [`tla2tools.jar`](https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0). Then run:

```bash
java -cp tla2tools.jar tlc2.TLC -config Charge.cfg Charge.tla
```

TLC finds the double charge and lists every step on the way there. We cut the middle of its output:

```text
Error: Invariant ChargedOnce is violated.
Error: The behavior up to this point is:
State 1: <Initial predicate>
/\ deliveries = 0
/\ left = 0
/\ charges = 0

State 2: <Deliver line 14, col 3 to line 18, col 78 of module Charge>
/\ deliveries = 1
/\ left = 3
/\ charges = 1
...
State 6: <Deliver line 14, col 3 to line 18, col 78 of module Charge>
/\ deliveries = 5
/\ left = 3
/\ charges = 2
```

You can read that as a bug report: deliver the request five times and the customer pays twice.

### The same bug can pass

Change `MaxDeliveries` to 4 and run it again:

```text
Model checking completed. No error has been found.
```

The bug is still there. It needs five deliveries, and we told TLC to stop at four.

Sometimes you can remove the limit. Our rule doesn't need the delivery counter. In `Charge.tla`, delete the `deliveries` declaration and the two lines in `Deliver` that start with `/\ deliveries`. Then change these three lines:

```text
CONSTANTS Expires
Init == left = 0 /\ charges = 0
Spec == Init /\ [][Deliver]_<<left, charges>>
```

In `Charge.cfg`, delete the `MaxDeliveries` line. Now the request can arrive any number of times, and TLC still finds the bug. With `Expires = FALSE` it finishes after two distinct states and finds no error. Before you raise a limit, check whether the model needs that counter at all.

## In Bend 2: the proof stops working

The same provider in Bend is code you can run. This version keeps its record, so it is correct. Save it as `code.bend`:

```python
import Base

# `left` counts the repeats the provider will still recognise. 0n means no record.
type Provider is Data:
  Provider{left: Nat, charges: Nat}

def start() -> Provider:
  Provider{0n, 0n}

# The same charge request arrives once more.
def deliver(p: Provider) -> Provider:
  match p:
    case Provider{0n, charges}:
      Provider{3n, 1n+charges}
    case Provider{1n+left, charges}:
      Provider{1n+left, charges}

def run(deliveries: Nat, p: Provider) -> Provider:
  match deliveries:
    case 0n:
      p
    case 1n+rest:
      run(rest, deliver(p))

def charges(p: Provider) -> Nat:
  match p:
    case Provider{_, n}:
      n
```

The rule goes in `LAWS.bend`. It has no limit: `deliveries` can be any natural number.

```python
import Base
import ./code.bend as Code

# However often the request arrives, the customer is charged at most once.
law charged_once:
  for deliveries: Nat
  {Nat.is_le(Code.charges(Code.run(deliveries, Code.start())), 1n) == True{} : Bool}
```

The proof goes in `PROOF.bend`. It says that after the first charge, another delivery changes nothing:

```python
import Base
import ./code.bend as Code
import ./LAWS.bend as Laws

# Once there is a record, more deliveries change nothing.
def settled(rest: Nat) -> {Nat.is_le(Code.charges(Code.run(rest, Code.Provider{3n, 1n})), 1n) == True{} : Bool}:
  match rest:
    case 0n:
      {==}
    case 1n+more:
      settled(more)

def Laws.charged_once(deliveries):
  match deliveries:
    case 0n:
      {==}
    case 1n+rest:
      settled(rest)
```

```bash
bend PROOF.bend --check-only
```

This prints `ALL PROOFS CHECK`. So does `--verdict`, which checks the proof again with a separate kernel.

Now add the bug. In `deliver`, change the last line from `Provider{1n+left, charges}` to `Provider{left, charges}`, so each repeat uses up part of the record. The same command now fails:

```text
SOME PROOFS FAIL
Error:
- expected : {Cmp.is_le(Nat.cmp(Code.charges(Code.run(more, Code.Provider{2n, 1n})), 1n)) == True{} : Bool}
- observed : {Cmp.is_le(Nat.cmp(Code.charges(Code.run(more, Code.Provider{3n, 1n})), 1n)) == True{} : Bool}
Context:
- more : Nat
Location: settled
```

`more` stands for any number of deliveries still to come. The clue is `2n` against `3n`. The proof relied on a delivery leaving the record alone, and the record shrank. Bend doesn't say that five deliveries are enough to charge twice.

### A failed proof is not always a bug

We went back to the correct code and replaced `settled(rest)` in the proof with `{==}`, which asks Bend to see the answer without help. It printed `SOME PROOFS FAIL` again. The code was right, but the proof was too short.

So when a Bend proof fails, find out which one is wrong. Because the model is a program, you can run the case you suspect. Save this next to the buggy `code.bend` as `try.bend`:

```python
import Base
import ./code.bend as Code

def main() -> Nat:
  Code.charges(Code.run(5n, Code.start()))
```

`bend try.bend` prints `2n`: two charges. With `4n` it prints `1n`.

## The same comparison on two larger systems

[Learn formal verification: TLA+ and Bend 2](/projects/learn-formal-verification-tla-and-bend-2/) by derangga does this for a payment service and a stock reservation service. Both cover repeated messages and crashes, and the main rules are written in both tools.

We ran its checks at commit [`1b3bd30`](https://github.com/derangga/learn-fv/tree/1b3bd30268d82e760e746ff21f2c52fd959dae62). TLC used four worker threads.

| System | Bend 2.0.41 | Time | TLC | Time |
| --- | --- | --- | --- | --- |
| Payments | 46 laws pass | 1.8 s | No error, 1,156,996 distinct states | 2 min 19 s |
| Stock | 29 laws pass | 0.7 s | No error, 2,055,926 distinct states | 2 min 24 s |
| Stock, duplicate messages | No separate run | – | No error, 312,995 distinct states | 23 s |

The Bend times are the middle of five runs with `--check-only`. With `--verdict`, one run took 3.7 s for payments and 1.6 s for stock. Each TLC time is one run. The stock laws already allow repeated events, so Bend needs no separate run for duplicates.

Don't read this as a race, because the two tools answer different questions. The finished TLC payment model covers **one** order and includes the network between the services. The Bend laws cover event lists of any length and set no limit on the number of orders, except that the law about the starting state is written for two. They have no network model.

The author tried two orders and [stopped TLC after 62 minutes](https://github.com/derangga/learn-fv/blob/1b3bd30268d82e760e746ff21f2c52fd959dae62/docs/results/uc1-tla.md), with about 9 million distinct states visited and more still waiting. We gave the same model 15 minutes on our machine, and it did not finish either: it had found about 4.5 million distinct states, with 2.4 million still waiting to be explored. A run you stop early tells you that TLC has not found a bug yet, not that there is none.

**No version with an added bug passed.** The project includes broken versions of each system. In all 15 Bend versions the existing proof stopped checking, which by itself doesn't show that a law is false. TLC found a broken rule in all 16 of its versions. TLC needed under a minute for 15 of them and 2 min 51 s for the last. Each time it listed the 3 to 11 states that lead to the bug.

One of those shows why the choice of model matters. In it, the same stock is released twice. The author [ran it on the large stock model for 15 minutes](https://github.com/derangga/learn-fv/blob/1b3bd30268d82e760e746ff21f2c52fd959dae62/docs/results/uc2-mutants.md) and TLC found nothing. A smaller model has one reservation instead of three, and there TLC found it in about 2 seconds on our machine.

**The proofs take more writing.** The author counts [444 lines of TLA+ against 3,660 lines of Bend](https://github.com/derangga/learn-fv/blob/1b3bd30268d82e760e746ff21f2c52fd959dae62/docs/article-bend-vs-tla.md) for the payment system. The Bend count includes 2,634 lines of proof, and the TLA+ model includes the network that the Bend version leaves out. An AI agent wrote both.

**Neither tool checked the real services.** Those are written in Go. The project compares their core logic with the Bend version on random sequences of events, which is a test and not a proof. We did not run the Go tests.

## Which one should you use?

**Use TLA+ first** if you are designing something with retries, crashes or several machines, and the design may still change. You write less, and a failure comes with the steps to repeat it.

**Use Bend 2** if the rule must hold for any number of orders or messages, or if the checked code is the code you plan to run. Expect to spend most of your time on the proof.

**Use both** if a mistake would be expensive. Find the bugs in TLA+ while changes are cheap, then prove the rule in Bend.

With either tool, break your own system on purpose before you trust a pass. If the check still passes with a bug you added, look for a rule that is too weak, a limit that is too low, or behaviour the model leaves out.

## Next steps

- [Check your first Bend 2 law](/blog/bend-2-proof-workflow) walks through laws, proofs and `--verdict`.
- [What real Bend 2 projects prove](/blog/bend-2-formal-verification) reruns 17 proof files and shows how to fix the ones that stopped working on 2.0.41.
- [Bend 2 research projects](/category/research/) lists more experiments with source code.
- [Learn TLA+](https://learntla.com/) is a free introduction to TLA+ and TLC.
