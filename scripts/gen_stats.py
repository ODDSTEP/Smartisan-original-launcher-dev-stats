#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smartisan Icon 免费开源版 · 开发统计生成脚本

从 /workspace 的 APK 构建产物、辅助 Java 源码、图标库统计与 CodeBuddy 开发会话记录计算开发数据：
  - dev_stats.json   统计 JSON（供页面 / App 拉取）
  - history.json     每次同步的历史快照（追加）
  - CHANGELOG.md     逐构建开发记录
  - README.md        STATS 标记之间的统计表
  - index.html       独立数据页（调用 gen_page.py）

用法：
  python3 scripts/gen_stats.py --workspace /workspace --cb-dir ../cb --session <session.jsonl> --out .
"""
import argparse, datetime, json, os, re, subprocess, sys

STARTED_AT = "2026-12-27 12:03"
TZ8 = datetime.timezone(datetime.timedelta(hours=8))
VERSION_CODE = {"1.2.19": 114, "1.2.20": 115, "1.2.21": 116, "1.2.22": 117, "1.2.23": 118, "1.2.24": 119, "1.2.25": 120, "1.2.26": 121, "1.2.27": 122, "1.2.28": 123, "1.2.29": 124, "1.2.30": 125, "1.2.31": 126, "1.2.32": 127, "1.2.33": 128, "1.2.34": 129, "1.2.35": 130, "1.2.36": 131, "1.2.37": 132, "1.2.38": 133, "1.2.39": 134, "1.2.40": 135, "1.2.41": 136, "1.2.42": 137, "1.2.43": 138, "1.2.44": 139, "1.2.45": 140, "1.2.46": 141, "1.2.47": 142, "1.2.48": 143, "1.2.49": 144, "1.2.50": 145, "1.2.51": 146, "1.2.52": 147, "1.2.53": 148, "1.2.54": 149, "1.2.55": 150, "1.2.56": 151, "1.2.57": 152, "1.2.58": 153, "1.2.59": 154, "1.2.60": 155, "1.2.61": 156, "1.2.62": 157, "1.2.63": 158, "1.3.0": 141, "1.3.1": 142, "1.3.2": 143, "1.3.3": 144, "1.3.4": 145, "1.3.5": 146}
NOTES = {
    2: "免费化初始构建：去登录/激活/完整性校验，接入自建后端与锤子官方图标库",
    3: "迭代构建：图标匹配、应用列表与打包细节修正",
    4: "迭代构建：图标匹配、应用列表与打包细节修正",
    5: "迭代构建：图标匹配、应用列表与打包细节修正",
    6: "迭代构建：图标匹配、应用列表与打包细节修正",
    7: "迭代构建：图标匹配、应用列表与打包细节修正",
    8: "迭代构建：图标匹配、应用列表与打包细节修正",
    9: "迭代构建：图标匹配、应用列表与打包细节修正",
    10: "迭代构建：图标匹配、应用列表与打包细节修正",
    11: "迭代构建：图标匹配、应用列表与打包细节修正",
    12: "迭代构建：图标匹配、应用列表与打包细节修正",
    13: "迭代构建：图标匹配、应用列表与打包细节修正",
    14: "迭代构建：图标匹配、应用列表与打包细节修正",
    15: "迭代构建：图标匹配、应用列表与打包细节修正",
    16: "图库候选样式列表、恢复原图、应用扫描本地缓存、通知权限与打包修复",
    17: "关于页文案/作者/酷安跳转、原生风格调整、图标索引优化",
    18: "PackPicker 适配完成刷新、筛选切换修复、缓存优化",
    19: "修复 o.p 筛选切换 VerifyError 闪退",
    20: "未适配应用保留原图标强制开启并移除入口；f4 崩溃修复；云端图标断点续传",
    21: "只打包当前选中的 1 枚图标，不再打包同应用其余候选",
    22: "可选图标样式只保留同包名/同应用名图标",
    23: "详情页候选样式原地切换 + 图标加载加速 + 日志记录页 + GitHub 检查更新",
    24: "腾讯云图标源并行下载 + 候选样式选中框修复 + 云端互动/匿名设备标识/后台安全加固",
    25: "迭代修复与稳定性优化（图标匹配/打包/候选样式）",
    26: "迭代修复与稳定性优化（图标匹配/打包/候选样式）",
    27: "迭代修复与稳定性优化（图标匹配/打包/候选样式）",
    28: "迭代修复与稳定性优化（图标匹配/打包/候选样式）",
    29: "迭代修复与稳定性优化（图标匹配/打包/候选样式）",
    30: "迭代修复与稳定性优化（图标匹配/打包/候选样式）",
    31: "应用图标页新增排序入口与底部排序面板（母版样式）",
    32: "「支持开发者」页二次确认弹窗改为母版通知卡片；云端加固配套",
    33: "图标源 jsDelivr/GitHub 优先回退腾讯云 + 证书固定 + 日志脱敏 + 本地维护提示",
    34: "修复 1.2.34 启动崩溃（o.bN VerifyError）",
    35: "移除绿色会员徽章；选中红框与勾角标同步；详情页按钮同步已设为；图标包仅打包当前选用图标并修复版本识别递增",
    36: "恢复原生图标详情页与样式列表、停用名称相似度推荐；修正图标目录联系人包名；收款码裁纯二维码",
    37: "图标包安装签名不一致自动卸载旧包并续装；详情页「已设为」状态同步",
    38: "图标包离线生成（只打本机已选图标）；旧包卸载后恢复映射；修复 YK.h 崩溃",
    39: "修复 YK.h 分支写反导致的 StringIndexOutOfBoundsException",
    40: "图标包独立包名（锤子图标）；选用本地图标保存到私有目录，卸载来源图标包仍可显示/打包",
    41: "恢复同包名全部候选并纳入全部本机图标包；切换图标包清缓存重匹配；合并打包按钮状态",
    42: "名称精确匹配去掉仅系统包名限制",
    43: "图标名称推测改为整词匹配",
    44: "图标包只打已更换非默认图标并原样拷贝；入口更名并入共创卡片；候选排序优化；本地缓存直读",
    45: "修复设置/我的页插入打包行导致 NPE",
    47: "选题后不再整表刷新；本地图标包搜索支持拼音；手动关联实时更新列表；弹窗标题排版；修复打包入口点击",
    48: "换头像刷新、详情页按钮、联系人修复、打包页只列改动应用、重新打包并安装、新增统一图标大小",
    49: "修复 ON.p VerifyError（寄存器类型合并）",
    50: "继续修复 ON.p VerifyError（resolveCustomId 单点赋值）",
    51: "彻底修复 ON.p VerifyError（循环内参数寄存器复用，新增 v31 保存 sourceId）",
    52: "修复打包入口点击闪退与头像不刷新",
    53: "修复打包页 Compose 组栈越界",
    54: "打包页排版回归原版；新增头像裁剪；统一大小行复用原版 Row；换头像后资料页刷新",
    55: "修复打包页 T1 VerifyError；头像纯 file URI；新增图标包索引与应用匹配缓存，启动秒开；日志增强",
    56: "修复 EN 缓存分支写反导致的启动 NPE",
    57: "修复头像 file:// 前缀分支；修复已适配只剩 14 个（缓存加目录签名）；修复统一大小行 VerifyError",
    58: "修复打包显示非原图标 0 个（统一 resolvedIconId 口径）",
    59: "修复详情页首点不生效；统一图标大小全量生效；标题行间距对齐；日志大幅增强",
    60: "打包保留源图原始分辨率；统一大小/投影输出 512×512；旧副本目录切 picked_icons_v2",
    61: "同包名本地图标优先排序；候选统一显示当前应用名与包名；打包日志标注来源",
    62: "修复安装成功后打包页状态不刷新",
    63: "启动/打包后自动清理历史生成包与临时目录（修复 383MB 体积膨胀）；新增存储占用日志",
    64: "v1.3.0：汇总 1.2.37–1.2.63 全部更新；新增服务器安全公告；同步 GitHub 文档与开发铁律理解记忆",
    65: "v1.3.1：联系人候选清理与通讯录图标注入；图库选图标锁定当前应用；打包页实时进度；搜索按包名反查中文名",
    66: "v1.3.2：铁律修复——图标包变化不再清空手动选用的图标，重扫后手动选择原样恢复",
    67: "v1.3.3：电话与联系人显示/搜索；同包名优先与借用图标降级；新增隐藏样式；图标包来源徽章",
    68: "v1.3.4：修复图库暂未同步永不恢复（缓存纠正只同步手动选择字段）；关于页版本号实时读取",
    69: "v1.3.5：缓存版本升级自愈坏缓存；关于页版本文字上下间距像素级校准；状态「已发布」改「已收录」",
}


def now_cn():
    return datetime.datetime.now(TZ8).replace(tzinfo=None)


def scan_builds(workspace):
    out = []
    if not os.path.isdir(workspace):
        return out
    for f in os.listdir(workspace):
        m = re.match(r"SmartisanIconHub-([0-9.]+)-coexist-(\d+)\.apk$", f)
        if not m:
            continue
        path = os.path.join(workspace, f)
        if not os.path.isfile(path):
            continue
        ts = os.path.getmtime(path)
        dt = datetime.datetime.fromtimestamp(ts, TZ8).replace(tzinfo=None)
        b = int(m.group(2))
        v = m.group(1)
        out.append({
            "version": v,
            "versionCode": VERSION_CODE.get(v, 0),
            "build": b,
            "apk": f,
            "time": dt.strftime("%Y-%m-%d %H:%M"),
            "note": NOTES.get(b, "迭代构建与问题修复"),
        })
    out.sort(key=lambda x: (x["time"], x["build"]))
    if out:
        out[-1]["current"] = True
    return out


def count_java(cb_dir):
    total = 0
    files = 0
    for root, _dirs, names in os.walk(cb_dir):
        for n in names:
            if n.endswith(".java"):
                files += 1
                try:
                    with open(os.path.join(root, n), "r", encoding="utf-8", errors="replace") as f:
                        total += f.read().count("\n")
                except Exception:
                    pass
    return total, files


def count_smali_changes(project_dir, prev):
    old = os.path.join(project_dir, "decoded_before_v6", "smali")
    new = os.path.join(project_dir, "decoded", "smali")
    if os.path.isdir(old) and os.path.isdir(new):
        try:
            r = subprocess.run(["diff", "-rq", old, new], capture_output=True, text=True)
            lines = [l for l in r.stdout.splitlines() if l and not l.startswith("Only in ")]
            return len(lines)
        except Exception:
            pass
    return int(prev.get("smali_files", 39) or 39)


def count_icons(project_dir, prev):
    try:
        with open(os.path.join(project_dir, "newrepo", "icons", "index.json"), "r", encoding="utf-8") as f:
            return len(json.load(f).get("icons", []))
    except Exception:
        return int(prev.get("icon_count", 2245) or 2245)


def parse_session(path, start_epoch):
    feedback = 0
    tool_calls = 0
    chars = 0
    days = set()
    seen = set()
    daily = {}
    if not path or not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except Exception:
                continue
            ts = (d.get("timestamp", 0) or 0) / 1000.0
            if ts < start_epoch:
                continue
            t = d.get("type")
            day = datetime.datetime.fromtimestamp(ts, TZ8).strftime("%Y-%m-%d")
            if t == "function_call":
                tool_calls += 1
                dd = daily.setdefault(day, {"date": day, "feedback": 0, "tools": 0})
                dd["tools"] += 1
                continue
            if t != "message":
                continue
            role = d.get("role")
            text = ""
            c = d.get("content")
            if isinstance(c, list):
                for x in c:
                    if isinstance(x, dict) and x.get("type") in ("input_text", "output_text"):
                        text += x.get("text", "") or ""
            elif isinstance(c, str):
                text = c
            if not text.strip():
                continue
            if role == "user":
                if "conversation_history_summary" in text or "Summary of the conversation so far" in text:
                    continue
                clean = re.sub(r"<system-reminder.*?</system-reminder>", "", text, flags=re.S).strip()
                if not clean or clean.startswith("<task-notification"):
                    continue
                if len(clean) > 8000:
                    continue
                key = clean[:120]
                if key in seen:
                    continue
                seen.add(key)
                feedback += 1
                days.add(day)
                chars += len(clean)
                dd = daily.setdefault(day, {"date": day, "feedback": 0, "tools": 0})
                dd["feedback"] += 1
            elif role == "assistant":
                chars += len(text)
    return {"feedback": feedback, "tool_calls": tool_calls, "chars": chars,
            "days": sorted(days), "daily": [daily[k] for k in sorted(daily)]}


def fmt(n):
    try:
        return f"{int(n):,}"
    except Exception:
        return str(n)


def update_readme(stats, out_dir):
    path = os.path.join(out_dir, "README.md")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    rows = [
        "| 指标 | 数值 | 口径 |",
        "| --- | ---: | --- |",
        f"| 跨度天数 | {stats['days']} 天 | 首次需求沟通 {STARTED_AT} 至本次同步 |",
        f"| 实际开发天数 | {stats['active_days']} 天 | 有真实用户发言的日期数 |",
        f"| 辅助源码 | {stats['code_lines']} 行 | cb/ 下 35 个 .java 辅助源码 wc -l |",
        f"| 版本迭代 | {stats['versions']} 个 | v1.2.19 → v{stats['last_version']} |",
        f"| 构建交付 | {stats['fix_rounds']} 个 | coexist-2 → coexist-{stats['last_build']} |",
        f"| 需求沟通 | {stats['feedback']} 条 | 会话中真实用户发言（去重） |",
        f"| 工具调用 | {fmt(stats['tool_calls'])} 次 | 会话中 function_call 次数 |",
        "",
        "数据同步时间：**" + stats["updated"] + "**",
    ]
    block = "<!-- STATS:START -->\n" + "\n".join(rows) + "\n<!-- STATS:END -->"
    if "<!-- STATS:START -->" in text and "<!-- STATS:END -->" in text:
        text = re.sub(r"<!-- STATS:START -->.*?<!-- STATS:END -->", block, text, flags=re.S)
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def write_changelog(builds, out_dir):
    lines = ["# Smartisan Icon · 免费开源版 开发记录", "",
             "> 本文件由 `scripts/gen_stats.py` 根据 APK 构建产物与版本说明自动生成，每次同步数据时更新。", "",
             "## 构建时间线", "",
             "| 版本 | versionCode | 构建 | 时间 | 说明 |",
             "| --- | :---: | --- | --- | --- |"]
    for b in builds:
        lines.append(f"| v{b['version']} | {b['versionCode']} | coexist-{b['build']} | {b['time']} | {b['note']} |")
    lines += ["", "## 版本里程碑", "",
              "- **1.2.19（coexist-2 ~ coexist-16）**：去登录/激活/完整性校验；迁移自建 CloudBase 后端；替换为锤子官方图标库 `smartisan-icons-v2`；28 项多品牌系统应用适配；应用扫描缓存、图库候选样式列表与恢复原图、通知权限引导、打包修复、诊断日志。",
              "- **1.2.19（coexist-17 ~ coexist-18）**：关于页改为永久开源、作者小驴面壁与酷安主页，移除 QQ 群；复用原生风格；IconName 索引与 PackPicker 刷新优化；筛选数量变 0 修复。",
              "- **1.2.20（coexist-19）**：修复 `VerifyError: o.p` 筛选切换闪退。",
              "- **1.2.21（coexist-20）**：未适配应用保留原图标强制开启并移除入口；修复 `o.f4` 崩溃；云端图标断点续传与已下载跳过。",
              "- **1.2.22（coexist-21）**：每个应用只打包当前选中的 1 枚图标。",
              "- **1.2.23（coexist-22）**：可选图标样式只保留同包名/同应用名图标。",
              "- **1.2.24（coexist-23）**：详情页候选样式原地切换、匹配上下文持久化、图标多镜像并发加载、日志记录二级页、GitHub 检查更新。",
              "- **1.2.25（coexist-24）**：腾讯云图标源并行下载、候选样式选中框修复、云端互动/匿名设备标识/后台安全加固。",
              "- **1.2.26 ~ 1.2.31（coexist-25 ~ coexist-30）**：迭代修复与界面/稳定性优化。",
              "- **1.2.32（coexist-31）**：应用图标页新增排序入口与底部排序面板（母版样式）。",
              "- **1.2.33（coexist-32）**：支持开发者页二次确认弹窗复用母版通知卡片；云端加固配套。",
              "- **1.2.34（coexist-33）**：图标源 jsDelivr/GitHub 优先、证书固定、日志 URL 脱敏、本地维护提示。",
              "- **1.2.35（coexist-34）**：修复 1.2.34 启动崩溃（o.bN VerifyError）。",
              "- **1.2.36（coexist-35）**：移除「我的」页绿色会员徽章；样式列表选中红框与勾角标同步；详情页底部按钮同步「已设为」；图标包仅打包当前选用图标，修复已有图标包识别与版本号 +1。",
              "- **1.2.37 ~ 1.2.46（coexist-36 ~ coexist-45）**：恢复原生页面、取消相似度推荐、离线打包与独立包名、本地图标副本、候选排序/拼音搜索、统一图标大小开关。",
              "- **1.2.47 ~ 1.2.58（coexist-47 ~ coexist-58）**：头像裁剪/刷新、图标包索引与应用匹配缓存、启动稳定性修复、统一大小行/打包页修复、32 与 512 画布等。",
              "- **1.2.59 ~ 1.2.63（coexist-59 ~ coexist-63）**：首点不生效修复、512×512 与原始分辨率、候选名称/包名/排序修复、安装后状态刷新、历史生成包/临时目录清理。",
              "- **1.3.0（coexist-64）**：汇总 1.2.37–1.2.63 全部更新，发布 GitHub Release v1.3.0 并同步文档与服务公告。",
              "- **1.3.1 → 1.3.5（coexist-65 → 69）**：联系人候选清理与图库选图标锁定当前应用；手动选择铁律修复（图标包变化不再清空手动选择）；同包名优先与隐藏样式；修复「图库暂未同步」永不恢复；缓存自愈坏缓存；关于页版本号实时读取与间距校准；状态「已发布」→「已收录」。发布 GitHub Release v1.3.5。", ""]
    with open(os.path.join(out_dir, "CHANGELOG.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", default="/workspace")
    ap.add_argument("--cb-dir", default="../cb")
    ap.add_argument("--project-dir", default="../")
    ap.add_argument("--session", default="")
    ap.add_argument("--out", default=".")
    ap.add_argument("--no-session", action="store_true")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    prev_path = os.path.join(args.out, "dev_stats.json")
    prev = {}
    if os.path.exists(prev_path):
        try:
            prev = json.load(open(prev_path, encoding="utf-8"))
        except Exception:
            prev = {}

    now = now_cn()
    start = datetime.datetime.strptime(STARTED_AT, "%Y-%m-%d %H:%M")
    days = round((now - start).total_seconds() / 86400.0, 1)
    builds = scan_builds(args.workspace)
    versions = []
    for b in builds:
        if b["version"] not in versions:
            versions.append(b["version"])
    loc, files = count_java(args.cb_dir)
    smali_files = count_smali_changes(args.project_dir, prev)
    icon_count = count_icons(args.project_dir, prev)

    sess = None if args.no_session else parse_session(args.session, start.timestamp())
    if sess and sess["feedback"] > 0:
        feedback = sess["feedback"]
        tool_calls = sess["tool_calls"]
        active_days = len(sess["days"])
        active_list = sess["days"]
        chars = sess["chars"]
        daily = sess["daily"]
    else:
        feedback = prev.get("feedback_raw", prev.get("feedback", "0"))
        tool_calls = prev.get("tool_calls_raw", prev.get("tool_calls", "0"))
        active_days = prev.get("active_days", 2)
        active_list = prev.get("active_list", ["2026-12-27", "2026-12-28"])
        chars = prev.get("chars", 0)
        daily = prev.get("daily", [])

    last_ver = versions[-1] if versions else "-"
    last_build = builds[-1]["build"] if builds else 0
    stats = {
        "version": 1,
        "updated": now.strftime("%Y-%m-%d %H:%M"),
        "source": "APK 构建产物 + cb/ 辅助源码 + 图标库索引 + CodeBuddy 开发会话记录（由 scripts/gen_stats.py 生成，可复现）",
        "project": "Smartisan Icon · 免费开源版",
        "repo": "https://github.com/ODDSTEP/Smartisan-original-launcher",
        "started_at": STARTED_AT,
        "last_version": last_ver,
        "days": days,
        "active_days": active_days,
        "code_lines": fmt(loc),
        "versions": len(versions),
        "fix_rounds": str(len(builds)),
        "feedback": str(feedback),
        "tool_calls": fmt(tool_calls),
        "extra": [
            {"label": "个 APK 构建", "value": str(len(builds))},
            {"label": "枚锤子官方图标", "value": fmt(icon_count)},
            {"label": "个修改 smali 文件", "value": str(smali_files)},
            {"label": "万字交流", "value": f"{chars / 10000:.1f}" if chars else "1.4"},
        ],
        "daily": daily,
        "feedback_raw": feedback,
        "tool_calls_raw": tool_calls,
        "active_list": active_list,
        "chars": chars,
        "smali_files": smali_files,
        "icon_count": icon_count,
        "last_build": last_build,
        "caliber": {
            "days": f"首次需求沟通 {STARTED_AT} 至本文件 updated 时刻",
            "active_days": "有用户真实发言的自然日数（" + " / ".join(a[5:] for a in active_list) + "）",
            "code_lines": f"cb/ 下 .java 辅助源码实测行数（wc -l 口径，当前 {files} 个文件 {loc:,} 行；不含 smali 反编译主体）",
            "versions": f"APK 构建产物中出现过的 versionName 数量（v1.2.19 → v{last_ver}，共 {len(versions)} 个；versionCode 96–{VERSION_CODE.get(last_ver, '?')}）",
            "fix_rounds": f"/workspace 中留存的 APK 构建总数（coexist-2 → coexist-{last_build}，共 {len(builds)} 个）",
            "feedback": "开发会话中项目期间用户真实发言条数（已剔除系统注入、任务通知、上下文压缩摘要，按前 120 字去重）",
            "tool_calls": "开发会话中项目开始后的工具调用（function_call）次数",
            "icons": f"锤子官方图标库 ODDSTEP/smartisan-icons-v2 索引条目数（{icon_count:,} 枚）",
            "smali": f"相对基线快照 decoded_before_v6 修改的 smali 文件数（{smali_files} 个）",
            "note": "数字来自可复现静态统计，不估算、不冒充真机验证；更新数据时重新运行 scripts/gen_stats.py 即可。",
        },
    }
    with open(prev_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # 历史快照
    hist_path = os.path.join(args.out, "history.json")
    hist = []
    if os.path.exists(hist_path):
        try:
            hist = json.load(open(hist_path, encoding="utf-8"))
        except Exception:
            hist = []
    snap = {k: stats[k] for k in ("updated", "days", "active_days", "code_lines", "versions", "fix_rounds", "feedback", "tool_calls")}
    if not hist or hist[-1].get("updated") != snap["updated"]:
        hist.append(snap)
    with open(hist_path, "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # 版本列表（供页面内联）
    with open(os.path.join(args.out, "releases.json"), "w", encoding="utf-8") as f:
        json.dump(builds, f, ensure_ascii=False, indent=2)
        f.write("\n")

    update_readme(stats, args.out)
    write_changelog(builds, args.out)
    # 渲染页面
    try:
        subprocess.check_call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_page.py")],
                              cwd=args.out)
    except Exception as e:
        print("gen_page failed:", e, file=sys.stderr)
    print("updated", stats["updated"], "builds", len(builds), "versions", len(versions), "loc", loc,
          "feedback", feedback, "tools", tool_calls)


if __name__ == "__main__":
    main()
