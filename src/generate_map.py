# -*- coding: utf-8 -*-
"""
生成合规的可视化美食地图（腾讯地图 GL JS，代理模式，前端零 key）。

从 jiaxiang_food_shops.json 读取门店数据，输出：
- 26 家门店按品类着色的点位标注（GCJ-02 坐标）
- 点击弹窗显示店名/地址/人均/招牌菜
- 一条「嘉祥县城美食一日游」游览路线
- 右侧文化介绍面板（结合唢呐/石雕/手套/武氏祠/曾子故里）
"""
import json
import os
import urllib.parse

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "jiaxiang_food_map.html")

CAT_COLORS = {
    "济宁夹饼": "#e6492d",
    "糁汤": "#f59e0b",
    "甏肉干饭": "#8b5a2b",
    "葡萄鸡丁": "#a855f7",
    "风味茄子": "#22c55e",
    "红烧鱼": "#3b82f6",
    "麻辣鱼": "#dc2626",
    "豆芽炒肉丝": "#14b8a6",
    "嘉祥名吃": "#d4a017",
}

# 「嘉祥县城美食一日游」路线（按时间/地理串联的代表门店）
ROUTE = ["jx-004", "jx-001", "jx-010", "jx-007", "jx-023"]


def svg_marker(color):
    """生成彩色圆点 SVG data URI。"""
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='26' height='26'>"
           f"<circle cx='13' cy='13' r='10' fill='{color}' stroke='white' stroke-width='2.5'/>"
           "</svg>")
    return "data:image/svg+xml;charset=utf-8," + urllib.parse.quote(svg)


def main():
    with open(os.path.join(DATA, "jiaxiang_food_shops.json"), encoding="utf-8") as f:
        shops = json.load(f)["shops"]

    shop_map = {s["id"]: s for s in shops}

    # 组装 marker 几何数据
    geoms = []
    for s in shops:
        geoms.append({
            "id": s["id"],
            "styleId": s["category"],
            "position": {"lat": s["lat"], "lng": s["lng"]},
            "properties": {
                "name": s["name"], "category": s["category"], "type": s["type"],
                "address": s["address"], "avg_price": s["avg_price"],
                "dishes": "、".join(s["dishes"]), "culture": s["culture"],
                "area": s["area"], "coord_source": s["coord_source"],
            },
        })

    # 路线坐标（GCJ-02）
    route_pts = [{"lat": shop_map[i]["lat"], "lng": shop_map[i]["lng"]} for i in ROUTE]
    route_names = [shop_map[i]["name"] for i in ROUTE]

    # 生成 marker styles
    styles_js = []
    for cat, color in CAT_COLORS.items():
        styles_js.append(
            f'"{cat}": new TMap.MarkerStyle({{ width: 26, height: 26, '
            f'src: "{svg_marker(color)}" }})'
        )
    styles_js = ",\n            ".join(styles_js)

    # 图例 HTML
    legend_items = []
    for cat, color in CAT_COLORS.items():
        n = sum(1 for s in shops if s["category"] == cat)
        legend_items.append(
            f'<div class="lg-item"><span class="dot" style="background:{color}"></span>'
            f'{cat}（{n}）</div>'
        )
    legend_html = "".join(legend_items)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>嘉祥县家乡美食地图</title>
