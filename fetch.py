"""由 GitHub Actions 每 10 分钟自动运行：抓取 RSS -> 过滤/去重 -> 分类/告警/重点 -> 写入 news.json
只用 Python 自带库。本地测试：python fetch.py
"""
import json, re, hashlib, time, os, concurrent.futures as cf
import urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime
from config import BOARDS

KEEP_HOURS = 48
MAX_PER_BOARD = 300
OUT = "news.json"

def clean_title(t):
    """去掉标题末尾的 ' - 媒体名'，避免媒体名（如 'Breaking News'）误触发关键词"""
    return re.sub(r"\s+[-–|]\s+[^-–|]{1,80}$", "", t).strip()

def strip_source(t, src):
    if src and t.endswith(" - " + src): return t[: -len(src) - 3].strip()
    return clean_title(t)

def norm(t):
    return re.sub(r"\W+", "", clean_title(t).lower())[:60]

def hit(k, low):
    k = k.lower()
    if re.fullmatch(r"[a-z0-9&.\- ]+", k):   # 英文：整词匹配
        return re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", low) is not None
    return k in low                           # 中文：包含匹配

def first_hit(words, low):
    return next((w for w in words if hit(w, low)), None)

def analyze(cfg, title):
    """返回 (保留?, 分类, 级别, 命中词)。级别：3=告警 2=重点 1=普通"""
    low = clean_title(title).lower()
    if first_hit(cfg.get("exclude", []), low): return False, None, 0, None
    cat = next((c for c, kws in cfg["categories"].items() if first_hit(kws, low)), "其他")
    if cfg.get("require_match") and cat == "其他": return False, None, 0, None
    a = first_hit(cfg.get("alerts", []), low)
    if a: return True, cat, 3, a
    p = first_hit(cfg.get("priority", []), low)
    if p: return True, cat, 2, p
    return True, cat, 1, None

def parse_time(s):
    if not s: return None
    try: return parsedate_to_datetime(s).timestamp()
    except Exception: pass
    try: return datetime.fromisoformat(s.strip().replace("Z", "+00:00")).timestamp()
    except Exception: return None

def tag(el): return el.tag.split("}")[-1]

def parse_feed(data):
    root = ET.fromstring(data); out = []; chan = ""
    for el in root.iter():
        if tag(el) in ("channel", "feed"):
            for c in el:
                if tag(c) == "title": chan = (c.text or "").strip(); break
            break
    for it in root.iter():
        if tag(it) not in ("item", "entry"): continue
        f = {"title": "", "link": "", "source": "", "date": ""}
        for c in it:
            n = tag(c)
            if n == "title": f["title"] = (c.text or "").strip()
            elif n == "link": f["link"] = (c.text or "").strip() or c.get("href", "")
            elif n == "source": f["source"] = (c.text or "").strip()
            elif n in ("pubDate", "published", "updated") and not f["date"]: f["date"] = c.text or ""
        if f["title"]:
            out.append((f["title"], f["link"], f["source"] or chan, parse_time(f["date"])))
    return out

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (NewsBoard; GitHub Actions)"})
    with urllib.request.urlopen(req, timeout=20) as r: return r.read()

def main():
    now = time.time(); old = {}
    if os.path.exists(OUT):
        try: old = json.load(open(OUT, encoding="utf-8")).get("boards", {})
        except Exception: old = {}
    result, report = {}, []
    with cf.ThreadPoolExecutor(12) as ex:
        for b, cfg in BOARDS.items():
            items = {}
            # 旧数据按最新规则重新判断（改了关键词后旧新闻也会更新/被过滤）
            for i in old.get(b, {}).get("items", []):
                keep, cat, lv, kw = analyze(cfg, i["title"])
                if keep: items[i["id"]] = {**i, "title": clean_title(i["title"]) or i["title"], "cat": cat, "level": lv, "kw": kw, "alert": lv == 3}
            futs = {ex.submit(get, u): u for u in cfg["feeds"]}
            new = dropped = 0
            for fu in cf.as_completed(futs):
                try: rows = parse_feed(fu.result())
                except Exception as e:
                    report.append(f"[失败] {cfg['name']} {futs[fu][:70]} -> {e}"); continue
                for title, link, src, ts in rows:
                    title = strip_source(title, src)
                    iid = hashlib.md5(norm(title).encode()).hexdigest()
                    if iid in items: continue
                    keep, cat, lv, kw = analyze(cfg, title)
                    if not keep: dropped += 1; continue
                    items[iid] = {"id": iid, "title": title, "link": link, "source": src,
                                  "ts": min(ts or now, now), "recv": now, "cat": cat, "level": lv, "kw": kw, "alert": lv == 3}
                    new += 1
            keep = sorted((i for i in items.values() if now - i["ts"] < KEEP_HOURS * 3600), key=lambda i: -i["ts"])
            result[b] = {"name": cfg["name"], "items": keep[:MAX_PER_BOARD]}
            n3 = sum(i["level"] == 3 for i in result[b]["items"]); n2 = sum(i["level"] == 2 for i in result[b]["items"])
            report.append(f"{cfg['name']}: 新增 {new}，过滤 {dropped}，共 {len(result[b]['items'])}（告警 {n3} / 重点 {n2}）")
    json.dump({"updated": now, "interval": 600, "boards": result}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("\n".join(report))
    if all(len(v["items"]) == 0 for v in result.values()):
        raise SystemExit("所有数据源都没有抓到数据，请检查网络或数据源地址")

if __name__ == "__main__":
    main()
