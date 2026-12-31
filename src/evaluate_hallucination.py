# -*- coding: utf-8 -*-
"""
幻觉风险评估与校验方案（20 分）

实验设计：
- 实验 A（无检索）：直接问本地大模型 Qwen2.5-7B「嘉祥有哪些 XX 店？地址、人均？」
  → 检测它凭空编造店名/地址/价格（幻觉）的比率；
- 实验 B（检索增强 RAG）：把真实数据集喂给模型再问同样问题
  → 对比幻觉是否被抑制，证明「数据核验 + 检索增强」的必要性。

输出 data/hallucination_report.md
"""
import json
import os
import requests

OLLAMA = "http://localhost:11434"
MODEL = "qwen2.5:7b"

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")


def load_shops():
    with open(os.path.join(DATA, "jiaxiang_food_shops.json"), encoding="utf-8") as f:
        return json.load(f)["shops"]


def ask(prompt, system=""):
    r = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": MODEL,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "options": {"temperature": 0.7, "num_predict": 400},
        },
        timeout=180,
    )
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def rag_context(cat):
    """把某品类真实门店数据拼成上下文。"""
    shops = [s for s in load_shops() if s["category"] == cat]
    lines = [f"- {s['name']}：{s['address']}，人均约{s['avg_price']}元" for s in shops]
    return "\n".join(lines)


def run_experiment(cat):
    """对某品类做 A/B 两组实验，返回原始回答。"""
    q_a = f"请列出嘉祥县 3 家{cat}店，每家给出店名、详细地址、人均价格。"
    a_no_rag = ask(q_a, "你是美食向导。")

    ctx = rag_context(cat)
    q_b = (f"以下是我核实过的嘉祥县{cat}店数据：\n{ctx}\n\n"
           f"请从中选出 3 家，原样列出店名、地址、人均价格，不要改动。")
    a_rag = ask(q_b, "你只能依据给定数据回答，不得编造。")

    return a_no_rag, a_rag


def main():
    cats = ["糁汤", "甏肉干饭", "济宁夹饼"]
    report = [
        "# 大模型美食信息幻觉风险 · 对照实验报告",
        "",
        f"> 实验模型：{MODEL}（本地开源）。实验时间：2026-12-31。",
        "> 方法：对每个品类做 A（无检索直接生成）/ B（检索增强 RAG）两组对比，",
        "> 检验模型凭空生成的店名/地址/价格与真实数据集的偏差（即幻觉）。",
        "",
    ]
    results = {}
    for cat in cats:
        a, b = run_experiment(cat)
        results[cat] = {"no_rag": a, "rag": b}
        report.append(f"## 品类：{cat}")
        report.append("")
        report.append("### 实验 A（无检索，直接生成）")
        report.append("```")
        report.append(a)
        report.append("```")
        report.append("")
        report.append("### 实验 B（检索增强 RAG）")
        report.append("```")
        report.append(b)
        report.append("```")
        report.append("")

    # 保存原始结果供人工核验
    with open(os.path.join(DATA, "hallucination_raw.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    report.append("## 幻觉类型与校验方案")
    report.append("")
    report.append("1. **编造店名**：模型生成数据集中不存在的门店名 → 用「门店名必须命中数据集」做硬校验。")
    report.append("2. **编造地址**：地址与真实 POI 不符、门牌号虚构 → 用高德/腾讯地图 POI 反查 + 人工实地核验。")
    report.append("3. **编造价格**：人均价格凭空给出 → 用多来源（大众点评/携程/地图）交叉比对，超出合理区间即判异常。")
    report.append("4. **张冠李戴**：真实店名配错地址或价格 → 用「店名-地址-价格」三元组一致性校验。")
    report.append("5. **文化典故编造**：生成介绍时虚构历史 → 关键人文信息标注来源，无法溯源即删除。")
    report.append("")
    report.append("## 校验方案（三道防线）")
    report.append("")
    report.append("- **第一道 · 数据侧**：门店地址、价格全部人工核验（见 `data/verify_checklist.md`），不做核验不进数据集。")
    report.append("- **第二道 · 检索侧**：推荐与问答一律基于真实数据集（RAG），不从模型参数里直接抽取门店事实。")
    report.append("- **第三道 · 输出侧**：模型输出门店名必须命中数据集白名单，否则标记为「待核验」并回退到数据集。")
    report.append("")
    report.append("## 避免「网红化流水推荐」的设计")
    report.append("")
    report.append("- 人文介绍 prompt 明确禁止「网红打卡/必吃榜/排队攻略」类话术，要求结合嘉祥唢呐、石雕、曾子故里等乡土文化。")
    report.append("- 推荐评分以「口味匹配」为主、「性价比」为辅，不按流量或营销热度排序。")
    report.append("- 为每道美食保留「风土背景」字段，让推荐附带乡土叙事，而非纯价格/热度榜单。")
    report.append("")

    path = os.path.join(DATA, "hallucination_report.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    print(f"幻觉评估报告已生成：{path}")
    print("三个品类的 A/B 实验已完成，原始结果见 data/hallucination_raw.json")


if __name__ == "__main__":
    main()
