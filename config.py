# ============ 新闻看板配置（改关键词只改这个文件） ============
# feeds      : 数据源（Google News 搜索 RSS / BBC RSS）
# categories : 分类关键词（命中哪个分类就归到哪类）
# alerts     : 告警词（红色告警，最醒目）
# priority   : 重点关注词（黄色“重点”，未点击会记入“错过的重点”）
# exclude    : 排除词（命中就丢弃，用来过滤无关新闻）
# require_match : True = 只保留命中某个分类的新闻（让看板更聚焦）
# 关键词匹配只看标题；英文关键词按整词匹配，大小写不敏感
from urllib.parse import quote

def gn(q):      # 中文 Google News 搜索
    return f"https://news.google.com/rss/search?q={quote(q)}&hl=zh-CN&gl=CN&ceid=CN:zh-Hans"
def gn_en(q):   # 英文 Google News 搜索
    return f"https://news.google.com/rss/search?q={quote(q)}&hl=en-US&gl=US&ceid=US:en"

BOARDS = {
    "supply": {
        "name": "供应链快讯",
        "require_match": True,
        "feeds": [
            gn("供应链 OR 物流 OR 港口 OR 海运运价 OR 航空货运 when:1d"),
            gn("芯片 OR 存储 OR 内存 OR DRAM OR NAND OR 面板 价格 when:1d"),
            gn("PC 出货量 OR 笔记本电脑 OR 联想 OR 惠普 OR 戴尔 OR 华硕 when:1d"),
            gn("关税 OR 出口管制 OR 贸易限制 when:1d"),
            gn_en("supply chain disruption OR port congestion OR shipping rates when:1d"),
            gn_en("DRAM prices OR NAND prices OR chip shortage when:1d"),
            gn_en("PC shipments OR notebook shipments OR Lenovo OR Dell OR HP Inc when:1d"),
        ],
        "categories": {
            "物流港口": ["港口", "海运", "运价", "集装箱", "航运", "货运", "货邮", "吞吐量", "物流", "红海", "苏伊士", "巴拿马运河",
                      "port", "ports", "shipping", "freight", "container", "vessel", "logistics", "cargo"],
            "关税政策": ["关税", "出口管制", "制裁", "实体清单", "贸易战", "反倾销", "tariff", "tariffs", "export control", "export controls", "sanction", "sanctions", "anti-dumping"],
            "元器件": ["芯片", "内存", "存储", "DRAM", "NAND", "SSD", "面板", "CPU", "GPU", "晶圆", "半导体", "电池",
                     "semiconductor", "semiconductors", "chip", "chips", "memory", "wafer", "TSMC", "Micron", "SK hynix"],
            "PC行业": ["PC", "电脑", "电子产品", "消费电子", "笔记本", "联想", "惠普", "戴尔", "华硕", "宏碁", "出货量", "打印机",
                     "Lenovo", "Dell", "HP Inc", "Asus", "Acer", "laptop", "laptops", "notebook", "notebooks", "printer"],
            "供应链综合": ["供应链", "缺货", "断供", "停产", "交期", "库存", "supply chain", "shortage", "inventory", "lead time"],
        },
        "alerts": ["罢工", "停工", "停产", "断供", "缺货", "火灾", "爆炸", "地震", "台风", "封港", "停航", "制裁", "出口管制", "暴涨",
                   "strike", "strikes", "shutdown", "shortage", "fire", "earthquake", "typhoon", "port closure", "export ban"],
        "priority": ["惠普", "HP Inc", "联想", "Lenovo", "戴尔", "Dell", "内存", "DRAM", "NAND", "涨价", "关税", "tariff", "tariffs",
                     "交期", "lead time", "运价", "freight rates", "台积电", "TSMC", "英特尔", "Intel", "AMD"],
        "exclude": ["可口可乐", "Coca-Cola", "Lululemon", "足球", "篮球", "明星", "综艺", "彩票", "星座", "celebrity", "NFL", "NBA"],
    },
    "finance": {
        "name": "金融市场快讯",
        "require_match": False,
        "feeds": [
            gn("A股 OR 港股 OR 人民币 汇率 when:1d"),
            gn("央行 OR 美联储 OR 降息 OR 加息 when:1d"),
            gn("原油 OR 黄金 OR 铜价 OR 大宗商品 when:1d"),
            gn_en("Fed OR treasury yields OR stock market when:1d"),
            gn_en("oil prices OR gold prices OR dollar index when:1d"),
        ],
        "categories": {
            "央行利率": ["央行", "美联储", "降息", "加息", "利率", "LPR", "降准", "Fed", "rate cut", "rate hike", "interest rate", "interest rates", "ECB", "BOJ"],
            "股市": ["A股", "港股", "美股", "沪指", "深成指", "恒指", "纳指", "标普", "道指", "IPO", "stocks", "Nasdaq", "S&P", "Dow", "equities"],
            "汇率": ["人民币", "美元", "日元", "欧元", "汇率", "yuan", "dollar", "yen", "euro", "forex"],
            "大宗商品": ["原油", "油价", "黄金", "金价", "铜", "铜价", "大宗商品", "oil", "crude", "gold", "copper", "commodities"],
        },
        "alerts": ["暴跌", "熔断", "跌停潮", "崩盘", "违约", "紧急降息", "紧急加息", "爆雷", "plunge", "plunges", "crash", "default", "emergency rate"],
        "priority": ["降息", "加息", "LPR", "降准", "人民币", "美联储", "rate cut", "rate hike", "油价", "oil prices", "汇率"],
        "exclude": ["彩票", "星座", "足球", "篮球", "celebrity"],
    },
    "world": {
        "name": "全球综合新闻",
        "require_match": False,
        "feeds": [
            "https://feeds.bbci.co.uk/news/world/rss.xml",
            gn("国际 局势 OR 外交 OR 冲突 when:1d"),
            gn_en("geopolitics OR diplomacy OR conflict OR sanctions when:1d"),
        ],
        "categories": {
            "政治外交": ["总统", "总理", "选举", "外交", "峰会", "会谈", "president", "prime minister", "election", "summit", "diplomacy", "talks"],
            "冲突安全": ["冲突", "袭击", "军事", "战争", "停火", "导弹", "war", "military", "missile", "ceasefire", "troops", "airstrike"],
            "灾害": ["地震", "台风", "洪水", "飓风", "海啸", "火山", "earthquake", "typhoon", "flood", "floods", "hurricane", "tsunami", "wildfire"],
            "科技": ["人工智能", "AI", "科技", "芯片", "tech", "technology"],
            "经济贸易": ["经济", "贸易", "关税", "GDP", "通胀", "economy", "trade", "inflation", "tariff", "tariffs"],
        },
        "alerts": ["突发", "爆炸", "强烈地震", "海啸", "政变", "恐怖袭击", "宣战", "explosion", "coup", "tsunami", "terror attack", "declares war", "magnitude 7"],
        "priority": ["中美", "台海", "南海", "关税", "制裁", "US-China", "sanctions", "tariff", "tariffs", "停火", "ceasefire"],
        "exclude": ["supermoon", "vampire", "明星", "综艺", "celebrity", "NFL", "NBA", "足球", "星座"],
    },
}
