---
title: "Bend 2 Formal Verification: What Real Projects Prove"
description: "We reran 17 proof files from Bend 2 directory projects on Bend 2.0.40. See what each one checks, what it trusts, and why two checks failed."
published_at: 2026-12-07
updated_at: 2026-12-14
author: Built with Bend
keywords: [Bend formal verification, Bend 2 formal verification, Bend 2 proofs, Bend verdict]
topics: [Bend 2, Proofs, Formal verification]
---

**Formal verification in Bend 2** means writing the rules your code must follow as laws, usually in `LAWS.bend`, and supplying proofs that the checker accepts, usually in `PROOF.bend`. `bend PROOF.bend --check-only` runs Bend's ordinary checker. `bend PROOF.bend --verdict` checks it and then rechecks it with BendTT, the kernel the Bend 2.0.40 help text calls “the proven kernel.”

That explains the mechanism. It doesn't tell you what people have actually verified. We found 19 directory projects that make formal-verification claims or use Bend proofs. On December 7, 2026, we cloned their repositories at their current commits. In 13 of them we found top-level proof entry files and ran every one: 17 files in total.

The short version: **15 files passed both `--check-only` and `--verdict` on Bend 2.0.40 (Linux x86-64), with exactly one kernel call logged for each verdict run. Two failed, and both failures are informative.** None of those passes covers a whole application. Each covers specific stated laws, under the assumptions its authors write down.

## What we reran and what passed

Each project has its own scope. The middle column comes from the project's laws and README, not from our own review of every proof. “Both pass” means `--check-only` and `--verdict` each ended with `ALL PROOFS CHECK`.

| Project | What the checked laws cover | Result |
| --- | --- | --- |
| [Proven Mobile Core](/projects/proven-mobile-core/) | Pure 5G AMF/SMF registration, session and handover rules | Both pass |
| [FlashProve verifier](/projects/flashprove-verifier-in-bend-2/) | 25 arithmetic and byte-packing laws for the verifier's kernels | Both pass |
| [Learn formal verification: TLA+ and Bend 2](/projects/learn-formal-verification-tla-and-bend-2/) (2 files) | An idempotent-payment invariant, plus the stock-reservation proofs | Both pass |
| [Stock reservation verification](/projects/stock-reservation-verification-in-bend-2/), original | The original stock-reservation function | Both pass |
| [Verified Application Harness](/projects/verified-application-harness/) (2 files) | Library-loan and job-cancellation workflow rules | Both pass |
| [belajar-fv](/projects/belajar-fv/) (2 files) | Discount and withdrawal rules, used as models for JavaScript tests | Both pass |
| [bend2lean](/projects/bend2lean/) | Polynomial and natural-number laws behind a Taylor-shift example | Both pass |
| [lawful-words](/projects/lawful-words/), [lawful-arrays](/projects/lawful-arrays/), [lawful-bytes](/projects/lawful-bytes/), [lawful-fields](/projects/lawful-fields/), [lawful-halves](/projects/lawful-halves/) | U32 arithmetic, arrays, packed bytes, decimal fields and fork-join task trees | Both pass |
| [Stock reservation verification](/projects/stock-reservation-verification-in-bend-2/), AI-altered | The changed function, with two proofs deliberately removed | **Fails:** 2 open goals |
| [ProofPack State](/projects/proofpack-state/) | A finite-set and reachability core for Git object state | **Fails:** name clash on 2.0.40 |

The checked files were `kernel/PROOF.bend` in Proven Mobile Core, `bend/uc1` and `bend/uc2` in the TLA+ study, `v0/` and `v1/` in the stock-reservation project, `examples/taylor/PROOF.bend` in bend2lean, the root `PROOF.bend` in FlashProve, ProofPack and the lawful libraries, and the `PROOF.bend` in each contract or exercise folder of the Verified Application Harness and belajar-fv. We ran `--verdict` only on files that passed the ordinary check.

To confirm that `--verdict` actually reached the kernel, we pointed the `BENDTT` environment variable at a small wrapper that logged each call before running the real BendTT binary. Every passing verdict run logged one call. Replacing the kernel with `/bin/false` made the same command fail with “BendTT infrastructure: kernel exited 1 without a verdict,” so a pass wasn't produced without the kernel.

