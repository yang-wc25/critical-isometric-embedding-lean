import CriticalEmbedding.Feedback.Neon2UnconditionalMain

/-!
# Smooth isometric embeddings in the critical dimension

For all sufficiently large n, each closed smooth Riemannian n-manifold
admits a smooth isometric embedding in Euclidean space of dimension n(n+1)/2.

Here `E k` abbreviates `EuclideanSpace ℝ (Fin k)`. The threshold is chosen
before the dimension, the manifold and its metric. All four conclusions
refer to the same map.
-/

noncomputable section
open Set Manifold Bundle Topology
open scoped ContDiff ENNReal

namespace CriticalEmbedding

universe u

/-- The critical-dimensional isometric embedding theorem for closed manifolds. -/
theorem critical_dimension_isometric_embedding :
    ∃ n₀ : ℕ, ∀ n : ℕ, n₀ ≤ n →
      ∀ (M : Type u) [TopologicalSpace M] [T2Space M] [CompactSpace M]
        [ChartedSpace (E n) M] [IsManifold 𝓘(ℝ, E n) ∞ M]
        [BoundarylessManifold 𝓘(ℝ, E n) M],
      ∀ (g : ContMDiffRiemannianMetric 𝓘(ℝ, E n) ∞ (E n)
        (TangentSpace 𝓘(ℝ, E n) : M → Type _)),
        ∃ F : M → E (n * (n + 1) / 2),
          ContMDiff 𝓘(ℝ, E n) 𝓘(ℝ, E (n * (n + 1) / 2)) ∞ F ∧
          IsEmbedding F ∧
          (∀ x : M, Function.Injective
            (mfderiv 𝓘(ℝ, E n) 𝓘(ℝ, E (n * (n + 1) / 2)) F x)) ∧
          GlobalEmbedding.Paper.inducedMetric (I := 𝓘(ℝ, E n)) F =
            (fun x => (g.inner x).toLinearMap₁₂) :=
  Feedback.Neon2UnconditionalMain.prescribedMetricTarget_unconditional.{u}

end CriticalEmbedding

#print axioms CriticalEmbedding.critical_dimension_isometric_embedding
