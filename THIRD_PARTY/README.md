# Third-party sources

## Atlas

The three Lean files in [NewBatch10/Atlas](../src/CriticalEmbedding/NewBatch10/Atlas)
were adapted from [facebookresearch/atlas-lean at 5cf485c](https://github.com/facebookresearch/atlas-lean/tree/5cf485caafa7e15346bbd096a9e81dccd67aeee9).
They retain their original copyright headers, upstream paths and adaptation
notes. The [accompanying license](../src/CriticalEmbedding/NewBatch10/Atlas/LICENSE)
is distributed alongside them. These files and that license are unchanged
from the development archive.

## Sphere Eversion

[FullImmersionRelation.lean](../src/CriticalEmbedding/NewBatch02/FullImmersionRelation.lean)
adapts the chart calculation of the immersion relation from
[Sphere Eversion](https://github.com/leanprover-community/sphere-eversion/blob/33ab3d626854a0f0f04ed5772e3102d652e96475/SphereEversion/Global/Immersion.lean)
to the jets used here. The principal-slice argument uses a codimension
estimate on the entire tangent fibre. See the [Apache 2.0 license](Apache-2.0.txt).

## Mathlib

Two adaptations are identified at their points of use.

- [HeightCharts.lean](../src/CriticalEmbedding/Reference/HeightCharts.lean)
  adapts Sébastien Gouëzel's segment estimate in
  [Geometry/Manifold/Riemannian/Basic.lean](https://github.com/leanprover-community/mathlib4/blob/56a005855ea17e0b0958f73ec801ae140b0a1679/Mathlib/Geometry/Manifold/Riemannian/Basic.lean)
  to a chart centred at a third point.
- [MetricReserve.lean](../src/CriticalEmbedding/Reference/MetricReserve.lean)
  adapts the recovery of a bilinear form in local coordinates from
  [Topology/VectorBundle/Riemannian.lean](https://github.com/leanprover-community/mathlib4/blob/56a005855ea17e0b0958f73ec801ae140b0a1679/Mathlib/Topology/VectorBundle/Riemannian.lean)
  for a uniform bound on a compact base.

The [Apache 2.0 license](Apache-2.0.txt) covers these upstream sources.
The pinned [global embedding dependency](https://github.com/yang-wc25/global-embedding-lean/tree/3f5c2a6bc0c9e1e7ebfb8160b1695c19ff6d4a7b/THIRD_PARTY)
retains separate notices for the code it distributes.
