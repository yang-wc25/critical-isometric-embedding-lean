# Isometric embeddings in the critical dimension

**[MainTheorem.lean](MainTheorem.lean) states the theorem in full and gives its Lean proof.**
[Proof guide](docs/PROOF_GUIDE.md) · [Verification](docs/VERIFICATION.md) · [Passing build](https://github.com/yang-wc25/critical-isometric-embedding-lean/actions/runs/52097394163/job/161090892101)

There exists a dimension threshold $n_0$ such that for every $n \ge n_0$,
every closed smooth Riemannian $n$-manifold $(M,g)$ admits a smooth isometric embedding

$$
F \colon M \longrightarrow \mathbb{R}^{n(n+1)/2},
\qquad F^*\langle\cdot,\cdot\rangle = g.
$$

The threshold is uniform in the manifold and its metric. The target dimension
is the number of independent entries of a symmetric $n \times n$ matrix.
The source is compact, Hausdorff and without boundary. Its tangent bundle
need not be trivial. Empty and disconnected manifolds are included.

## Where to read

| Question | Start here |
| --- | --- |
| What exactly does Lean prove? | [MainTheorem.lean](MainTheorem.lean) · `CriticalEmbedding.critical_dimension_isometric_embedding` |
| Where are the quantifiers and the metric defined? | [Target.lean](src/CriticalEmbedding/Foundations/Target.lean) · `PrescribedMetricAt` and `PrescribedMetricTarget` |
| How is the dimension threshold chosen? | [NativePurchasedTerminalWidthsCore.lean](src/CriticalEmbedding/Coefficients/NativePurchasedTerminalWidthsCore.lean) · `originalMeasuredThreshold` |
| How are the steps combined? | [Neon2UnconditionalMain.lean](src/CriticalEmbedding/Feedback/Neon2UnconditionalMain.lean) · `prescribedMetricTarget_unconditional` |
| Why does one map satisfy all the conclusions? | [RecordedPacketContinuation.lean](src/CriticalEmbedding/Feedback/RecordedPacketContinuation.lean) · `RecordedPacketRun` |

## Check the proof

With [Elan](https://github.com/leanprover/elan) installed, run these commands
from the repository root.

```sh
lake exe cache get
lake build
lake env lean MainTheorem.lean
```

The last command prints the axiom dependencies of the public theorem.
The [recorded check](docs/VERIFICATION.md#recorded-verification) found
exactly `propext`, `Classical.choice`, and `Quot.sound`.
A first build compiles a large library. The [verification guide](docs/VERIFICATION.md)
explains how to resume it or run the check on GitHub.

To use the result in Lean after building the project, import the public entry point.

```lean
import MainTheorem

#check CriticalEmbedding.critical_dimension_isometric_embedding
```

## Sources

The project pins Lean **4.35.0**, [Mathlib](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679)
and the [global embedding library](https://github.com/yang-wc25/global-embedding-lean/tree/3f5c2a6bc0c9e1e7ebfb8160b1695c19ff6d4a7b).
The latter supplies reusable geometry and analysis. Its small-image theorem
for parallelizable manifolds has different hypotheses and a different target dimension.

[Source modules](src/CriticalEmbedding) · [Third-party notices](THIRD_PARTY/README.md) · [Development archive](https://github.com/yang-wc25/global-isometric-embedding-lean/tree/9bd2a3e395efc67c8c4f6f200f6be1295caf6c60)