Six listings were outside the rerun: [Bean](/projects/bean/), [BendVerify](/projects/bendverify/), [ProofGuard](/projects/proofguard/), [Quarter Prime Certificate](/projects/quarter-prime-certificate/), [metaproof](/projects/metaproof/) and [Bend2LegalInspector](/projects/bend2legalinspector/). We didn't find a top-level `PROOF.bend` entry file in them, or they rely on their own scripts and pinned toolchains. Read that as “not rerun here,” not as “unproven.”

## Added December 14: a verified SQL builder on Bend 2.0.41

[bend-orm](/projects/bend-orm/) joined the directory on December 13. It builds SQLite queries in Bend 2 and compiles each one to SQL text plus a separate list of parameters. Its `LAWS.bend` states 27 laws, and its `PROOF.bend` proves them. The project pins Bend 2.0.41, released December 10, so we checked it on that version instead of adding it to the 2.0.40 table above.

At commit [ea65bba](https://github.com/tryapparent/bend-orm/tree/ea65bba42cb3fbdc77e74b0739d2b3cc750cc219), on Linux x86-64, `bend PROOF.bend --check-only` and `bend PROOF.bend --verdict` both passed, and the verdict run logged one kernel call. Bend 2.0.40 accepted the ordinary check too. As a control, we changed one law to claim that compiling a list of queries yields one extra statement; the ordinary check then failed at that proof.

The README lists four guarantees. The laws behind them come in two kinds:

- **Laws for every input.** Twenty-one laws show that, from the starting state and through every kind of query node, the next `?N` placeholder number is always one more than the number of parameters collected so far. One law shows that compiling N queries yields N statements. Two show that every quoted identifier starts with `"` and every quoted literal starts with `'`.
- **Laws about one example.** Injection isolation, doubling of embedded double quotes and the empty `IN` list are each proved for one fixed input. For example, the text `'; DROP TABLE users; --` passed as a value compiles to `?1`, and the string stays in the parameter list. That is a useful regression check, not a proof that every input is isolated.

The proofs cover the pure query compiler. They don't cover the raw SQL escape hatch (`Orm.raw`), the Cloudflare D1 HTTP client and row decoder, or SQLite itself. The project tests those parts with a live SQLite suite, which we didn't run.

## Two failures worth reading

**The intentional one.** The [stock reservation project](https://github.com/Mateus-Gabardo/bend2-verification-impl/tree/e999a45b9da978c88840d3310090acf55ca0714b) is a Portuguese-language experiment. Its `v1/` folder holds a version of the search function changed by an AI model, with the proofs for two laws (P1 and P2) taken out. Bend 2.0.40 reported exactly what the file header predicts:

```text
SOME PROOFS FAIL
Error: 2 TODOs found.
The code is incomplete, and not a valid proof yet.
```

The README says the unit tests miss the bug because none of them requests all the available stock. The failed proof is the useful result: an open goal is visible in the checker output, while a missing test is silent.

**The version one.** [ProofPack State](https://github.com/bkase/proofpack-state/tree/886f4677910a4256daec2054bac488c4d6fc4bb5) pins Bend 2.0.32 in `toolchain.lock.json`; its bootstrap script checks the archive's SHA-256 and its `tools/bend` wrapper ignores whatever `bend` is on your PATH. Under 2.0.40 the check stopped immediately:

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

**Learning by comparison.** The [TLA+ and Bend 2 study](https://github.com/derangga/learn-fv/tree/1b3bd30268d82e760e746ff21f2c52fd959dae62) checks the same properties in both tools and records where each broke, including a TLC bound it calls a recorded wall. [belajar-fv](https://github.com/algonacci/belajar-fv/tree/ec5f161e695896bd5904f01a0c030f9ee8d863ca), an Indonesian tutorial for JavaScript developers, proves the rules in Bend and then tests the JavaScript code against those models. Its learning goals include why a passing proof does not automatically mean the program is correct.

**Checking with a second system.** [bend2lean](https://github.com/alstrup/bend2lean/tree/b9098de0ae45de49d1c6583eccae0302126f7e0e) translates Bend definitions, laws and proofs into Lean 4 so Lean's kernel can recheck them. The [Verified Application Harness](https://github.com/zrack/verified-application-harness-public/tree/f74b0186b995869cab4f01e1bd5ae18e4e602c86) keeps Bend 2 as one engine beside Lean 4, Dafny and Python reference checks, and reports three results separately: a verified model covers its named laws and assumptions, a target pass covers only the application cases that ran, and an execution status says whether the required checks finished.

## What a green verdict leaves open

Every project above draws a line somewhere. Before relying on a “proven” label, find that line in the README:

- **The model versus the program.** [metaproof](https://github.com/editnori/metaproof)'s listing notes that its Bend laws don't establish the correctness of its Python meta-analysis code.
- **One verifier versus another.** The [FlashProve verifier](https://github.com/AbdelStark/fv-flashprove-bend-verifier/tree/d60748c880f6a8a31fd80ec8a97b0e23732ec382) proves its arithmetic kernels and tests whole-call agreement with the reference verifiers, but lists end-to-end soundness as open: no formal proof yet shows that Bend acceptance implies FlashProve's Lean acceptance for every supported input.
- **Proofs versus computation.** [Quarter Prime Certificate](https://github.com/Jaredcastorena/quarter-prime-certificate) describes its results as computer-assisted mathematical statements, not universal Bend kernel proofs.
- **Synthetic versus real-world coverage.** [Bend2LegalInspector](https://github.com/yehortuchkovde/Bend2LegalInspector) reports zero false passes on 263 synthetic cases and 0/9 coverage of public regulatory examples, and says legal coverage is partial.

## Rerun a project's proofs yourself

1. **Find the entry file.** Look for `PROOF.bend` (sometimes per module, such as `kernel/PROOF.bend`) and the command in the README. Checking `LAWS.bend` alone does not check the proofs.
2. **Match the compiler.** Run `bend version` and compare it with any pin in the repository. If the project ships a bootstrap script or lock file, use it before reporting a failure.
3. **Run the ordinary check.** `bend PROOF.bend --check-only` should end with `ALL PROOFS CHECK`. Treat `TODOs found` as an open goal, not a flaky result.
4. **Run the kernel check when it matters.** `bend PROOF.bend --verdict` needs a built BendTT kernel. Bend 2.0.40 and 2.0.41 each build one with the matching Lean toolchain (2.0.41 asks for Lean v4.34.0) or use the binary named by `$BENDTT`. The kernel source differs between those two releases, so build the kernel for the compiler you are running. If the kernel is missing, the command reports an infrastructure error rather than a verdict.
5. **Record the boundary.** Write down the commit, the compiler version, both results and the project's own list of trusted or untested parts.

For a first law of your own, including a deliberately broken proof and the difference between the two checking modes, follow the [step-by-step Bend 2 proof workflow](/blog/bend-2-proof-workflow). To browse more projects, start with the [Bend 2 project directory](/).

Our December 7 rerun used Bend 2.0.40 on Linux x86-64 at the commits linked above, and the December 14 bend-orm check used Bend 2.0.41. It is a dated observation, not a certification of any project, and a later compiler or commit may change the result.

<script type="application/ld+json">{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "Does Bend 2 support formal verification?", "acceptedAnswer": {"@type": "Answer", "text": "Yes. Bend 2 programs can state laws and supply proofs that the checker accepts. bend PROOF.bend --check-only runs the ordinary checker, and bend PROOF.bend --verdict rechecks the proof with the BendTT kernel."}}, {"@type": "Question", "name": "What is the difference between --check-only and --verdict?", "acceptedAnswer": {"@type": "Answer", "text": "--check-only runs Bend's ordinary checker. --verdict runs that check and then rechecks the program with the BendTT kernel, which needs a built kernel binary. In our December 7, 2026 rerun on Bend 2.0.40, every passing verdict run logged one kernel call."}}, {"@type": "Question", "name": "Does a passing Bend proof mean the whole application is correct?", "acceptedAnswer": {"@type": "Answer", "text": "No. A passing proof covers the stated laws under the project's assumptions. Projects in the rerun list trusted parts such as networking code, the compiler, Python implementations or synthetic test coverage outside their proofs."}}]}</script>
