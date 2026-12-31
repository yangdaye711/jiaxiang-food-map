# 嘉祥县 · 家乡美食地图

> 基于开源大模型的个性化家乡美食地图（《开源人工智能》课程作业 · 题目 3）

以我的家乡 **山东省济宁市嘉祥县**（宗圣曾子故里、中国石雕之乡、唢呐之乡、手套名城）为对象，采集 8 类家乡美食 + 嘉祥名吃的门店数据，用本地开源大模型 + 向量嵌入实现「个性化口味匹配 + 高性价比推荐」，用腾讯地图可视化点位与游览路线，并设计幻觉风险对照实验与校验方案。

## 技术栈（全程本地开源）

| 环节 | 技术 |
| --- | --- |
| 数据采集 | 公开来源（嘉祥县政府官网、济宁文旅、腾讯/高德地图 POI、携程/大众点评） |
| 向量嵌入 | BAAI `bge-small-zh-v1.5`（512 维，sentence-transformers 本地加载） |
| 人文生成 | 阿里 `Qwen2.5-7B`（Ollama 本地部署） |
| 可视化地图 | 腾讯地图 GL JS（合规瓦片，前端零 key，GCJ-02 坐标） |

## 目录结构

```
jiaxiang-food-map/
├── data/                          # 数据集与产出
│   ├── jiaxiang_food_shops.json   # 26 家门店主数据集
│   ├── jiaxiang_food_shops.csv    # 门店 CSV
│   ├── jiaxiang_culture.json      # 特产/非遗/文保文化数据
│   ├── verify_checklist.md        # 人工核验清单（地址/价格）
│   ├── culture_intro.md           # Qwen 生成的美食文化介绍
│   └── hallucination_report.md    # 幻觉风险对照实验报告
├── charts/                        # 静态统计图表
│   ├── category_dist.png          # 品类门店分布
│   ├── price_dist.png             # 人均价格分布
│   └── flavor_dist.png            # 口味标签词频
├── src/
│   ├── build_data.py              # 生成 CSV + 核验清单
│   ├── recommend.py               # 向量嵌入 + 口味推荐（核心）
│   ├── generate_map.py            # 生成腾讯地图 HTML
│   ├── generate_culture.py        # Qwen 生成人文介绍
│   ├── evaluate_hallucination.py  # 幻觉 A/B 对照实验
│   └── make_charts.py             # 生成静态统计图表
├── docs/分析报告.md                # 完整分析报告（四模块）
├── verify_checklist.html          # 可交互核验清单（浏览器勾选）
├── SUBMISSION.md                  # 提交说明（六项对照）
├── jiaxiang_food_map.html         # 可视化美食地图（交付物）
└── README.md
```

## 快速复现

```bash
# 1. 安装依赖（torch 用 CPU 版即可，够嵌入用）
pip install -r requirements.txt

# 2. 下载嵌入模型（国内走 HF 镜像；已下载后可设 HF_HUB_OFFLINE=1 离线）
HF_ENDPOINT=https://hf-mirror.com python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-small-zh-v1.5')"

# 3. 个性化口味推荐（内置三个示例偏好，也可传参）
python src/recommend.py "我喜欢吃辣，想要麻辣鲜香"

# 4. 生成可视化地图（需在 WorkBuddy 预览环境打开以启用腾讯地图代理）
python src/generate_map.py

# 5. 生成人文介绍 / 幻觉对照实验（需本地 Ollama 运行 qwen2.5:7b）
python src/generate_culture.py
python src/evaluate_hallucination.py
```

## 评分模块对照

| 评分项 | 分值 | 产出 | 位置 |
| --- | --- | --- | --- |
| 数据采集、清洗与人工核验 | 20 | 26 家门店 + CSV + 核验清单 | `data/` |
| 向量嵌入 + 个性化口味推荐 | 35 | bge 嵌入 + hybrid 匹配 + 性价比排序 | `src/recommend.py` |
| 可视化美食地图与人文介绍 | 25 | 腾讯地图点位/路线 + Qwen 人文 | `jiaxiang_food_map.html`、`data/culture_intro.md` |
| 幻觉风险评估与校验方案 | 20 | 无检索 vs RAG 对照实验 | `data/hallucination_report.md` |
| 拓展（可选） | +10 | 唢呐/石雕/手套非遗文旅融合 | `data/jiaxiang_culture.json` |

## 可视化图表

![品类门店分布](charts/category_dist.png)
![人均价格分布](charts/price_dist.png)
![口味标签词频](charts/flavor_dist.png)

## 核心结论

1. **口味推荐**：bge 嵌入对「麻辣/清淡」等口味语义捕捉正确（麻辣偏好下两家麻辣鱼店全部进入 Top-8，唐口麻辣鱼口味分最高），配合 hybrid 关键词增强 + 加法评分（口味主导、价格微调），实现「高性价比 + 符合口味」。
2. **幻觉风险**：模型对可联想的名词会**自信编造**——无检索下让 Qwen 生成「济宁夹饼」门店，它编出「祥和夹饼」「味香斋」「金福夹饼」三家不存在的店和虚构交叉口地址（幻觉率 100%）；检索增强（RAG）后零幻觉。证明「数据核验 + RAG + 白名单校验」是压制美食幻觉的必由之路。
3. **人文保留**：人文介绍 prompt 明确禁止「网红打卡/必吃榜」话术，结合曾子故里、唢呐、石雕等乡土文化，避免流水化推荐。

## 数据合规声明

- 数据来源为公开信息，仅课程研究使用，不用于商业。
- 门店地址、价格、坐标均为参考值，**须人工核验**后方可发布（见 `data/verify_checklist.md`）。
- 地图使用腾讯地图合规瓦片，不涉及敏感坐标、不绘制国界/省界。

## 参考文献

- 嘉祥县人民政府《嘉祥概况》及美食/非遗栏目
- 济宁市文化和旅游局《济宁文旅美食线路》
- BAAI: C-Pack: Packaged Resources To Advance General Chinese Embedding（bge 系列）
- Qwen Team: Qwen2.5 Technical Report（阿里）
- 腾讯位置服务 GL JS 开发文档
