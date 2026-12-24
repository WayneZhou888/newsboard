"""每半小时由 GitHub Actions 自动运行：抓取 RSS -> 去重 -> 分类/告警 -> 写入 news.json
只用 Python 自带库，无需安装任何东西。本地测试：python fetch.py
"""
import json, re, hashlib, time, os, concurrent.futures as cf
import urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime
from config import BOARDS

KEEP_HOURS = 48      # 保留最近 48 小时
MAX_PER_BOARD = 300
OUT = "news.json"

def norm(t):
    t = re.sub(r"\s+-\s+[^-]+$", "", t)
    return re.sub(r"\W+", "", t.lower())[:60]

def parse_time(s):
    if not s: return None
    try: return parsedate_to_datetime(s).timestamp()
    except Exception: pass
    try: return datetime.fromisoformat(s.strip().replace("Z", "+00:00")).timestamp()
    except Exception: return None

def strip_ns(tag): return tag.split("}")[-1]

def parse_feed(data):
    """解析 RSS 2.0 / Atom，返回 [(title, link, source, ts, summary)]"""
    root = ET.fromstring(data); out = []
    chan_title = ""
    for el in root.iter():
        if strip_ns(el.tag) in ("channel", "feed"):
            for c in el:
                if strip_ns(c.tag) == "title": chan_title = (c.text or "").strip(); break
            break
    for it in root.iter():
        if strip_ns(it.tag) not in ("item", "entry"): continue
        f = {"title": "", "link": "", "source": "", "date": "", "summary": ""}
        for c in it:
            n = strip_ns(c.tag)
            if n == "title": f["title"] = (c.text or "").strip()
            elif n == "link": f["link"] = (c.text or "").strip() or c.get("href", "")
            elif n == "source": f["source"] = (c.text or "").strip()
            elif n in ("pubDate", "published", "updated") and not f["date"]: f["date"] = c.text or ""
            elif n in ("description", "summary"): f["summary"] = re.sub("<[^>]+>", "", c.text or "")[:300]
        if f["title"]:
            out.append((f["title"], f["link"], f["source"] or chan_title, parse_time(f["date"]), f["summary"]))
    return out

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (NewsBoard; GitHub Actions)"})
    with urllib.request.urlopen(req, timeout=20) as r: return r.read()


def _hit(k, low):
    """英文关键词按整词匹配（避免 AI 命中 container），中文按包含匹配"""
    k = k.lower()
    if re.fullmatch(r"[a-z0-9&.\- ]+", k):
        return re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", low) is not None
    return k in low

def classify(cfg, text):
    low = text.lower()
    cat = next((c for c, kws in cfg["categories"].items() if any(_hit(k, low) for k in kws)), "其他")
    return cat, any(_hit(k, low) for k in cfg["alerts"])

def main():
    now = time.time()
    old = {}
    if os.path.exists(OUT):
        try: old = json.load(open(OUT, encoding="utf-8")).get("boards", {})
        except Exception: old = {}
    result, report = {}, []
    with cf.ThreadPoolExecutor(12) as ex:
        for b, cfg in BOARDS.items():
            items = {i["id"]: i for i in old.get(b, {}).get("items", [])}
            futs = {ex.submit(get, u): u for u in cfg.get("feeds", [])}
            new = 0
            for fu in cf.as_completed(futs):
                try: rows = parse_feed(fu.result())
                except Exception as e:
                    report.append(f"[失败] {b} {futs[fu][:70]} -> {e}"); continue
                for title, link, src, ts, summ in rows:
                    iid = hashlib.md5(norm(title).encode()).hexdigest()
                    if iid in items: continue
                    cat, alert = classify(cfg, title + " " + summ)
                    items[iid] = {"id": iid, "title": title, "link": link, "source": src,
                                  "ts": ts or now, "recv": now, "cat": cat, "alert": alert}
                    new += 1
            keep = [i for i in items.values() if now - i["ts"] < KEEP_HOURS * 3600]
            keep.sort(key=lambda i: -i["ts"])
            result[b] = {"name": cfg["name"], "items": keep[:MAX_PER_BOARD]}
            report.append(f"{cfg['name']}: 新增 {new} 条，共 {len(result[b]['items'])} 条")
    json.dump({"updated": now, "boards": result}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("\n".join(report))
    if all(len(v["items"]) == 0 for v in result.values()):
        raise SystemExit("所有数据源都没有抓到数据，请检查网络或数据源地址")

if __name__ == "__main__":
    main()
