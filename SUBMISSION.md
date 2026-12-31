# 提交说明 · 基于开源大模型构建的家乡美食地图

> 《开源人工智能》课程作业 · 题目 3（家乡美食地图）
> 姓名：杨浩博　学号：202408060104　院系：长沙理工大学计算机学院

## 一、项目概述

以家乡 **山东省济宁市嘉祥县**（宗圣曾子故里、中国石雕之乡、唢呐之乡、手套名城）为对象，采集 8 类家乡美食及嘉祥名吃共 **26 家门店** 数据，完成清洗、脱敏与人工核验清单；用本地开源嵌入模型 **bge-small-zh-v1.5** 做向量嵌入，实现个性化口味匹配与高性价比推荐；用 **腾讯地图 GL JS** 生成可视化美食地图与游览路线，用本地 **Qwen2.5-7B** 生成人文介绍；设计「无检索 vs 检索增强（RAG）」对照实验，实证并压制大模型在美食信息上的幻觉风险。

**仓库地址**：https://github.com/yangdaye711/jiaxiang-food-map

## 二、六项提交内容对照

| # | 提交内容 | 状态 | 位置 |
| --- | --- | --- | --- |
| 1 | 数据集 | ✅ | `data/`（门店 JSON/CSV、文化数据、核验清单、幻觉实验数据） |
| 2 | 全套可复现代码 | ✅ | `src/`（采集建表、推荐、地图、人文、幻觉评估、图表）+ `requirements.txt` |
| 3 | 可视化图表 | ✅ | `charts/`（品类分布、价格分布、口味词频）+ `jiaxiang_food_map.html`（交互地图） |
| 4 | 分析报告 | ✅ | `docs/分析报告.md`（四模块完整版）+ Word 版见本提交附件 |
| 5 | 参考文献 | ✅ | 报告第六章 + README「参考文献」 |
| 6 | 开源仓库 | ✅ | https://github.com/yangdaye711/jiaxiang-food-map（公开） |

## 三、评分模块对照

| 评分项 | 分值 | 核心产出 |
| --- | --- | --- |
| 数据采集、清洗与人工核验 | 20 | 26 家门店、9 品类、CSV + 待核验清单（地址/价格） |
| 向量嵌入 + 个性化口味推荐 | 35 | bge 嵌入（512 维）+ 余弦匹配 + hybrid 增强 + 性价比排序 |
| 可视化美食地图与人文介绍 | 25 | 腾讯地图 26 点位 + 一日游路线 + Qwen 人文介绍 |
| 幻觉风险评估与校验方案 | 20 | 无检索 vs RAG 对照实验（夹饼幻觉率 100% → RAG 零幻觉）+ 三道防线 |
| 拓展：非遗文旅融合 | +10 | 唢呐 / 石雕 / 手套 × 美食「寻味 + 访古」路线 |

## 四、复现步骤

```bash
# 1. 安装依赖（torch 建议 CPU 版：pip install torch --index-url https://download.pytorch.org/whl/cpu）
pip install -r requirements.txt

# 2. 下载嵌入模型（国内走 HF 镜像；已下载可设 HF_HUB_OFFLINE=1 离线）
HF_ENDPOINT=https://hf-mirror.com python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-small-zh-v1.5')"

# 3. 个性化口味推荐（内置三个示例偏好，也可传参）
python src/recommend.py "我喜欢吃辣，想要麻辣鲜香"

# 4. 生成静态统计图表
python src/make_charts.py

# 5. 生成可视化地图（需在 WorkBuddy 预览环境打开以启用腾讯地图代理）
python src/generate_map.py

# 6. 人文介绍 / 幻觉对照实验（需本地 Ollama 运行 qwen2.5:7b）
python src/generate_culture.py
python src/evaluate_hallucination.py
```

## 五、核心结论

1. **口味推荐可行**：bge 嵌入对「麻辣 / 清淡」等口味语义捕捉正确——麻辣偏好下两家麻辣鱼店全部进入 Top-8，唐口麻辣鱼口味分最高（0.700）；配合 hybrid 关键词增强 + 加法评分（口味主导、价格微调），实现「高性价比 + 符合口味」。
2. **幻觉风险真实存在**：对「济宁夹饼」这类可联想名词，无检索下 Qwen 自信编造「祥和夹饼」「味香斋」「金福夹饼」三家不存在的店及虚构交叉口地址（幻觉率 100%）；检索增强（RAG）后零幻觉。证明「数据核验 + RAG + 白名单校验」是压制美食幻觉的必由之路。
3. **人文价值保留**：人文介绍 prompt 禁止「网红打卡 / 必吃榜」话术，结合曾子故里、唢呐、石雕等乡土文化，避免流水化推荐。

## 六、数据合规声明

- 数据来源为公开信息，仅课程研究使用，不用于商业。
- 门店地址、价格、坐标均为参考值，**须人工核验**后方可发布（见 `data/verify_checklist.md` 或可交互版 `verify_checklist.html`）。
- 地图使用腾讯地图合规瓦片，不涉及敏感坐标、不绘制国界 / 省界。
