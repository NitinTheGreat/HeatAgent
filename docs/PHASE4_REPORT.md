# HeatAgent — Phase 4 Report: Deep-Learning Benchmark

**Scope:** a CNN on satellite image patches, a hybrid CNN that also sees the tabular
features, and a GraphSAGE network on the spatial neighbour graph — all benchmarked against
the Phase 3 XGBoost baseline under the identical spatial protocol. This is a comparison
study, not a replacement.

> **Verdict.** No deep model earns a switch. The hybrid CNN beats XGBoost on the held-out
> neighbourhoods (+0.101 R²) but is behind on the better-powered 5-fold average (−0.043 R²)
> with roughly twice the fold-to-fold instability. A single-draw win contradicted by the
> averaged estimate is not enough. **XGBoost remains the working model for Phases 5–7.**

---

## 1. Smoke tests

Every training script supports `--smoke-test` (200 samples, 2 epochs). All three were run
before any full training, as required, and the first one **caught a real design fault**:

| Script | Result | Time |
|---|---|---|
| `train_cnn --variant image` | pipeline ran, **R² ≈ −3,600** | 6.6 s |
| `train_cnn_hybrid` | pipeline ran, R² ≈ −2,900 | 6.5 s |
| `train_gnn` | pipeline ran, R² ≈ −0.02 | 3.3 s |

The UHI Index sits at ~1.0 with a standard deviation of 0.016, so a freshly initialised
network starts roughly a thousand standard deviations from the answer and spends its whole
budget travelling to the offset rather than learning signal. The target is now standardised
on each fold's training rows and inverted before scoring, so every metric stays in index
units and remains directly comparable to Phase 3. Re-run smoke tests then returned sane
values (R² ≈ 0.01–0.03 on 200 samples for 2 epochs, which is what "barely trained" should
look like).

The GNN smoke test was already sane, because its features are standardised and its target
scaling mattered less at 22k parameters — but it got the same fix for consistency.

---

## 2. Hardware and cost

| | |
|---|---|
| GPU | NVIDIA GeForce RTX 3050 Laptop, **4 GB VRAM**, 40 W TGP |
| torch | 2.5.1+cu121, CUDA available, mixed precision on |
| Peak VRAM — CNN / hybrid | **1.69 GB** of 4.29 GB (61% headroom) |
| Peak VRAM — GNN | 0.10 GB |
| Batch size | 32 (config constant, `--batch-size` to override) |

| Model | Params | Train time |
|---|---|---|
| GraphSAGE | 22,145 | **41 s** |
| CNN (image) | 212,097 | 1,064 s (18 min) |
| CNN + tabular (hybrid) | 217,921 | 1,505 s (25 min) |
| XGBoost (Phase 3, CPU) | — | 334 s |

**One performance fix was necessary.** The first full CNN run fancy-indexed a 687 MB memmap
once per batch, leaving the GPU at 33% utilisation and putting the run on course for roughly
eight hours. The patch array is fp16 and fits in 4 GB alongside a small model, so it is now
uploaded to the device once and every batch is a device-side gather, with normalisation and
augmentation done there too. The same run then took 18 minutes.

---

## 3. Comparison

RMSE and MAE are given as a percentage of the target standard deviation (0.016298), because
the UHI Index only varies by ±0.016 across the whole city. **±fold** is the standard
deviation of R² across the five spatial folds.

| Model | Spatial R² | ±fold | Spatial RMSE | % of std | Held-out R² | Random R² | Params | Train s |
|---|---|---|---|---|---|---|---|---|
| Mean predictor | −0.011 | 0.030 | 0.016383 | 100.5% | — | −0.000 | — | — |
| Linear regression | 0.228 | 0.080 | 0.014323 | 87.9% | — | 0.329 | — | — |
| Random forest | 0.406 | 0.085 | 0.012560 | 77.1% | — | 0.941 | — | — |
| **XGBoost (baseline)** | **0.448** | **0.059** | **0.012111** | **74.3%** | **0.271** | 0.802 | — | 334 |
| CNN (image patches) | 0.197 | 0.141 | 0.014606 | 89.6% | 0.344 | 0.652 | 212,097 | 1,064 |
| CNN + tabular (hybrid) | 0.405 | 0.126 | 0.012573 | 77.1% | **0.371** | 0.727 | 217,921 | 1,505 |
| GraphSAGE | 0.235 | 0.079 | 0.014250 | 87.4% | 0.237 | 0.525 | 22,145 | 41 |

