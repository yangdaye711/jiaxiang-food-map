# -*- coding: utf-8 -*-
"""
向量嵌入 + 个性化口味推荐（核心模块，35 分）

思路：
1. 用本地开源嵌入模型 bge-small-zh-v1.5（BAAI，512 维，中文优化）把每家门店的
   「名称 + 品类 + 招牌菜 + 口味标签 + 风土背景」编码成稠密向量；
2. 用户输入自然语言口味偏好，同样编码成向量（归一化后点积即余弦相似度）；
3. 用余弦相似度计算「口味匹配分」，再结合「价格归一化」得到「性价比分」；
4. 加权排序，输出 Top-N 推荐，实现「高性价比 + 符合口味」的个性化筛选。
"""
import json
import os
import sys
import numpy as np
from sentence_transformers import SentenceTransformer

EMB_MODEL = "BAAI/bge-small-zh-v1.5"   # BAAI 开源中文嵌入模型（本地）
BETA = 0.12                             # 价格在综合分中的权重：口味主导，价格仅在口味相近时打破平局

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
VEC_CACHE = os.path.join(DATA, "shop_vectors.npy")

_model = None


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMB_MODEL)
    return _model


def load_shops():
    with open(os.path.join(DATA, "jiaxiang_food_shops.json"), encoding="utf-8") as f:
        return json.load(f)["shops"]


def shop_text(s):
    """门店特征文本：嵌入的输入。

    只取「名称 + 品类 + 招牌菜 + 口味标签」，聚焦口味语义；
    culture（风土背景）不进推荐向量，仅用于地图展示与人文介绍，
    避免长文本稀释「麻辣/清淡」等口味标签的信号。
    """
    parts = [s["name"], s["category"]]
    parts += s["dishes"]
    parts += s["flavors"]
    return "，".join(parts)


def embed(texts):
    """bge-small-zh 批量编码，归一化后点积 = 余弦相似度。"""
    return get_model().encode(
        texts, normalize_embeddings=True, convert_to_numpy=True
    )


def get_shop_vectors(shops, force=False):
    """门店向量（带缓存，避免重复编码）。"""
    if os.path.exists(VEC_CACHE) and not force:
        return np.load(VEC_CACHE)
    texts = [shop_text(s) for s in shops]
    vecs = embed(texts)
    np.save(VEC_CACHE, vecs)
    print(f"[嵌入] 已编码 {len(shops)} 家门店，向量维度 {vecs.shape[1]}，模型 {EMB_MODEL}")
    return vecs


def cosine(a, b):
    """归一化向量点积即余弦相似度。"""
    return float(np.dot(a, b))


# 显式口味关键词规则（用户偏好关键词 → 门店口味标签），
# 用于 hybrid 增强：弥补小模型对「麻辣 vs 咸香」等细粒度口味的区分不足。
TASTE_RULES = [
    (("辣", "麻辣", "香辣", "重口"), ["麻辣", "香辣", "辣"]),
    (("清淡", "不辣", "暖胃", "养生"), ["清淡", "鲜香", "清醇", "滋补"]),
    (("甜", "酸甜", "糖醋"), ["酸甜", "甜"]),
    (("酸", "开胃"), ["酸", "酸甜"]),
    (("酥", "脆", "焦"), ["酥脆", "焦脆", "香酥"]),
    (("汤", "热乎", "暖"), ["鲜香", "醇厚", "浓郁"]),
]


def taste_bonus(preference, s, bonus=0.12):
    """偏好关键词与门店口味标签匹配时的显式加分。"""
    text = "".join(s["flavors"] + s["dishes"])
    for keys, tags in TASTE_RULES:
        if any(k in preference for k in keys) and any(t in text for t in tags):
            return bonus
    return 0.0


def price_score(price, prices):
    """价格归一化：越便宜分越高（0~1），体现性价比。"""
    pmin, pmax = min(prices), max(prices)
    if pmax == pmin:
        return 0.5
    return (pmax - price) / (pmax - pmin)


def recommend(preference, shops, shop_vecs, beta=BETA, top_n=8):
    """返回 [(综合分, 口味分, 性价比分, 门店)] 排序后的 Top-N。

    加法模型：score = 口味分 + beta * 价格分。
    口味是硬诉求（主导排序），价格作为软约束（仅在口味相近时打破平局），
    避免「无条件便宜」的店反超「口味对路但略贵」的店。
    """
    pref_vec = embed([preference])[0]
    prices = [s["avg_price"] for s in shops]
    out = []
    for s, sv in zip(shops, shop_vecs):
        taste = cosine(pref_vec, sv) + taste_bonus(preference, s)  # 语义 + 关键词增强
        price = price_score(s["avg_price"], prices)  # 性价比分 0~1
        score = taste + beta * price              # 口味主导 + 价格微调
        out.append((score, taste, price, s))
    out.sort(key=lambda x: -x[0])
    return out[:top_n]


def pretty(preference, results):
    print("\n" + "=" * 70)
    print(f"口味偏好：{preference}")
    print("=" * 70)
    print(f"{'排名':<4}{'门店':<20}{'品类':<9}{'人均':<6}{'口味':<7}{'性价比':<7}{'综合':<7}")
    for i, (score, taste, price, s) in enumerate(results, 1):
        print(f"{i:<5}{s['name']:<20}{s['category']:<9}¥{s['avg_price']:<5}"
              f"{taste:<7.3f}{price:<7.3f}{score:<7.3f}")
        print(f"      ↳ {s['address']}")
        print(f"      ↳ 招牌：{'、'.join(s['dishes'])}")
    return results


if __name__ == "__main__":
    shops = load_shops()
    shop_vecs = get_shop_vectors(shops)

    if len(sys.argv) > 1:
        prefs = [" ".join(sys.argv[1:])]
    else:
        prefs = [
            "我喜欢吃辣，想要麻辣鲜香、开胃下饭的，最好人均不超过30元",
            "早上想吃点暖胃的汤汤水水，清淡一点，本地老味道",
            "带家人聚餐，想尝尝嘉祥最有文化底蕴的传统名吃，价位适中",
        ]
    for p in prefs:
        pretty(p, recommend(p, shops, shop_vecs))
