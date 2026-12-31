---
title: "Bend 2 Formal Verification: What Real Projects Prove"
description: "We ran 17 proof files from real Bend 2 projects. 15 pass on Bend 2.0.40, nine on 2.0.41. See what each one proves and how to fix the Nat.div errors."
published_at: 2026-12-07
updated_at: 2026-12-31
author: Built with Bend
keywords: [Bend formal verification, Bend 2 formal verification, Bend 2 proofs, Bend verdict]
topics: [Bend 2, Proofs, Formal verification]
---

**Formal verification in Bend 2** means writing the rules your code must follow as laws, usually in `LAWS.bend`, and supplying proofs that the checker accepts, usually in `PROOF.bend`. `bend PROOF.bend --check-only` runs Bend's ordinary checker. `bend PROOF.bend --verdict` checks it and then rechecks it with BendTT, a separate kernel that Bend’s help text calls “the proven kernel.”

That explains the mechanism. It doesn't tell you what people have actually verified. On December 7, 2026, we looked at 19 directory projects that make formal-verification claims or use Bend proofs, and ran every top-level proof file we found: 17 files in 13 projects. On December 25 we ran them again, on Bend 2.0.40 and on 2.0.41, the current release.

**On Bend 2.0.40, 15 of the 17 files pass. On Bend 2.0.41, nine do.** Nothing changed in the six files that stopped checking. Bend 2.0.41 defines `Nat.div` and `Nat.mod` differently, and [a small edit fixes them](#nat-div-fix). The other two fail on both versions, for reasons worth reading. No pass covers a whole application. Each covers specific stated laws, under the assumptions its authors write down.

## What we reran and what passed

Each project has its own scope. The middle column comes from the project's laws and README, not from our own review of every proof. “Passes” means `--check-only` and `--verdict` both ended with `ALL PROOFS CHECK`.

| Project | What the checked laws cover | Bend 2.0.40 and 2.0.41 |
| --- | --- | --- |
| [Proven Mobile Core](/projects/proven-mobile-core/) | Pure 5G AMF/SMF registration, session and handover rules | Passes on both |
| [FlashProve verifier](/projects/flashprove-verifier-in-bend-2/) | 25 arithmetic and byte-packing laws for the verifier's kernels | Passes on 2.0.40, **fails on 2.0.41** |
| [Learn formal verification: TLA+ and Bend 2](/projects/learn-formal-verification-tla-and-bend-2/) (2 files) | An idempotent-payment invariant, plus the stock-reservation proofs | Passes on both |
| [Stock reservation verification](/projects/stock-reservation-verification-in-bend-2/), original | The original stock-reservation function | Passes on both |
| [RulePin Harness](/projects/verified-application-harness/), formerly Verified Application Harness (2 files) | Library-loan and job-cancellation workflow rules | Passes on both |
| [belajar-fv](/projects/belajar-fv/), withdrawal | Withdrawal rules, used as a model for JavaScript tests | Passes on both |
| [belajar-fv](/projects/belajar-fv/), discount | Discount rules, used the same way | Passes on 2.0.40, **fails on 2.0.41** |
| [bend2lean](/projects/bend2lean/) | Polynomial and natural-number laws behind a Taylor-shift example | Passes on both |
| [lawful-halves](/projects/lawful-halves/) | Fork-join task trees | Passes on both |
| [lawful-words](/projects/lawful-words/), [lawful-arrays](/projects/lawful-arrays/), [lawful-bytes](/projects/lawful-bytes/), [lawful-fields](/projects/lawful-fields/) | U32 arithmetic, arrays, packed bytes and decimal fields | Passes on 2.0.40, **fails on 2.0.41** (all four) |
| [Stock reservation verification](/projects/stock-reservation-verification-in-bend-2/), AI-altered | The changed function, with two proofs deliberately removed | **Fails on both:** 2 open goals |
| [ProofPack State](/projects/proofpack-state/) | A finite-set and reachability core for Git object state | **Fails on both:** name clash |

The checked files were `kernel/PROOF.bend` in Proven Mobile Core, `bend/uc1` and `bend/uc2` in the TLA+ study, `v0/` and `v1/` in the stock-reservation project, `examples/taylor/PROOF.bend` in bend2lean, the root `PROOF.bend` in FlashProve, ProofPack and the lawful libraries, and the `PROOF.bend` in the loan and cancellation contracts of RulePin Harness and in each belajar-fv exercise. RulePin Harness has since added a refunds proof, which isn't in this count. We ran `--verdict` only on files that passed the ordinary check: each compiler with the kernel from its own release.

To confirm that `--verdict` actually reached the kernel, we pointed the `BENDTT` environment variable at a small wrapper that logged each call before running the real BendTT binary. Every passing verdict run logged one call, on both dates. Replacing the kernel with `/bin/false` made the same command fail with “BendTT infrastructure: kernel exited 1 without a verdict,” so a pass wasn't produced without the kernel.

Six listings were outside the rerun: [Bean](/projects/bean/), [BendVerify](/projects/bendverify/), [ProofGuard](/projects/proofguard/), [Quarter Prime Certificate](/projects/quarter-prime-certificate/), [metaproof](/projects/metaproof/) and [Bend2LegalInspector](/projects/bend2legalinspector/). We didn't find a top-level `PROOF.bend` entry file in them, or they rely on their own scripts and pinned toolchains. Read that as “not rerun here,” not as “unproven.”

<span id="nat-div-fix"></span>

## Fix Nat.div and Nat.mod proofs on Bend 2.0.41

All six new failures show the same mismatch. This is the discount proof from belajar-fv:

```text
- expected : {Nat.div.go(Nat.divmod.go(Nat.mul(n, 100n), 99n, 0n, 0n)) == Nat.add(n, 0n) : Nat}
- observed : {Pair.fst(Nat, Nat, Nat.divmod.go(Nat.mul(n, 100n), 99n, 0n, 0n)) == Nat.add(n, 0n) : Nat}
```

Up to 2.0.40, `Nat.div(a, b)` was `Pair.fst(Nat, Nat, Nat.divmod(a, b))`: the first half of a quotient and remainder pair. In 2.0.41 it is `Nat.div.go(Nat.divmod(a, b))`, [a change made for speed](https://github.com/bendlang/bend/pull/2173). `Nat.mod` moved from `Pair.snd` to `Nat.mod.go` in the same way. Both versions take the same half of the pair. But with variables instead of numbers, the checker can't work out the pair, so it treats `Pair.fst` and `Nat.div.go` as different functions. A proof that spells out the old definition stops there.

To fix your proof, use the new names wherever you take apart a pair that comes from `Nat.divmod` or `Nat.divmod.go`:

```python
# Checks on Bend 2.0.40
Pair.fst(Nat, Nat, Nat.divmod.go(n, m, d, r))
Pair.snd(Nat, Nat, Nat.divmod.go(n, m, d, r))

# Checks on Bend 2.0.41
Nat.div.go(Nat.divmod.go(n, m, d, r))
Nat.mod.go(Nat.divmod.go(n, m, d, r))
```

We tried this on local copies and changed nothing in any `LAWS.bend`:

- **Three files needed only that edit:** three lines in belajar-fv's discount proof, two in FlashProve and four in lawful-words. All three then passed `--check-only` and `--verdict` on 2.0.41.
- **Three import lawful-words from BendHub.** We edited our local copy of that package. lawful-arrays and lawful-bytes then passed both checks as they are, and lawful-fields needed one more line of its own. If your proof imports lawful-words, it needs a fixed release of the package.

The edited files no longer check on 2.0.40, which has no `Nat.div.go`. So tell readers which compiler your proofs need. FlashProve already pins 2.0.40, and belajar-fv's README says it was tested on 2.0.40, so following their instructions still works.

For projects that hit this or another version problem, see [which Bend 2 projects work on Bend 2.0.41](/compatibility/).

This may change again. On December 25, [the report to Bend](https://github.com/bendlang/bend/issues/2420) and [a proposed change that would accept the old form](https://github.com/bendlang/bend/pull/2427) were both open. So was [the report to lawful-words](https://github.com/luiscleto/lawful-words/issues/1).

## Added December 14: a verified SQL builder on Bend 2.0.41

[bend-orm](/projects/bend-orm/) joined the directory on December 13. It builds SQLite queries in Bend 2 and compiles each one to SQL text plus a separate list of parameters. Its `LAWS.bend` states 27 laws, and its `PROOF.bend` proves them. The project pins Bend 2.0.41, released December 10, so we checked it on that version instead of adding it to the table above.

At commit [ea65bba](https://github.com/tryapparent/bend-orm/tree/ea65bba42cb3fbdc77e74b0739d2b3cc750cc219), on Linux x86-64, `bend PROOF.bend --check-only` and `bend PROOF.bend --verdict` both passed, and the verdict run logged one kernel call. Bend 2.0.40 accepted the ordinary check too. As a control, we changed one law to claim that compiling a list of queries yields one extra statement; the ordinary check then failed at that proof.

The README lists four guarantees. The laws behind them come in two kinds:

- **Laws for every input.** Twenty-one laws show that, from the starting state and through every kind of query node, the next `?N` placeholder number is always one more than the number of parameters collected so far. One law shows that compiling N queries yields N statements. Two show that every quoted identifier starts with `"` and every quoted literal starts with `'`.
- **Laws about one example.** Injection isolation, doubling of embedded double quotes and the empty `IN` list are each proved for one fixed input. For example, the text `'; DROP TABLE users; --` passed as a value compiles to `?1`, and the string stays in the parameter list. That is a useful regression check, not a proof that every input is isolated.

The proofs cover the pure query compiler. They don't cover the raw SQL escape hatch (`Orm.raw`), the Cloudflare D1 HTTP client and row decoder, or SQLite itself. The project tests those parts with a live SQLite suite, which we didn't run.

## Two files that fail on both versions

**The intentional one.** The [stock reservation project](https://github.com/Mateus-Gabardo/bend2-verification-impl/tree/e999a45b9da978c88840d3310090acf55ca0714b) is a Portuguese-language experiment. Its `v1/` folder holds a version of the search function changed by an AI model, with the proofs for two laws (P1 and P2) taken out. Both compilers reported exactly what the file header predicts:

```text
SOME PROOFS FAIL
Error: 2 TODOs found.
The code is incomplete, and not a valid proof yet.
```

The README says the unit tests miss the bug because none of them requests all the available stock. The failed proof is the useful result: an open goal is visible in the checker output, while a missing test is silent.

**The version one.** [ProofPack State](https://github.com/bkase/proofpack-state/tree/886f4677910a4256daec2054bac488c4d6fc4bb5) pins Bend 2.0.32 in `toolchain.lock.json`; its bootstrap script checks the archive's SHA-256 and its `tools/bend` wrapper ignores whatever `bend` is on your PATH. Under 2.0.40 and 2.0.41 the check stops immediately:

```text
SOME PROOFS FAIL
Error:
- expected : a fresh name (duplicate declaration: U32.popcount)
- observed : 'U32.popcount'
```

`bend base U32.popcount` finds that definition in the 2.0.40 Base library, while the pinned 2.0.32 release reports that Base has no `U32.popcount`. The project's own definition now collides with the newer one. We also started the check with the pinned 2.0.32 compiler; it hadn't finished after five minutes, so we report no result for it. None of this says anything either way about the soundness of ProofPack's proofs. It shows why a proof result needs a compiler version next to it, and why projects that pin their toolchain are easier to recheck.

## Four ways projects use Bend proofs

**A proved core inside a trusted shell.** [Proven Mobile Core](https://github.com/eliesgalvira/proven-mobile-core/tree/aee7261df3cf0583c2c3faf912a2483d47133845) writes 5G core rules as pure Bend functions and lists its trusted computing base separately: the Rust networking edge (“tested, not proven”) and the compiler, because “nothing proves that the binary means what Lean, behind `--verdict`, checked.” It also declines to report law counts as a measure of assurance.

**Libraries with laws you can reuse.** The five lawful libraries from the same author publish laws and proofs that other Bend proofs can import. Their READMEs add a caveat worth repeating: below version 1.0 the laws “have been reviewed by AI models but not yet by a human” expert. A passing check confirms the proofs fit the laws; it doesn't confirm the laws say what you need.

**Learning by comparison.** The [TLA+ and Bend 2 study](https://github.com/derangga/learn-fv/tree/1b3bd30268d82e760e746ff21f2c52fd959dae62) checks the same properties in both tools and records where each broke, including a TLC bound it calls a recorded wall. We reran it in [Bend 2 vs TLA+](/blog/bend-2-vs-tla-plus), next to a small bug you can try in both tools. [belajar-fv](https://github.com/algonacci/belajar-fv/tree/ec5f161e695896bd5904f01a0c030f9ee8d863ca), an Indonesian tutorial for JavaScript developers, proves the rules in Bend and then tests the JavaScript code against those models. Its learning goals include why a passing proof does not automatically mean the program is correct.

**Checking with a second system.** [bend2lean](https://github.com/alstrup/bend2lean/tree/b9098de0ae45de49d1c6583eccae0302126f7e0e) translates Bend definitions, laws and proofs into Lean 4 so Lean's kernel can recheck them. [RulePin Harness](https://github.com/zrack/rulepin-harness/tree/da2210825ee31591431f167d988bf082f8352967) keeps Bend 2 as one engine beside Lean 4, Dafny and Python reference checks, and reports three results separately: a verified model covers its named laws and assumptions, a target pass covers only the application cases that ran, and an execution status says whether the required checks finished.

## Added December 25: sending Bend laws to Rattle

[bend2rattle](/projects/bend2rattle/) released version 0.1.0 on December 25. It translates a Bend 2 program and its laws into [Rattle](https://github.com/anthropics/rattle), a Rust-like language that can prove properties of the compiled x86-64 program itself. With `--read-back`, it asks Bend to prove that the translation says the same as your program, and writes nothing if Bend can't.

We gave it ten sets of laws and proofs: the nine files that pass on 2.0.41, plus bend-orm.

| Result | Proof files |
| --- | --- |
| Translated, and confirmed by `--read-back` | Both files from the TLA+ and Bend 2 study, 75 laws in total |
| Translated, but refused by `--read-back` | The original stock reservation (10 laws) and bend2lean's Taylor example (4 laws) |
| Laws not translated | Proven Mobile Core, both RulePin Harness files, belajar-fv's withdrawal proof, lawful-halves and bend-orm |

A `--read-back` refusal doesn't show that a translation is wrong, only that Bend couldn't confirm it.

When bend2rattle can't translate a set of laws, it names the first one that doesn't fit. In Proven Mobile Core, belajar-fv and lawful-halves, that law says some value exists. The RulePin Harness laws state several conclusions at once, and the message asks for one law per conclusion. bend-orm's first law has a form that bend2rattle doesn't support. None of this says whether a law is true.

The programs themselves did better. Without their laws, the code behind both RulePin Harness files, the withdrawal proof and bend-orm translated, and `--read-back` confirmed it. lawful-halves translated only in part, because most of its functions are generic.

We stopped before Rattle's own proofs. They need x86-64 Linux and a Rattle compiler, which [Rattle's README](https://github.com/anthropics/rattle/blob/main/rattle/README.md#building-from-source) says takes four to six hours to build. So the table shows which laws translate, not which ones Rattle proves.

## What a green verdict leaves open

Every project above draws a line somewhere. Before relying on a “proven” label, find that line in the README:

- **The model versus the program.** [metaproof](https://github.com/editnori/metaproof)'s listing notes that its Bend laws don't establish the correctness of its Python meta-analysis code.
- **One verifier versus another.** The [FlashProve verifier](https://github.com/AbdelStark/fv-flashprove-bend-verifier/tree/d60748c880f6a8a31fd80ec8a97b0e23732ec382) proves its arithmetic kernels and tests whole-call agreement with the reference verifiers, but lists end-to-end soundness as open: no formal proof yet shows that Bend acceptance implies FlashProve's Lean acceptance for every supported input.
- **Proofs versus computation.** [Quarter Prime Certificate](https://github.com/Jaredcastorena/quarter-prime-certificate) describes its results as computer-assisted mathematical statements, not universal Bend kernel proofs.
- **Synthetic versus real-world coverage.** [Bend2LegalInspector](https://github.com/yehortuchkovde/Bend2LegalInspector) reports zero false passes on 263 synthetic cases and 0/9 coverage of public regulatory examples, and says legal coverage is partial.

## Rerun a project's proofs yourself

1. **Find the entry file.** Look for `PROOF.bend` (sometimes per module, such as `kernel/PROOF.bend`) and the command in the README. Checking `LAWS.bend` alone does not check the proofs.
2. **Match the compiler.** Run `bend version` and compare it with any pin in the repository. If a proof about division fails on 2.0.41, look for [the `Nat.div` mismatch](#nat-div-fix) first. If the project ships a bootstrap script or lock file, use it before reporting a failure.
3. **Run the ordinary check.** `bend PROOF.bend --check-only` should end with `ALL PROOFS CHECK`. Treat `TODOs found` as an open goal, not a flaky result.
4. **Run the kernel check when it matters.** `bend PROOF.bend --verdict` needs a built BendTT kernel. Bend 2.0.40 and 2.0.41 each build one with the matching Lean toolchain (2.0.41 asks for Lean v4.34.0) or use the binary named by `$BENDTT`. The kernel source differs between those two releases, so build the kernel for the compiler you are running. If the kernel is missing, the command reports an infrastructure error rather than a verdict.
5. **Record the boundary.** Write down the commit, the compiler version, both results and the project's own list of trusted or untested parts.

For a first law of your own, including a deliberately broken proof and the difference between the two checking modes, follow the [step-by-step Bend 2 proof workflow](/blog/bend-2-proof-workflow). To browse more projects, start with the [Bend 2 project directory](/).

We ran everything on Linux x86-64. The December 25 runs used each project's latest commit that day. [Proven Mobile Core](https://github.com/eliesgalvira/proven-mobile-core/tree/136f3daac57769d31ff5885189e0ed037384adc9) and RulePin Harness had new commits since December 7; the rest of the 17 files were the same. These are dated observations, not a certification of any project, and a later compiler or commit may change the result.

<script type="application/ld+json">{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "Does Bend 2 support formal verification?", "acceptedAnswer": {"@type": "Answer", "text": "Yes. Bend 2 programs can state laws and supply proofs that the checker accepts. bend PROOF.bend --check-only runs the ordinary checker, and bend PROOF.bend --verdict rechecks the proof with the BendTT kernel."}}, {"@type": "Question", "name": "What is the difference between --check-only and --verdict?", "acceptedAnswer": {"@type": "Answer", "text": "--check-only runs Bend's ordinary checker. --verdict runs that check and then rechecks the program with the BendTT kernel, which needs a built kernel binary. In our December 2026 runs on Bend 2.0.40 and 2.0.41, every passing verdict run logged one kernel call."}}, {"@type": "Question", "name": "Does a passing Bend proof mean the whole application is correct?", "acceptedAnswer": {"@type": "Answer", "text": "No. A passing proof covers the stated laws under the project's assumptions. Projects in the rerun list trusted parts such as networking code, the compiler, Python implementations or synthetic test coverage outside their proofs."}}]}</script>