Per-fold spatial R², so the spread is visible rather than summarised:

| Model | f1 | f2 | f3 | f4 | f5 | range |
|---|---|---|---|---|---|---|
| Linear regression | 0.248 | 0.251 | 0.297 | 0.158 | 0.072 | 0.225 |
| Random forest | 0.491 | 0.248 | 0.440 | 0.342 | 0.416 | 0.243 |
| **XGBoost** | 0.513 | 0.394 | 0.485 | 0.365 | 0.390 | **0.149** |
| CNN (image) | 0.430 | 0.072 | 0.081 | 0.051 | 0.190 | 0.379 |
| CNN hybrid | 0.594 | 0.297 | 0.347 | 0.420 | 0.224 | 0.370 |
| GraphSAGE | 0.253 | 0.269 | 0.096 | 0.173 | 0.319 | 0.223 |

Chart: `docs/model_comparison.png`. Full numbers: `docs/model_comparison.json`.

**Noise floor: ±0.095 R²** (mean fold-to-fold spread across models). Differences smaller
than that are not results.

The fold ranges are the most important column in this report. XGBoost's folds span 0.149;
both CNNs span roughly 0.37 — two and a half times as wide. The hybrid's best fold (0.594)
beats every other model's best, and its worst (0.224) is beaten by GraphSAGE. **Which
neighbourhoods you hold out moves the deep models more than the choice of model does.**
Any single-number comparison between these rows that ignores that is overreading.

---

## 4. The leakage gap, reproduced six times

| Model | Random R² | Spatial R² | Optimism |
|---|---|---|---|
| Linear regression | 0.329 | 0.228 | 0.101 |
| GraphSAGE | 0.525 | 0.235 | 0.290 |
| CNN + tabular | 0.727 | 0.405 | 0.322 |
| XGBoost | 0.802 | 0.448 | 0.354 |
| CNN (image) | 0.652 | 0.197 | 0.455 |
| Random forest | 0.941 | 0.406 | **0.535** |

Every model gains from random splitting, and **the gain scales with flexibility**. Linear
regression structurally cannot memorise a neighbour and gains least; random forest can and
gains most. Phase 3 argued this from one model — here it reproduces independently across six
model families, which is much stronger evidence than a single demonstration.

---

## 5. GNN cross-boundary edges — the honesty check

A graph model looks at its neighbours, and on a dense traverse a test node's neighbours are
metres away. Spatial CV separates *folds*, not *edges*, so blocking the folds does not
automatically block the graph.

**Measured on the built graph** (10,489 nodes, 46,810 undirected edges, k=8, 500 m cutoff,
median edge length 20.2 m):

| Split | Edges crossing the boundary | Test-node inbound edges from training |
|---|---|---|
| Spatial folds (mean) | **1.65%** | 4.13% |
| Held-out neighbourhoods | 1.04% | 2.61% |

**Ablation — the same model scored with those edges severed at evaluation time:**

| Protocol | Full graph | Severed | Change |
|---|---|---|---|
| Spatial folds | +0.2221 | +0.2194 | **−0.003** |
| Random folds | +0.5238 | +0.4460 | **−0.078** |
| Held-out neighbourhoods | +0.2365 | +0.2362 | −0.000 |

This cuts both ways, and that is what makes it useful. Under **random** splitting, cutting
train↔test edges costs 0.078 R² — the graph was demonstrably carrying information across the
split. Under **500 m spatial blocking**, the same cut costs 0.003, which is nothing. The
blocking contains the graph, and the random-split figure shows exactly what it is
containing.

The target is never a node feature and never travels along an edge; only feature vectors are
aggregated.

---

## 6. Verdict

**Does any deep model beat XGBoost on the held-out neighbourhoods by more than fold-to-fold
noise?** One does — and it is not enough.

| Model | Held-out Δ vs XGBoost | 5-fold Δ vs XGBoost | Reading |
|---|---|---|---|
| GraphSAGE | −0.034 | −0.212 | below baseline |
| CNN (image) | +0.073 | −0.251 | within noise on holdout, far below on average |
| **CNN hybrid** | **+0.101** ✓ | **−0.043** | **mixed** |

