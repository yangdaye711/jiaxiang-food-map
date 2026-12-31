# -*- coding: utf-8 -*-
"""
用本地开源大模型 Qwen2.5-7B 生成美食文化介绍（人文模块）。

为 8 类家乡美食 + 嘉祥名吃分别生成一段有文化底蕴的介绍，
要求结合嘉祥地方文化（唢呐/石雕/曾子故里/鲁西南农耕），
避免「网红打卡、必吃榜」式流水账话术，保留风土人情。
"""
import json
import os
import requests

OLLAMA = "http://localhost:11434"
MODEL = "qwen2.5:7b"

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

FOODS = {
    "济宁夹饼": "手工现烤面饼夹炸串，万物皆可夹，济宁人的移动早餐铺",
    "糁汤": "羊骨/鸡骨慢熬浓汤打蛋花，鲁西南清晨的唤醒密码",
    "甏肉干饭": "陶甏慢炖五花肉配米饭，运河码头的百年烟火",
    "葡萄鸡丁": "鸡丁配葡萄、青红椒的酸甜创新鲁菜，孔孟之乡的细腻滋味",
    "风味茄子": "茄子过油配蒜香的鲁西南家常下饭菜",
    "红烧鱼": "微山湖鱼红烧的家常做法，咸香浓郁",
    "麻辣鱼": "麻辣鲜香的川鲁融合鱼菜，嘉祥人下饭神器",
    "豆芽炒肉丝": "绿豆芽配肉丝爆炒，鲁西南最家常的一盘",
    "嘉祥名吃": "马集烧鸡、马村煎包、桃木炖鸡等百年传承的乡土名吃",
}

CULTURE_BRIEF = (
    "嘉祥是宗圣曾子故里、中国石雕之乡、中国唢呐之乡、中国手套名城、中国鲁锦之乡，"
    "有武氏祠汉画像石（汉代历史百科全书）、青山寺、曾子庙等文保单位。"
    "地处鲁西南，儒家文化、运河文化、农耕文化交融。"
)

SYSTEM = (
    "你是嘉祥本地的美食文化写作者，熟悉鲁西南风土人情。"
    "为家乡美食写介绍，要求：有文化底蕴、有人情味、具体可感，"
    "结合嘉祥的地方文化（曾子故里、石雕、唢呐、鲁锦、运河、农耕），"
    "坚决避免「网红打卡」「必吃榜」「排队攻略」这类流水账话术。"
    "每段 90-130 字，直接输出介绍正文，不要标题、不要编号、不要引号包裹。"
)


def gen(food, brief):
    user = f"美食：{food}。特点：{brief}。地方文化背景：{CULTURE_BRIEF}"
    r = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": MODEL,
            "stream": False,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": user},
            ],
            "options": {"temperature": 0.8, "num_predict": 220},
        },
        timeout=180,
    )
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def main():
    out_lines = [
        "# 嘉祥美食文化介绍（本地大模型 Qwen2.5-7B 生成）",
        "",
        "> 结合嘉祥地方文化（曾子故里、石雕、唢呐、鲁锦、运河农耕）生成，"
        "刻意规避「网红化流水推荐」，保留乡土人情。",
        "",
    ]
    for food, brief in FOODS.items():
        text = gen(food, brief)
        out_lines.append(f"## {food}")
        out_lines.append("")
        out_lines.append(text)
        out_lines.append("")
        print(f"[完成] {food}: {text[:40]}...")

    path = os.path.join(DATA, "culture_intro.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines))
    print(f"\n人文介绍已生成：{path}")


if __name__ == "__main__":
    main()
