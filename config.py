# 三个看板的数据源与关键词配置（Google News RSS 搜索源，免费，延迟通常为分钟级）
# 需要更快时，把对应看板的 feeds 换成付费新闻社/金融数据的推送接口
def gn(q, lang="zh-CN", gl="CN", ceid="CN:zh-Hans"):
    from urllib.parse import quote
    return f"https://news.google.com/rss/search?q={quote(q)}&hl={lang}&gl={gl}&ceid={ceid}"

def gn_en(q):
    return gn(q, "en-US", "US", "US:en")

BOARDS = {
    "supply": {
        "name": "供应链快讯",
        "feeds": [
            gn("供应链 OR 港口 OR 海运 OR 关税 when:1d"),
            gn("芯片 OR 内存 OR 面板 涨价 OR 缺货 when:1d"),
            gn("PC 出货量 OR 联想 OR 惠普 OR 戴尔 when:1d"),
            gn_en("supply chain OR port congestion OR tariff when:1d"),
            gn_en("DRAM OR NAND OR semiconductor shortage when:1d"),
        ],
        "categories": {
            "物流港口": ["港口", "海运", "运价", "集装箱", "红海", "罢工", "port", "shipping", "freight", "container"],
            "关税政策": ["关税", "出口管制", "制裁", "tariff", "export control", "sanction"],
            "元器件": ["芯片", "内存", "DRAM", "NAND", "面板", "CPU", "GPU", "semiconductor", "chip"],
            "PC行业": ["PC", "笔记本", "联想", "惠普", "戴尔", "Lenovo", "HP", "Dell", "出货量"],
        },
        "alerts": ["停工", "罢工", "缺货", "涨价", "火灾", "地震", "台风", "断供", "strike", "shortage", "shutdown"],
    },
    "finance": {
        "name": "金融市场快讯",
        "feeds": [
            gn("A股 OR 港股 OR 人民币 when:1d"),
            gn("央行 OR 美联储 OR 利率 when:1d"),
            gn_en("stocks OR Fed OR treasury yields when:1d"),
            gn_en("oil prices OR gold OR dollar index when:1d"),
        ],
        "categories": {
            "央行利率": ["央行", "美联储", "降息", "加息", "利率", "LPR", "Fed", "rate cut", "rate hike"],
            "股市": ["A股", "港股", "美股", "指数", "stocks", "Nasdaq", "S&P"],
            "汇率": ["人民币", "美元", "汇率", "yuan", "dollar"],
            "大宗商品": ["原油", "油价", "金价", "黄金", "铜", "oil", "gold", "copper"],
        },
        "alerts": ["暴跌", "熔断", "跌停", "紧急", "违约", "plunge", "crash", "default", "emergency"],
    },
    "world": {
        "name": "全球综合新闻",
        "feeds": [
            "https://feeds.bbci.co.uk/news/world/rss.xml",
            gn("国际 when:1d"),
            gn_en("world news when:1d"),
        ],
        "categories": {
            "政治外交": ["总统", "选举", "外交", "峰会", "president", "election", "summit"],
            "冲突安全": ["冲突", "袭击", "军事", "war", "attack", "military"],
            "灾害": ["地震", "台风", "洪水", "earthquake", "typhoon", "flood", "storm"],
            "科技": ["AI", "人工智能", "科技", "tech"],
        },
        "alerts": ["突发", "爆炸", "地震", "紧急", "breaking", "explosion", "earthquake"],
    },
}
import os
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "15"))   # RSS 轮询间隔

# 由 feeds 生成 sources；也可直接在看板里写 "sources": [...] 接入 http_json / ws_stream / webhook
for _k, _b in BOARDS.items():
    _b.setdefault("sources", [])
    _b["sources"] = [{"type": "rss", "url": u, "interval": POLL_SECONDS, "label": f"RSS{i+1}"}
                     for i, u in enumerate(_b.get("feeds", []))] + _b["sources"]
    _b["sources"].append({"type": "webhook", "label": "Webhook 推送"})

# —— 接入付费实时源示例（取消注释并填写供应商字段映射）——
# BOARDS["finance"]["sources"].append({
#     "type": "ws_stream", "label": "某供应商快讯流",
#     "url": "wss://stream.example.com/news", "headers": {"X-API-Key": "${VENDOR_KEY}"},
#     "subscribe": {"action": "subscribe", "topics": ["markets"]},
#     "map": {"title": "headline", "link": "url", "source": "provider", "ts": "time", "raw_id": "id"},
# })