The hybrid clears the ±0.095 noise floor on the held-out neighbourhoods. But:

1. **The two tests disagree in direction.** Spatial CV — five independent estimates — puts
   the hybrid *behind* XGBoost. The holdout — one draw — puts it ahead.
2. **The holdout has no error bar.** It is a single contiguous draw of blocks. Its
   point-sampling noise is small (~0.017 R² on 2,092 paired points), but the variance that
   matters is *which* neighbourhoods happened to be drawn, and the fold spreads say that
   choice moves R² by ±0.13 for this model.
3. **The hybrid is unstable.** ±0.126 fold spread against XGBoost's ±0.059. Its folds range
   from 0.594 to 0.224.
4. **It costs 4.5× the training time** and requires a GPU, where XGBoost trains on CPU.

Switching a downstream model is not free. The bar is winning on the single-draw test *and*
not losing on the averaged one, and the hybrid meets only half of it. Reporting that as a
tie is the result, not a failure to produce one.

**Recommended downstream model for Phases 5–7: XGBoost — unchanged.** It also keeps the SHAP
attribution Phase 5 is built to consume.

**The hybrid is a genuine contender, not a dead end.** It is the only model that matched
XGBoost's spatial RMSE (77.1% of std, identical to random forest and within 3 points of
XGBoost's 74.3%) while beating it on unseen neighbourhoods. The right follow-up is to
re-score both against **repeated holdout draws** rather than one, which would settle the
contradiction directly. That is a cheap experiment for XGBoost and about 25 minutes per draw
for the hybrid.

---

## 7. What the deep models did and did not learn

**Images alone are not enough.** The image-only CNN is the weakest model on spatial CV
(0.197) and the most unstable (±0.141). A single optical scene cannot see elevation, land
surface temperature, distance to water, or building height — the features that dominated
Phase 3's SHAP ranking. Texture is not a substitute for them.

**Adding the tabular features doubles the CNN's score** (0.197 → 0.405 spatial). That is the
clearest signal in this phase: the tabular features carry most of the information, and the
imagery adds something on top, but not the other way round.

**The GNN is remarkably cheap.** 22k parameters, 41 seconds, and it lands within noise of
the image CNN. But it does not beat a gradient-boosted tree on the same features, which is
the honest summary of graph methods at this data scale.

---

## 8. Limitations

1. **~8,400 training rows.** Deep models are data-hungry and this dataset is modest. The
   fold-to-fold instability of both CNNs is the visible symptom. Nothing here says CNNs are
   unsuited to UHI prediction; it says they are unsuited to *this many* labelled points.
2. **Patch size was chosen, not tuned.** 64 px at 10 m = 640 m. A sweep over patch size was
   out of scope and could plausibly move the CNN results either way.
3. **No hyperparameter search for the deep models.** XGBoost got a 25-candidate randomised
   search inside spatial folds; the CNNs and GNN ran at fixed settings. This favours
   XGBoost, and the comparison should be read with that asymmetry in mind.
4. **Single scene, single hour** — inherited from Phases 2 and 3, and it caps every model
   here equally.
5. **Patches can contain cloud.** Points whose own pixel was cloud-masked are already
   excluded, but a 640 m patch around a clear point may still include cloudy pixels; masked
   source pixels were filled with the per-channel median rather than left as NaN.
6. **The holdout is one draw** — see §6. This is the main threat to the verdict, in either
   direction.

---

## 9. Scope

Phase 4 benchmarks models. Not in this phase:

- **no cooling-intervention recommendations** — Phase 5
- **no impact or cost estimation** — Phase 6
- **no agent logic** — Phase 7

## Reproducing

```bash
python -m scripts.model.cnn.extract_patches
python -m scripts.model.cnn.train_cnn --smoke-test      # run the smoke tests first
python -m scripts.model.cnn.train_cnn
python -m scripts.model.cnn.train_cnn_hybrid
python -m scripts.model.gnn.build_graph
python -m scripts.model.gnn.train_gnn
python -m scripts.model.compare_models
```

Parameters live in `scripts/model/config.py`. The spatial splitter is imported from
`scripts/model/spatial_cv.py` by every model — never reimplemented — so all seven results in
§3 are directly comparable.
