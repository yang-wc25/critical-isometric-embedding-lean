# Reading the proof

[Theorem and build instructions](../README.md) · [Verification record](VERIFICATION.md)

## 1. Start with the map

[MainTheorem.lean](../MainTheorem.lean) expands the quantifiers in
[`PrescribedMetricTarget`](../src/CriticalEmbedding/Foundations/Target.lean#L41).
The notation `E k` stands for Euclidean space with coordinates indexed by
`Fin k`. For every sufficiently large $n$ and every admissible $(M,g)$,
the existential quantifier introduces **one map** $F$ before the four conclusions.

| Lean expression | Meaning |
| --- | --- |
| `ContMDiff … ∞ F` | $F$ is smooth. |
| `IsEmbedding F` | $F$ is a homeomorphism onto its image. |
| `∀ x, Function.Injective (mfderiv … F x)` | Its derivative is injective at every point. |
| `inducedMetric … F = fun x => (g.inner x).toLinearMap₁₂` | At every point, the inner product of the images of two tangent vectors equals their given inner product. |

The last equality is an equality of bilinear forms. In particular, it
specifies the Riemannian pullback metric. The topological embedding
conclusion makes a separate assertion about distinct points.

## 2. See how the limit is constructed

A useful place to enter the proof is the definition of
[`installedQuarticSeries`](../src/CriticalEmbedding/Endpoint/InstalledQuarticEndpoint.lean#L53).
Write $F_*$ for the installed reference map, $p_j$ for the position in
the $j$-th state and $s,\mu$ for the two fixed scales. The map is

$$
F(x) = F_*(x) + \sum_{j=0}^{\infty} (s\mu)\big(p_{j+1}(x)-p_j(x)\big).
$$

The point of [`RecordedPacketRun`](../src/CriticalEmbedding/Feedback/RecordedPacketContinuation.lean#L192)
is that the terms in this sum are drawn from the very sequence of states
whose steps satisfy the correction estimates. It records each step and
gives a [`PrescribedMetricWitness`](../src/CriticalEmbedding/Endpoint/ManifoldCases.lean#L34)
for this series.

Two different estimates matter at the limit.

- **Metric equality.** [`prescribed_metric_of_derivative_limit`](../src/CriticalEmbedding/Foundations/Phase1/Interfaces.lean#L114)
  gives the basic limiting argument. For each pair of tangent vectors,
  the derivatives converge and the metric error tends to zero. The limits
  identify the induced metric with the prescribed one.
- **Separation of points.** [`heightMargins`](../src/CriticalEmbedding/Reference/InterfaceDraft.lean#L42)
  records a lower bound proportional to intrinsic distance within a
  component and a positive gap between distinct components.
  [`exists_fixed_reached_packet_endpoint`](../src/CriticalEmbedding/Feedback/RecordedPacketContinuation.lean#L228)
  reserves room for the perturbation using these two bounds.
  [Compactness and positive definiteness](../src/CriticalEmbedding/Foundations/Phase1/Interfaces.lean#L163)
  then give the topological embedding and the injective derivative from
  smoothness, injectivity and metric equality.

## 3. Find the finite step that makes the limit possible

```mermaid
flowchart TD
    A["Uniform dimension bound"] --> B["Reference map, atlas and sampling data"]
    B --> C["Two-band correction at a reached state"]
    B --> D["Height margins and perturbation bound"]
    C --> E["A sequence of recorded corrections"]
    D --> F["Smooth isometric embedding"]
    E --> F
```

The reduction in
[`prescribedMetricTarget_of_twoBand_radial_step`](../src/CriticalEmbedding/Feedback/Neon2TwoBandRootEntrance.lean#L132)
is easiest to read starting at the [contradiction argument](../src/CriticalEmbedding/Feedback/Neon2TwoBandRootEntrance.lean#L913).
If the desired embedding did not exist, there would have to be a stage and
a state reached by the construction where the finite correction fails.
Indeed, [solutions at all reached states](../src/CriticalEmbedding/Feedback/RecordedPacketContinuation.lean#L107)
provide [continuation](../src/CriticalEmbedding/Feedback/RecordedPacketContinuation.lean#L148)
and hence a limit with the required properties.

[`exists_stage_twoBand_closure_pack`](../src/CriticalEmbedding/Feedback/Neon2MainStageClosure.lean#L240)
provides the finite correction. At each stage it fixes a positive amplitude
bound **before** the individual state is specified. For a state within that
bound, it constructs two bands using the same family of local regions.
The chosen nodes and their associated data must satisfy the estimates
together. The [two-band assembly](../src/CriticalEmbedding/Feedback/Neon2MainTwoBandAssembly.lean)
combines them, ruling out the [failed step](../src/CriticalEmbedding/Feedback/Neon2TwoBandRootEntrance.lean#L1345).

[`prescribedMetricTarget_unconditional`](../src/CriticalEmbedding/Feedback/Neon2UnconditionalMain.lean#L80)
supplies this argument at every stage. The stage-zero bound enters the
initial amplitude choice. Successor bounds constrain later stages. For
an empty manifold the construction uses a family with zero members.

## 4. Trace the input choices

The witness for $n_0$ is
[`originalMeasuredThreshold`](../src/CriticalEmbedding/Coefficients/NativePurchasedTerminalWidthsCore.lean#L1295),
the maximum of three bounds. It is [chosen before the source manifold and metric](../src/CriticalEmbedding/Feedback/Neon2TwoBandRootEntrance.lean#L372).
The theorem makes no assertion of optimality for that threshold.

| Part of the construction | Source |
| --- | --- |
| Reference immersion, height map, charts and sampling data | [Quadratic sampling](../src/CriticalEmbedding/Feedback/Neon2RootQuadraticSampling.lean#L82) |
| Local coordinates and the smoothing schedule | [Geometry](../src/CriticalEmbedding/Coefficients/NativeElectionScalarEntries.lean#L45) · [Two-column smoothing](../src/CriticalEmbedding/Coefficients/NativeTwoColumnSchedule.lean#L65) |
| Orders and the choice of a common history | [Stage orders](../src/CriticalEmbedding/Feedback/Neon2MainStageOrders.lean) · [Polar construction](../src/CriticalEmbedding/Coefficients/NativePolarAxisInstallation.lean#L770) |
| Estimates for conditioning and transport | [Conditioning](../src/CriticalEmbedding/Feedback/Neon2MainCbkSlotBounds.lean#L190) · [Transport](../src/CriticalEmbedding/Feedback/Neon2MainCbkTransportBounds.lean#L186) |
| Simultaneous selection on two partitions | [Open strata](../src/CriticalEmbedding/Feedback/Neon2TwoPartitionOpenStrata.lean#L130) |
| Uniform convergence estimates for the physical series | [Local construction](../src/CriticalEmbedding/Endpoint/LocalConstruction.lean#L341) |

Module names such as `Neon2`, `NewBatch` and `ThirdBatch` are inherited
from the development archive. The links above follow the mathematics
across those namespaces.