<style>
  html, body {{ margin: 0; padding: 0; height: 100%; font-family: "Microsoft YaHei", "PingFang SC", sans-serif; }}
  #wrap {{ display: flex; height: 100vh; }}
  #map {{ flex: 1; height: 100vh; }}
  #panel {{ width: 360px; height: 100vh; overflow-y: auto; background: #fffdf7; border-left: 1px solid #eee; box-sizing: border-box; }}
  #panel h1 {{ font-size: 20px; color: #e6492d; margin: 18px 16px 4px; }}
  #panel .sub {{ font-size: 13px; color: #888; margin: 0 16px 14px; }}
  #panel section {{ padding: 0 16px 14px; }}
  #panel h2 {{ font-size: 15px; color: #333; border-left: 4px solid #e6492d; padding-left: 8px; margin: 6px 0 10px; }}
  #panel p {{ font-size: 13px; color: #555; line-height: 1.7; margin: 6px 0; }}
  #legend {{ display: flex; flex-wrap: wrap; gap: 6px; padding: 0 16px 12px; }}
  .lg-item {{ font-size: 12px; color: #555; background: #f5f0e8; border-radius: 12px; padding: 3px 9px; display: flex; align-items: center; gap: 5px; }}
  .dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; }}
  .tip {{ font-size: 12px; color: #b88a4a; background: #fdf6ec; border-radius: 8px; padding: 8px 10px; margin: 8px 16px 20px; }}
</style>
<script type="text/javascript">
  window._TMapSecurityConfig = {{
    serviceHost: 'http://127.0.0.1:__WB_HTTP_PORT__/_TMapService/_wbt/__WB_TMAP_SECRET__',
  }};
</script>
<script src="https://map.qq.com/api/gljs?v=1.exp&libraries=service"></script>
</head>
<body>
<div id="wrap">
  <div id="map"></div>
  <div id="panel">
    <h1>嘉祥县 · 家乡美食地图</h1>
    <p class="sub">基于公开来源采集的 {len(shops)} 家门店 · 数据仅课程研究使用 · 地址价格须人工核验</p>
    <div id="legend">{legend_html}</div>
    <section>
      <h2>嘉祥的味觉记忆</h2>
      <p>嘉祥地处鲁西南，是<b>宗圣曾子故里</b>、<b>中国石雕之乡</b>、<b>中国唢呐之乡</b>、<b>中国手套名城</b>。一城烟火，尽在街巷：清晨一碗糁汤暖胃，午间一份甏肉干饭饱腹，傍晚一个济宁夹饼解馋。</p>
      <p>这里的味道不赶潮流，守着老手艺：马集烧鸡百年老汤、马村煎包「嘉祥第一包」、桃木炖鸡的桃木清香——每一口都连着乡土人情。</p>
    </section>
    <section>
      <h2>非遗里的嘉祥</h2>
      <p>🎺 <b>嘉祥唢呐</b>：国家级非遗「鲁西南鼓吹乐」，嘉祥人任同祥演奏的《百鸟朝凤》与《梁祝》《二泉映月》并称「三驾马车」。</p>
      <p>🗿 <b>嘉祥石雕</b>：武氏墓群石刻被誉为「汉代历史百科全书」，汉画像石世界顶尖，石雕远销海内外。</p>
      <p>🧤 <b>嘉祥手套</b>：滑雪手套等畅销海内外，是嘉祥的产业名片。</p>
      <p>🏛️ <b>武氏祠</b>：全国重点文保单位，位于纸坊镇，是读懂汉代石刻艺术的窗口。</p>
    </section>
    <section>
      <h2>推荐游览路线</h2>
      <p>早餐<b>于家糁汤</b> → 上午<b>济宁夹饼（获麟街店）</b> → 午餐<b>王掌柜甏肉干饭</b> → 下午<b>高记羊汤馆</b> → 傍晚<b>正宗马集烧鸡店</b>带一只回家。</p>
    </section>
    <div class="tip">提示：地图点位坐标为公开 POI 参考值，精确位置与价格请以实地门店为准；点击圆点查看门店详情。</div>
  </div>
</div>
<script>
  const SHOPS = {json.dumps(geoms, ensure_ascii=False)};
  const ROUTE = {json.dumps(route_pts)};
  const ROUTE_NAMES = {json.dumps(route_names, ensure_ascii=False)};

  const map = new TMap.Map('map', {{
    zoom: 12,
    center: new TMap.LatLng(35.405, 116.345),
  }});

  const markers = new TMap.MultiMarker({{
    map,
    styles: {{
      {styles_js}
    }},
    geometries: SHOPS.map(s => ({{
      id: s.id,
      styleId: s.category,
      position: new TMap.LatLng(s.position.lat, s.position.lng),
      properties: s.properties,
    }})),
  }});

  const infoWin = new TMap.InfoWindow({{
    map,
    position: new TMap.LatLng(35.405, 116.345),
    offset: {{ x: 0, y: -32 }},
  }});

  markers.on('click', (e) => {{
    const p = e.geometry.properties;
    infoWin.setPosition(new TMap.LatLng(e.geometry.position.lat, e.geometry.position.lng));
    infoWin.setContent(
      '<div style="max-width:280px;font-size:13px;line-height:1.6;">' +
      '<b style="font-size:15px;color:#e6492d;">' + p.name + '</b>' +
      '<span style="color:#888;">（' + p.category + ' · ' + p.type + '）</span><br>' +
      '<span>📍 ' + p.address + '</span><br>' +
      '<span>💰 人均约 ¥' + p.avg_price + '</span><br>' +
      '<span>🍽️ ' + p.dishes + '</span><br>' +
      '<span style="color:#666;">' + p.culture + '</span>' +
      '</div>'
    );
    infoWin.open();
  }});

  // 游览路线
  new TMap.MultiPolyline({{
    map,
    styles: {{
      route: new TMap.PolylineStyle({{
        color: '#e6492d', width: 4, borderWidth: 1, borderColor: '#fff', lineCap: 'round',
      }}),
    }},
    geometries: [{{
      id: 'route',
      styleId: 'route',
      paths: ROUTE.map(p => new TMap.LatLng(p.lat, p.lng)),
    }}],
  }});
</script>
</body>
</html>
"""
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"地图已生成：{OUT}")
    print(f"门店点位：{len(geoms)} 个，路线：{len(route_pts)} 个节点")


if __name__ == "__main__":
    main()
