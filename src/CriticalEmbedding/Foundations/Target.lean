import GlobalEmbedding.Paper.InducedMetric
import Mathlib.Geometry.Manifold.VectorBundle.Riemannian
import Mathlib.Geometry.Manifold.IsManifold.InteriorBoundary

/-!
# The prescribed-metric statement

The definitions here fix the manifold hypotheses, the dimension of the
target and the quantifier order. The proof is supplied separately in
`CriticalEmbedding.Feedback.Neon2UnconditionalMain`.
-/

noncomputable section
open Set Manifold Bundle Topology
open scoped ContDiff ENNReal

namespace CriticalEmbedding
universe u

/-- The critical Euclidean dimension, computed in the natural numbers. -/
def criticalDim (n : ℕ) : ℕ := n * (n + 1) / 2

abbrev E (n : ℕ) := EuclideanSpace ℝ (Fin n)

/-- Quantified prescribed-metric statement at one dimension. -/
def PrescribedMetricAt (n : ℕ) : Prop :=
  ∀ (M : Type u) [TopologicalSpace M] [T2Space M] [CompactSpace M]
    [ChartedSpace (E n) M] [IsManifold 𝓘(ℝ, E n) ∞ M]
    [BoundarylessManifold 𝓘(ℝ, E n) M],
    ∀ (g : ContMDiffRiemannianMetric 𝓘(ℝ, E n) ∞ (E n)
      (TangentSpace 𝓘(ℝ, E n) : M → Type _)),
      ∃ F : M → E (criticalDim n),
        ContMDiff 𝓘(ℝ, E n) 𝓘(ℝ, E (criticalDim n)) ∞ F ∧
        IsEmbedding F ∧
        (∀ x : M, Function.Injective
          (mfderiv 𝓘(ℝ, E n) 𝓘(ℝ, E (criticalDim n)) F x)) ∧
        GlobalEmbedding.Paper.inducedMetric (I := 𝓘(ℝ, E n)) F =
          (fun x => (g.inner x).toLinearMap₁₂)

/-- Proof target: the dimension threshold precedes the choice of manifold and metric. -/
def PrescribedMetricTarget : Prop :=
  ∃ n₀ : ℕ, ∀ n : ℕ, n₀ ≤ n → PrescribedMetricAt.{u} n

end CriticalEmbedding
