#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 dev_stats.json / history.json / releases.json 渲染成 index.html（不改统计数字）。"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read(path, default):
    try:
        with open(os.path.join(ROOT, path), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def main():
    stats = read("dev_stats.json", {})
    hist = read("history.json", [])
    releases = read("releases.json", [])
    if not releases:
        releases = stats.get("releases", [])
    tpl_path = os.path.join(ROOT, "assets", "template.html")
    with open(tpl_path, "r", encoding="utf-8") as f:
        tpl = f.read()
    html = (tpl.replace("__STATS_JSON__", json.dumps(stats, ensure_ascii=False))
               .replace("__HISTORY_JSON__", json.dumps(hist, ensure_ascii=False))
               .replace("__RELEASES_JSON__", json.dumps(releases, ensure_ascii=False)))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("rendered index.html")

if __name__ == "__main__":
    main()
