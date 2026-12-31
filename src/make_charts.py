# -*- coding: utf-8 -*-
"""生成家乡美食地图静态统计图表（PNG），输出到 charts/ 目录，供报告与 README 引用。"""
import json
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "jiaxiang_food_shops.json")
OUT = os.path.join(BASE, "charts")

C_SERIES = ["#e6492d", "#e8a23d", "#b07a4a", "#8d5bb8", "#4a9b6f",
            "#3a86c8", "#d7263d", "#7a8b99", "#d99a1b", "#2e9e5b"]


def main():
    os.makedirs(OUT, exist_ok=True)
    shops = json.load(open(DATA, encoding="utf-8"))["shops"]

    # 1) 品类门店分布（横向柱状图）
    cat = Counter(s["category"] for s in shops)
    cats = list(cat.keys())
    cvals = [cat[c] for c in cats]
    order = sorted(range(len(cats)), key=lambda i: -cvals[i])
    cats = [cats[i] for i in order]
    cvals = [cvals[i] for i in order]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    colors = [C_SERIES[i % len(C_SERIES)] for i in range(len(cats))]
    ax.barh(range(len(cats)), cvals, color=colors)
    ax.set_yticks(range(len(cats)))
    ax.set_yticklabels(cats)
    ax.invert_yaxis()
    for i, v in enumerate(cvals):
        ax.text(v + 0.1, i, str(v), va="center", fontsize=10, color="#333")
    ax.set_xlabel("门店数（家）")
    ax.set_title("嘉祥县美食门店品类分布（n=26）")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "category_dist.png"), dpi=150)
    plt.close()

    # 2) 人均价格分布（价格区间分组）
    prices = [s["avg_price"] for s in shops]
    bins = [0, 15, 25, 35, 45, 60, 80]
    labels = ["≤15", "16-25", "26-35", "36-45", "46-60", "61-80"]
    bcounts = [0] * len(labels)
    for p in prices:
        for i in range(len(labels)):
            if bins[i] < p <= bins[i + 1]:
                bcounts[i] += 1
                break
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.bar(labels, bcounts, color="#e6492d")
    for i, v in enumerate(bcounts):
        ax.text(i, v + 0.1, str(v), ha="center", fontsize=10, color="#333")
    ax.set_ylabel("门店数（家）")
    ax.set_xlabel("人均价格（元）")
    ax.set_title("嘉祥县美食门店人均价格分布（n=26）")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "price_dist.png"), dpi=150)
    plt.close()

    # 3) 口味标签词频 Top10（横向柱状图）
    flav = Counter()
    for s in shops:
        flav.update(s["flavors"])
    top = flav.most_common(10)
    flabels = [k for k, _ in top][::-1]
    fvals = [v for _, v in top][::-1]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.barh(flabels, fvals, color="#e8a23d")
    for i, v in enumerate(fvals):
        ax.text(v + 0.1, i, str(v), va="center", fontsize=10, color="#333")
    ax.set_xlabel("出现次数（次）")
    ax.set_title("嘉祥县美食口味标签词频 Top10")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "flavor_dist.png"), dpi=150)
    plt.close()

    print("已生成 charts/category_dist.png、price_dist.png、flavor_dist.png")


if __name__ == "__main__":
    main()
