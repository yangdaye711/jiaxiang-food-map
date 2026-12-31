# -*- coding: utf-8 -*-
"""从 jiaxiang_food_shops.json 生成 CSV 数据集与人工核验清单。"""
import json
import csv
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

with open(os.path.join(DATA, "jiaxiang_food_shops.json"), encoding="utf-8") as f:
    raw = json.load(f)

shops = raw["shops"]
meta = raw["meta"]

# 1) 生成 CSV
csv_path = os.path.join(DATA, "jiaxiang_food_shops.csv")
with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["id", "店名", "美食类别", "类型", "详细地址", "片区", "人均价(元)",
                "招牌菜", "口味标签", "风土背景", "经度", "纬度", "坐标来源", "数据来源", "已核验"])
    for s in shops:
        w.writerow([
            s["id"], s["name"], s["category"], s["type"], s["address"], s["area"],
            s["avg_price"], "、".join(s["dishes"]), "、".join(s["flavors"]), s["culture"],
            s["lng"], s["lat"], s["coord_source"], s["source"], "否"
        ])

# 2) 生成人工核验清单（markdown）
md_path = os.path.join(DATA, "verify_checklist.md")
cats = []
for c in meta["categories"]:
    cats.append((c, [s for s in shops if s["category"] == c]))

lines = [
    "# 嘉祥县美食门店数据 · 人工核验清单",
    "",
    "> 按作业要求，**门店地址、人均价格必须人工核验**，防止模型幻觉误导。",
    "> 请在「核验」列标注：✅ 正确 / ❌ 有误（备注正确信息）/ ❓ 待查。",
    "",
    f"共 {len(shops)} 家门店，采集时间 {meta['collected_at']}，数据仅课程研究使用。",
    "",
]
for cat, items in cats:
    lines.append(f"## {cat}（{len(items)} 家）")
    lines.append("")
    lines.append("| # | 店名 | 地址 | 人均价 | 核验 |")
    lines.append("|---|---|---|---|---|")
    for s in items:
        lines.append(f"| {s['id'].replace('jx-','')} | {s['name']} | {s['address']} | 约{s['avg_price']}元 | ☐ |")
    lines.append("")

with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

# 3) 打印统计
print(f"门店总数：{len(shops)}")
print(f"CSV 已生成：{csv_path}")
print(f"核验清单已生成：{md_path}")
print("\n各类别门店数：")
for cat, items in cats:
    print(f"  {cat}: {len(items)} 家")
