"""Error analysis for the report (works only from saved eval results, no models needed).

    python scripts/analyze.py --results results/eval_testset_test.json

1. 95% bootstrap confidence intervals for Top-1 / Top-5 / MRR of every config.
2. Paired randomisation tests: each config vs the reference config (is a difference real?).
3. Results by test-sentence source (LLM-drafted vs hand-written).
4. Per-thinker accuracy, and how often each thinker is predicted #1 vs how often it is gold
   (over-prediction) against its corpus size (passages).
5. Most frequent confusions (gold -> wrong #1).
Writes results/analysis/analysis.md and PNG figures.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from echoes.config import PASSAGES, RESULTS_DIR  # noqa: E402

# reference palette (light mode)
BLUE, BLUE_LIGHT, BLUE_DARK = "#257de0", "#9dc8f7", "#1757ac"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
B = 10000
rng = np.random.default_rng(0)


def per_item(rows):
    r = np.array([x["rank"] or 0 for x in rows])
    return {"top1": (r == 1).astype(float), "top5": ((r >= 1) & (r <= 5)).astype(float),
            "mrr": np.where(r > 0, 1.0 / np.maximum(r, 1), 0.0)}


def boot_ci(x):
    idx = rng.integers(0, len(x), size=(B, len(x)))
    m = x[idx].mean(axis=1)
    return float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def paired_test(a, b):
    """two-sided paired randomisation (sign-flip) test on per-item differences."""
    d = a - b
    obs = abs(d.mean())
    flips = rng.choice([-1.0, 1.0], size=(B, len(d)))
    null = np.abs((flips * d).mean(axis=1))
    return float(d.mean()), float((np.sum(null >= obs - 1e-12) + 1) / (B + 1))


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/eval_testset_test.json")
    ap.add_argument("--ref", default=None, help="reference config (default: 'tuned' if present)")
    args = ap.parse_args()

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": INK2})

    res = json.loads(Path(args.results).read_text())
    ref = args.ref or ("tuned" if "tuned" in res else "full (+rewrite)")
    out_dir = RESULTS_DIR / "analysis"
    out_dir.mkdir(exist_ok=True)
    md = [f"# Error analysis — `{args.results}`", "",
          f"Reference config: **{ref}**. n = {res[ref]['metrics']['n']} test sentences. "
          f"CIs: {B} bootstrap resamples; p-values: paired sign-flip randomisation test vs the reference.", ""]

    # ---- 1+2. CIs and significance ----
    items = {name: per_item(v["rows"]) for name, v in res.items()}
    md += ["## 1. Configs with 95% confidence intervals", "",
           "| config | Top-1 | Top-5 | MRR [95% CI] | ΔMRR vs ref | p |", "|---|---|---|---|---|---|"]
    ci = {}
    for name in res:
        m = {k: boot_ci(items[name][k]) for k in ("top1", "top5", "mrr")}
        ci[name] = m
        if name == ref:
            d, p = "—", "—"
        else:
            dd, pp = paired_test(items[name]["mrr"], items[ref]["mrr"])
            d, p = f"{dd:+.3f}", f"{pp:.3f}" + (" *" if pp < 0.05 else "")
        md.append(f"| {name} | {m['top1'][0]:.3f} | {m['top5'][0]:.3f} | "
                  f"{m['mrr'][0]:.3f} [{m['mrr'][1]:.3f}, {m['mrr'][2]:.3f}] | {d} | {p} |")
    md += ["", "\\* p < 0.05. Differences without a star are within what random variation in a test set "
           "of this size could produce.", ""]

    names = list(res)
    fig, axes = plt.subplots(1, 3, figsize=(11, 0.32 * len(names) + 1.2), sharey=True)
    for ax, (k, title) in zip(axes, [("top1", "Top-1"), ("top5", "Top-5"), ("mrr", "MRR")]):
        y = np.arange(len(names))[::-1]
        vals = [ci[n][k][0] for n in names]
        lo = [ci[n][k][0] - ci[n][k][1] for n in names]
        hi = [ci[n][k][2] - ci[n][k][0] for n in names]
        colors = [BLUE if n == ref else BLUE_LIGHT for n in names]
        ax.barh(y, vals, color=colors, height=0.62)
        ax.errorbar(vals, y, xerr=[lo, hi], fmt="none", ecolor=INK2, elinewidth=1, capsize=2)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.set_xlim(0, 1)
        style(ax)
    axes[0].set_yticks(np.arange(len(names))[::-1], names)
    fig.suptitle(f"Test-set results with 95% bootstrap CIs (dark bar = {ref})", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(out_dir / "ablations_ci.png", dpi=180)
    plt.close(fig)

    # ---- 3. by source ----
    rows = res[ref]["rows"]
    if any(r.get("source") for r in rows):
        md += ["## 2. By source of the test sentence", "", "| source | n | Top-1 | Top-5 | MRR |", "|---|---|---|---|---|"]
        for src in sorted({r.get("source") for r in rows}, key=str):
            sub = per_item([r for r in rows if r.get("source") == src])
            md.append(f"| {src} | {len(sub['mrr'])} | {sub['top1'].mean():.3f} | {sub['top5'].mean():.3f} | {sub['mrr'].mean():.3f} |")
        md.append("")

    # ---- 4. per thinker + corpus size ----
    size = Counter(json.loads(l)["thinker"] for l in open(PASSAGES, encoding="utf-8"))
    by = defaultdict(list)
    for r in rows:
        by[r["gold"][0]].append(r)
    gold_share = Counter(r["gold"][0] for r in rows)
    pred_top1 = Counter(r["top5"][0] for r in rows if r["top5"])
    n = len(rows)
    stats = []
    for t, rs in by.items():
        m = per_item(rs)
        stats.append({"thinker": t, "n": len(rs), "top1": m["top1"].mean(), "top5": m["top5"].mean(),
                      "mrr": m["mrr"].mean(), "passages": size.get(t, 0),
                      "pred_ratio": pred_top1.get(t, 0) / max(gold_share[t], 1)})
    stats.sort(key=lambda s: -s["mrr"])
    md += ["## 3. Per thinker (by first gold thinker)", "",
           "`pred/gold` = times predicted #1 ÷ times it is the (first) gold answer: >1 means the system "
           "over-predicts this thinker.", "",
           "| thinker | n | Top-1 | Top-5 | MRR | passages | pred/gold |", "|---|---|---|---|---|---|---|"]
    md += [f"| {s['thinker']} | {s['n']} | {s['top1']:.2f} | {s['top5']:.2f} | {s['mrr']:.2f} | "
           f"{s['passages']} | {s['pred_ratio']:.2f} |" for s in stats]
    never_gold = {t: c for t, c in pred_top1.items() if t not in gold_share}
    if never_gold:
        md += ["", "Predicted #1 but never the first gold answer: " +
               ", ".join(f"{t} ({c}×)" for t, c in sorted(never_gold.items(), key=lambda x: -x[1]))]

    from scipy.stats import spearmanr
    xs = [s["passages"] for s in stats if s["passages"] > 0]
    rho_p, p_p = spearmanr(xs, [s["pred_ratio"] for s in stats if s["passages"] > 0])
    rho_m, p_m = spearmanr(xs, [s["mrr"] for s in stats if s["passages"] > 0])
    md += ["", f"Spearman correlation with corpus size (passages): over-prediction ρ = {rho_p:.2f} "
           f"(p = {p_p:.3f}); per-thinker MRR ρ = {rho_m:.2f} (p = {p_m:.3f}).", ""]

    st = sorted(stats, key=lambda s: s["mrr"])
    fig, ax = plt.subplots(figsize=(6.5, 0.24 * len(st) + 1))
    y = np.arange(len(st))
    ax.barh(y, [s["mrr"] for s in st], color=BLUE, height=0.62)
    ax.set_yticks(y, [f"{s['thinker']} (n={s['n']})" for s in st])
    ax.set_xlim(0, 1)
    ax.set_xlabel("MRR")
    style(ax)
    ax.set_title(f"Per-thinker MRR on the test set ({ref})", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(out_dir / "per_thinker_mrr.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    pts = [s for s in stats if s["passages"] > 0]
    ax.scatter([s["passages"] for s in pts], [s["pred_ratio"] for s in pts], s=40, color=BLUE,
               edgecolor="white", linewidth=1.5, zorder=3)
    ax.axhline(1, color=INK2, linewidth=1, linestyle="--")
    ax.set_xscale("log")
    ax.set_xlabel("passages in corpus (log scale)")
    ax.set_ylabel("predicted #1 ÷ gold")
    by_ratio = sorted(pts, key=lambda s: s["pred_ratio"])
    for k, s in enumerate(by_ratio[:4] + by_ratio[-5:]):
        dy = 3 if k < 4 and k % 2 else (-10 if k < 4 else 3)
        ax.annotate(s["thinker"], (s["passages"], s["pred_ratio"]), xytext=(5, dy),
                    textcoords="offset points", fontsize=8, color=INK2)
    style(ax)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_title(f"Corpus size vs over-prediction (ρ = {rho_p:.2f})", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(out_dir / "corpus_size_vs_overprediction.png", dpi=180)
    plt.close(fig)

    # ---- 5. confusions ----
    conf = Counter((r["gold"][0], r["top5"][0]) for r in rows if r["rank"] != 1 and r["top5"])
    md += ["## 4. Most frequent confusions (gold → wrong #1)", "", "| gold | predicted #1 | count |", "|---|---|---|"]
    md += [f"| {g} | {p} | {c} |" for (g, p), c in conf.most_common(15)]
    md.append("")

    ths = sorted(set(gold_share) | set(pred_top1))
    M = np.zeros((len(ths), len(ths)))
    for r in rows:
        if r["top5"]:
            M[ths.index(r["gold"][0]), ths.index(r["top5"][0])] += 1
    M = M / np.maximum(M.sum(axis=1, keepdims=True), 1)
    fig, ax = plt.subplots(figsize=(8.5, 7.5))
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cce3fd", "#6aabf1", "#2370cd", "#0e3d7e"])
    im = ax.imshow(M, cmap=cmap, vmin=0, vmax=1)
    ax.set_xticks(range(len(ths)), ths, rotation=90, fontsize=7)
    ax.set_yticks(range(len(ths)), ths, fontsize=7)
    ax.set_xlabel("predicted #1")
    ax.set_ylabel("gold (first)")
    for s in ax.spines.values():
        s.set_visible(False)
    fig.colorbar(im, ax=ax, fraction=0.04, label="share of that row")
    ax.set_title("Confusion matrix (rows sum to 1; diagonal = Top-1 correct)", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(out_dir / "confusion.png", dpi=180)
    plt.close(fig)

    md += ["## Figures", "", "![](ablations_ci.png)", "", "![](per_thinker_mrr.png)", "",
           "![](corpus_size_vs_overprediction.png)", "", "![](confusion.png)", ""]
    (out_dir / "analysis.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:40]))
    print(f"\nsaved -> {out_dir}/analysis.md + 4 figures")


if __name__ == "__main__":
    main()
