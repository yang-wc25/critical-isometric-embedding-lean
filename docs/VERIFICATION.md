# Verifying the theorem

[Main statement](../MainTheorem.lean) · [Proof guide](PROOF_GUIDE.md) · [GitHub Actions](https://github.com/yang-wc25/critical-isometric-embedding-lean/actions/workflows/lean-check.yml)

## Recorded verification

The [GitHub Actions build](https://github.com/yang-wc25/critical-isometric-embedding-lean/actions/runs/52097394163/job/161090892101)
of [commit `0d8cd5c`](https://github.com/yang-wc25/critical-isometric-embedding-lean/tree/0d8cd5cd0b0f97eb4a7ef9d9d269f677d47123f9)
passed on 27 December 2026 with Lean 4.35.0 on Linux. The job restored
2,497 local modules from a matching checkpoint and added 77 completed
modules from parallel builds. Lake compiled the remaining local module,
`CriticalEmbedding.Feedback.Neon2UnconditionalMain`, and the public
`MainTheorem` entry point. The complete build finished successfully.

The job then checked `MainTheorem.lean` separately and imported it from
a second Lean file. The public theorem supplied a proof of
`CriticalEmbedding.PrescribedMetricTarget.{u}` directly, with no extra
hypotheses. Both declarations reported exactly the following axioms.

```text
propext
Classical.choice
Quot.sound
```

## Build from a fresh checkout

Install [Elan](https://github.com/leanprover/elan) and Git, then run

```sh
git clone https://github.com/yang-wc25/critical-isometric-embedding-lean.git
cd critical-isometric-embedding-lean
lake exe cache get
lake build
lake env lean MainTheorem.lean
```

[lean-toolchain](../lean-toolchain) selects Lean 4.35.0.
[lakefile.lean](../lakefile.lean) pins Mathlib and the global embedding
library. [lake-manifest.json](../lake-manifest.json) records the dependency revisions.
Keep this manifest when reproducing the build.

The cache command fetches Mathlib's compiled dependencies. The default
Lake target builds `MainTheorem` together with its transitive imports.
A cold build can take many hours. If interrupted, run `lake build` again
in the same checkout to reuse completed work. On memory-constrained Linux
machines, `LEAN_NUM_THREADS=2 lake build` limits concurrency.

## Check the statement and its axioms

The last command above elaborates the public statement and runs
`#print axioms`. The expected set is

```text
[propext, Classical.choice, Quot.sound]
```

To check the statement against the separately defined target, put the
following in a new file named `Check.lean` and run `lake env lean Check.lean`.

```lean
import MainTheorem

universe u
example : CriticalEmbedding.PrescribedMetricTarget.{u} :=
  CriticalEmbedding.critical_dimension_isometric_embedding.{u}

#print axioms CriticalEmbedding.critical_dimension_isometric_embedding
#print axioms CriticalEmbedding.Feedback.Neon2UnconditionalMain.prescribedMetricTarget_unconditional
```

The example uses the public theorem directly. Both axiom queries should
return the same three names. A `sorryAx` or any additional axiom is a
failed check. These reports describe the dependencies of the two named
theorems. They do not certify a correspondence with an external manuscript.

For a project that also uses the parallelizable result, the underlying
proof has a unique module path. This avoids ambiguity between the two
repositories' files named `MainTheorem.lean`.

```lean
import CriticalEmbedding.Feedback.Neon2UnconditionalMain

#check CriticalEmbedding.Feedback.Neon2UnconditionalMain.prescribedMetricTarget_unconditional
```

## Run the check on GitHub

The manual [verification workflow](../.github/workflows/lean-check.yml)
builds the project on Linux. Select **Run workflow** and enable the fresh
build option to ignore previous project checkpoints. The
[build job](../.github/workflows/lean-build.yml) can resume on another
runner when its time budget expires. Checkpoints are keyed by the source
tree, public entry point, toolchain, Lake configuration and manifest.

When a checkpoint exists, the optional parallel mode builds six groups of
imports on separate runners. Each shares newly completed modules for one
day. The final runner combines these files, keeps existing modules intact
and runs Lake on the complete proof. The fresh build option takes priority
over parallel mode.

A successful check requires a complete build, a separate elaboration of
`MainTheorem.lean`, an import test and both axiom reports. The last runner
fails if the build is still incomplete.

## Continue a large build in parallel

The optional [parallel workflow](../.github/workflows/lean-parallel.yml)
reads checkpoints from a specified verification run. It leaves that run
and its cache intact. Give each parallel run a label. One possible grouping is
`bounds: Neon2MainCbkSlotBounds Neon2MainCbkTransportBounds; links: NativeLinkedSmallTotal`.
The planner skips complete targets and rejects groups with shared missing
imports. Compile these shared imports first.

Each runner publishes newly completed modules and a manifest every 30
minutes while Lake continues. To combine results, supply the parallel run
IDs in the previous runs field, separated by spaces, within three days.
Only builds of the same sources and toolchain on the main branch qualify.
Leave the groups field empty for the **full verification**. It restores
the latest matching main checkpoint, adds missing modules and runs the
default Lake target, import test and both axiom checks. An individual
group finishing is evidence only for its requested targets.

## Provenance

This edition follows all project imports of
`CriticalEmbedding.Feedback.Neon2UnconditionalMain` at
[development commit 9bd2a3e](https://github.com/yang-wc25/global-isometric-embedding-lean/tree/9bd2a3e395efc67c8c4f6f200f6be1295caf6c60).
Its 2,575 local modules are under [src/CriticalEmbedding](../src/CriticalEmbedding).
The module names and mathematical declarations are retained. Editorial
changes remove development notes, profiling options, diagnostic output
and repeated queries. The public statement, reading guide and verification
workflow are specific to this edition.

The [original build](https://github.com/yang-wc25/global-isometric-embedding-lean/actions/runs/51908582804)
checked the underlying theorem and its single-stage construction on
26 December 2026. Its [receipt](https://github.com/yang-wc25/global-isometric-embedding-lean/blob/e8002bb562fd60bd233760c45be7ed327d90c078/runs/20261226-062413-gh51908582804/receipt.json)
and [compiler output](https://github.com/yang-wc25/global-isometric-embedding-lean/blob/e8002bb562fd60bd233760c45be7ed327d90c078/runs/20261226-062413-gh51908582804/build.log)
are preserved in the development repository. The Actions page linked at
the top records builds of this edition.
