# -*- coding: utf-8 -*-
"""中文 AI 味自检：原稿 vs 改后，十项对照。

用法：python check_ai_taste.py 原稿.md 改后.md
"""
import json, os, re, statistics, sys

空话 = ["赋能", "闭环", "抓手", "深度", "全面", "进一步", "持续", "有效", "助力", "护航",
        "不断", "夯实", "彰显", "践行", "落地", "生态", "维度", "格局", "赛道", "势能",
        "统筹", "聚焦", "锚定", "对齐", "沉淀", "体系化", "精细化"]
对称 = [(r"不是[^。]{2,20}而是", "不是…而是…"), (r"不仅[^。]{2,30}(而且|也|更)", "不仅…而且…"),
        (r"与[^。]{2,20}相比", "与…相比"), (r"既[^。]{2,20}又", "既…又…"),
        (r"在[^。]{4,20}的(大背景|背景)", "在…的背景下")]
升华 = ["贡献力量", "新的起点", "再上新台阶", "奠定坚实基础", "注入新动能", "谱写", "书写新篇章"]


def body(t):
    return "\n".join(l for l in t.splitlines() if not l.startswith("#"))


def sents(t):
    return [s.strip() for s in re.split(r"[。！？；\n]", body(t)) if len(s.strip()) >= 4]


def nums(t):
    return set(re.findall(r"\d[\d,\.]*\s*(?:万元|万|元|人|件|场|个|次|分钟|小时|%|名|位)?", t))


def snap(path):
    t = open(path, encoding="utf-8").read()
    ss = sents(t)
    lens = [len(s) for s in ss]
    paras = [p.strip() for p in body(t).split("\n") if len(p.strip()) > 20]
    plen = [len(p) for p in paras]
    return {
        "汉字": len(re.findall(r"[\u4e00-\u9fff]", t)),
        "句": len(ss),
        "均句长": round(statistics.mean(lens), 1) if lens else 0,
        "最长句": max(lens) if lens else 0,
        "超40": sum(1 for x in lens if x > 40),
        "段落": len(paras),
        "段长方差": round(statistics.pvariance(plen), 0) if len(plen) > 1 else 0,
        "空话": sum(t.count(w) for w in 空话),
        "对称": sum(len(re.findall(p, t)) for p, _ in 对称),
        "升华": sum(t.count(w) for w in 升华),
        "数字": nums(t),
        "全文": t,
    }


def check(src, dst):
    a, b = snap(src), snap(dst)
    dropped = a["数字"] - b["数字"]
    added = b["数字"] - a["数字"]
    items = {
        "平均句长变短": b["均句长"] <= a["均句长"],
        "最长句变短": b["最长句"] <= a["最长句"],
        "超 40 字的句子没变多": b["超40"] <= a["超40"],
        "空话词少了": b["空话"] < a["空话"] or a["空话"] == 0,
        "对称句式少了": b["对称"] <= a["对称"],
        "结尾没升华": b["升华"] <= a["升华"],
        "段落长短有差": b["段长方差"] >= a["段长方差"] * 0.6,
        "原有数字一个没丢": not dropped,
        "没编新数字": not added,
        "字数没暴涨": b["汉字"] <= a["汉字"] * 1.25,
    }
    return {
        "原稿": os.path.basename(src), "改后": os.path.basename(dst),
        "得分": f"{sum(items.values())}/10",
        "没做到": [k for k, v in items.items() if not v],
        "丢的数字": sorted(dropped), "多出的数字": sorted(added),
        "句长": f"{a['均句长']} → {b['均句长']}",
        "最长句": f"{a['最长句']} → {b['最长句']}",
        "空话": f"{a['空话']} → {b['空话']}",
    }


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("用法：python check_ai_taste.py 原稿.md 改后.md")
    print(json.dumps(check(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=1))
