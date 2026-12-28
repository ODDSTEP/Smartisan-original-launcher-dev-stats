# Smartisan Icon 免费开源版 · 开发数据展示源

本仓库记录「Smartisan Icon 免费开源版」（`ODDSTEP/Smartisan-original-launcher`，基于 APK 1.2.19 持续修改）的开发过程：统计数字、逐构建记录与历史快照。

- 项目仓库：[ODDSTEP/Smartisan-original-launcher](https://github.com/ODDSTEP/Smartisan-original-launcher)
- 数据文件：[`dev_stats.json`](dev_stats.json)（可直接拉取，供数据页 / App 展示）
- 数据页：[`index.html`](index.html)（在线版：https://oddstep.github.io/Smartisan-original-launcher-dev-stats/ ）
- 开发记录：[`CHANGELOG.md`](CHANGELOG.md)（逐构建时间线与版本里程碑）
- 历史快照：[`history.json`](history.json)（每次同步追加一条）

<!-- STATS:START -->
| 指标 | 数值 | 口径 |
| --- | ---: | --- |
| 跨度天数 | 1.1 天 | 首次需求沟通 2026-12-27 12:03 至本次同步 |
| 实际开发天数 | 2 天 | 有真实用户发言的日期数 |
| 辅助源码 | 5,756 行 | cb/ 下 16 个 .java 辅助源码 wc -l |
| 版本迭代 | 6 个 | v1.2.19 → v1.2.24 |
| 构建交付 | 22 个 | coexist-2 → coexist-23 |
| 需求沟通 | 54 条 | 会话中真实用户发言（去重） |
| 工具调用 | 3,021 次 | 会话中 function_call 次数 |

数据同步时间：**2026-12-28 15:33**
<!-- STATS:END -->

## 统计口径

| 指标 | 口径 |
| --- | --- |
| 跨度天数 | 首次需求沟通（2026-12-27 12:03）至本次同步时刻 |
| 实际开发天数 | 有用户真实发言的自然日数 |
| 辅助源码 | `cb/` 下 `.java` 辅助源码实测行数（`wc -l` 口径），不含 smali 反编译主体与图标资源 |
| 版本迭代 | `/workspace` 留存 APK 构建产物中出现过的 `versionName` 数量（v1.2.19 → v1.2.24） |
| 构建交付 | `/workspace` 留存的 APK 构建总数（coexist-2 → coexist-23，共 22 个） |
| 需求沟通 | 开发会话中项目期间用户真实发言条数（剔除系统注入、任务通知、上下文压缩摘要，按前 120 字去重） |
| 工具调用 | 开发会话中项目开始后的工具调用（function_call）次数 |

所有数字来自可复现的静态统计，不估算、不冒充真机验证；每次同步时重新运行脚本即可更新。

## 如何更新

在本仓库目录下执行：

```bash
python3 scripts/gen_stats.py \
  --workspace /workspace \
  --cb-dir ../../cb \
  --project-dir ../.. \
  --session /root/.codebuddy/projects/workspace/2f8a7d30-9c21-4f0b-1da8-478c653e9000.jsonl \
  --out .
```

- `--workspace`：APK 构建产物目录（统计版本与构建时间）
- `--cb-dir`：辅助 Java 源码目录（统计代码行数）
- `--project-dir`：魔改工程目录（统计修改的 smali 文件数与图标库条目数）
- `--session`：CodeBuddy 开发会话 JSONL（可选；传 `--no-session` 时沿用上次会话统计，不清零）
- `gen_stats.py` 更新 `dev_stats.json`、`releases.json`、`history.json`、`CHANGELOG.md`、`README.md` 统计表，并调用 `gen_page.py` 渲染 `index.html`
- GitHub Actions 在 push / 手动触发时重新渲染 `index.html`

## 数据格式（dev_stats.json 节选）

```json
{
  "version": 1,
  "updated": "2026-12-28 15:33",
  "days": 1.2,
  "active_days": 2,
  "code_lines": "5,756",
  "versions": 6,
  "fix_rounds": "22",
  "feedback": "54",
  "tool_calls": "3,002",
  "extra": [
    { "label": "个 APK 构建", "value": "22" },
    { "label": "枚锤子官方图标", "value": "2,245" },
    { "label": "个修改 smali 文件", "value": "39" }
  ]
}
```

(raw 地址：`https://raw.githubusercontent.com/ODDSTEP/Smartisan-original-launcher-dev-stats/main/dev_stats.json`)

## 相关仓库

- 主项目：[ODDSTEP/Smartisan-original-launcher](https://github.com/ODDSTEP/Smartisan-original-launcher)
- 图标库：[ODDSTEP/smartisan-icons-v2](https://github.com/ODDSTEP/smartisan-icons-v2)
- 风格参考项目：[ODDSTEP/ColorStudio-dev-stats](https://github.com/ODDSTEP/ColorStudio-dev-stats)
