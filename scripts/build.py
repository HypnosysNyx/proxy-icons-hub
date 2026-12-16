#!/usr/bin/env python3
"""proxy-icons-hub 构建脚本（纯 Python 3 标准库，零第三方依赖）。

功能概览
--------
1. 按 ``sources.json`` 浅克隆各上游图标库（单个库失败只打印 WARNING 并跳过，
   全部选中库都失败时才以非 0 状态退出）。
2. 仅扫描每个源库声明的 ``paths`` 子目录中的图片文件
   （.png / .svg / .webp / .jpg / .jpeg，忽略隐藏文件与隐藏目录）。
3. 生成 Quantumult X / Loon / Stash 可订阅的图标集 JSON：
   ``gallery/<id>.json``（jsDelivr）、``gallery/<id>-raw.json``（GitHub Raw）、
   ``gallery/all.json``、``gallery/all-raw.json``。
4. 生成网页画廊使用的紧凑索引 ``docs/data.json``。
5. 动态生成客户端适配文件：
   ``clients/clash-override.js``（Mihomo / Clash Verge Rev / FlClash 覆写脚本）、
   ``clients/substore-icons.js``（Sub-Store 脚本操作符）、
   ``clients/surge-icon-map.json``（Surge / Shadowrocket / Sing-box 图标映射）。
   图标 URL 优先从本次已索引的真实图标中按库优先级匹配
   （qure > orz3 > whatsinstash > blackmatrix7 > 其他）；
   ``--only`` 模式未包含对应库时，回落到 Koolson/Qure 仓库
   ``IconSet/Color/*.png`` 的真实路径（文件名已逐一核实存在于上游仓库）。
6. 可选 ``--zip``：生成 ``dist/icons-<id>.zip`` 与 ``dist/all-icons.zip``，
   ZIP 内部路径为 ``<id>/<上游仓库内相对路径>``，使用 ZIP_DEFLATED 压缩。

缓存行为
--------
- 传 ``--cache-dir <dir>`` 时克隆到 ``<dir>/<id>``；若该目录已存在且非空，
  直接复用、不重新克隆（便于离线复测与增量调试；需要刷新时请手动删除对应目录）。
- 不传 ``--cache-dir`` 时使用临时目录，构建结束自动清理；
  ``--keep-cache`` 可保留该临时目录并打印其路径。
"""

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile
from pathlib import Path

IMAGE_EXTENSIONS = {".png", ".svg", ".webp", ".jpg", ".jpeg"}

# 客户端图标匹配时的上游库优先级（数值越小越优先），未列出的库统一为 4。
SOURCE_PRIORITY = {
    "qure": 0,
    "orz3": 1,
    "whatsinstash": 2,
    "blackmatrix7": 3,
}

# 回落图标所在的已验证上游仓库（Koolson/Qure，master 分支，IconSet/Color 目录）。
FALLBACK_REPO = "Koolson/Qure"
FALLBACK_BRANCH = "master"
FALLBACK_DIR = "IconSet/Color"

# ---------------------------------------------------------------------------
# 策略组 / 服务分类规则
#
# 每条规则包含：
#   key        分类标识（用于 surge-icon-map.json 的键）
#   label      中文显示名
#   pattern    匹配策略组名 / 节点名的正则（中英文关键词，JS RegExp 语法，
#              不含定界符与 flags，生成 JS 时以 new RegExp(pattern, "i") 使用）
#   keywords   在已索引图标文件名（stem，小写）中查找真实图标时用的关键词；
#              长度 <= 2 的关键词只做整名或前缀段匹配，避免 "ai"、"in" 之类误伤
#   fallback   --only 模式未索引到对应图标时回落的 Qure IconSet/Color 文件名，
#              以下文件名均已核实真实存在于 Koolson/Qure@master 的该目录下
#   node       是否也用于 Sub-Store 节点图标补齐（地区类为 True）
#
# 规则顺序即匹配顺序：地区在前、具体服务居中、兜底类（直连 / 漏网之鱼）在后，
# 避免「香港 Netflix」之类名字被流媒体规则抢先匹配时仍能落到地区图标上；
# 反之「Netflix」纯服务组不会命中地区规则。
# ---------------------------------------------------------------------------
CATEGORY_RULES = [
    {
        "key": "hong-kong",
        "label": "香港",
        "pattern": r"(香港|港澳|Hong\s*Kong|\bHK\b|HKG)",
        "keywords": ["hong_kong", "hongkong", "hk"],
        "fallback": "Hong_Kong.png",
        "node": True,
    },
    {
        "key": "macao",
        "label": "澳门",
        "pattern": r"(澳门|澳門|Macao|Macau|\bMO\b)",
        "keywords": ["macao", "macau", "mo"],
        "fallback": "Macao.png",
        "node": True,
    },
    {
        "key": "taiwan",
        "label": "台湾",
        "pattern": r"(台湾|台灣|台北|Taiwan|Taipei|\bTW\b|TPE)",
        "keywords": ["taiwan", "taipei", "tw"],
        "fallback": "Taiwan.png",
        "node": True,
    },
    {
        "key": "singapore",
        "label": "新加坡",
        "pattern": r"(新加坡|狮城|獅城|Singapore|\bSG\b|\bSIN\b)",
        "keywords": ["singapore", "sg"],
        "fallback": "Singapore.png",
        "node": True,
    },
    {
        "key": "japan",
        "label": "日本",
        "pattern": r"(日本|东京|東京|大阪|Japan|Tokyo|Osaka|\bJP\b|NRT|HND|KIX)",
        "keywords": ["japan", "tokyo", "osaka", "jp"],
        "fallback": "Japan.png",
        "node": True,
    },
    {
        "key": "korea",
        "label": "韩国",
        "pattern": r"(韩国|韓國|首尔|首爾|Korea|Seoul|\bKR\b|ICN)",
        "keywords": ["korea", "seoul", "kr"],
        "fallback": "Korea.png",
        "node": True,
    },
    {
        "key": "united-states",
        "label": "美国",
        "pattern": (
            r"(美国|美國|洛杉矶|洛杉磯|纽约|紐約|西雅图|西雅圖|硅谷|矽谷|圣何塞|聖何塞|"
            r"旧金山|舊金山|芝加哥|达拉斯|達拉斯|United\s*States|America|USA|\bUS\b|"
            r"Los\s*Angeles|New\s*York|Seattle|San\s*Jose|San\s*Francisco|LAX|SFO|SJC|JFK|ORD|DFW)"
        ),
        "keywords": ["united_states", "unitedstates", "america", "usa", "us"],
        "fallback": "United_States.png",
        "node": True,
    },
    {
        "key": "united-kingdom",
        "label": "英国",
        "pattern": r"(英国|英國|伦敦|倫敦|United\s*Kingdom|Britain|London|\bUK\b|\bGB\b|LHR)",
        "keywords": ["united_kingdom", "britain", "london", "uk", "gb"],
        "fallback": "UK.png",
        "node": True,
    },
    {
        "key": "germany",
        "label": "德国",
        "pattern": r"(德国|德國|法兰克福|法蘭克福|柏林|Germany|Frankfurt|Berlin|\bDE\b|FRA)",
        "keywords": ["germany", "frankfurt", "berlin", "de"],
        "fallback": "Germany.png",
        "node": True,
    },
    {
        "key": "france",
        "label": "法国",
        "pattern": r"(法国|法國|巴黎|France|Paris|\bFR\b|CDG)",
        "keywords": ["france", "paris", "fr"],
        "fallback": "France.png",
        "node": True,
    },
    {
        "key": "russia",
        "label": "俄罗斯",
        "pattern": r"(俄罗斯|俄羅斯|莫斯科|Russia|Moscow|\bRU\b)",
        "keywords": ["russia", "moscow", "ru"],
        "fallback": "Russia.png",
        "node": True,
    },
    {
        "key": "australia",
        "label": "澳大利亚",
        "pattern": r"(澳大利亚|澳大利亞|澳洲|悉尼|墨尔本|墨爾本|Australia|Sydney|Melbourne|\bAU\b|SYD)",
        "keywords": ["australia", "sydney", "melbourne", "au"],
        "fallback": "Australia.png",
        "node": True,
    },
    {
        "key": "canada",
        "label": "加拿大",
        "pattern": r"(加拿大|多伦多|多倫多|温哥华|溫哥華|Canada|Toronto|Vancouver|\bCA\b|YYZ|YVR)",
        "keywords": ["canada", "toronto", "vancouver", "ca"],
        "fallback": "Canada.png",
        "node": True,
    },
    {
        "key": "india",
        "label": "印度",
        "pattern": r"(印度|孟买|孟買|India|Mumbai|\bIN\b|BOM)",
        "keywords": ["india", "mumbai", "in"],
        "fallback": "India.png",
        "node": True,
    },
    {
        "key": "turkey",
        "label": "土耳其",
        "pattern": r"(土耳其|伊斯坦布尔|伊斯坦堡|Turkey|Türkiye|Turkiye|Istanbul|\bTR\b|IST)",
        "keywords": ["turkey", "turkiye", "istanbul", "tr"],
        "fallback": "Turkey.png",
        "node": True,
    },
    {
        "key": "uae",
        "label": "阿联酋",
        "pattern": r"(阿联酋|阿聯酋|迪拜|United\s*Arab\s*Emirates|UAE|Dubai|\bAE\b|DXB)",
        "keywords": ["united_arab_emirates", "uae", "dubai", "ae"],
        # Qure IconSet/Color 下无阿联酋专属图标，回落到全球图标（已核实存在）。
        "fallback": "Global.png",
        "node": True,
    },
    {
        "key": "china",
        "label": "中国大陆",
        "pattern": r"(中国大陆|中國大陸|回国|回國|China\s*Mainland|\bCN\b)",
        "keywords": ["china", "cn"],
        "fallback": "China.png",
        "node": True,
    },
    {
        "key": "auto",
        "label": "自动选择",
        "pattern": r"(自动选择|自動選擇|自动|自動|延迟选优|延遲選優|Auto|URL[-\s]?Test|UrlTest|Best\s*Latency)",
        "keywords": ["auto"],
        "fallback": "Auto.png",
        "node": False,
    },
    {
        "key": "fallback-group",
        "label": "故障转移",
        "pattern": r"(故障转移|故障轉移|故障切换|故障切換|容灾|容災|Fallback|Failover|Fail[-\s]?Over)",
        "keywords": ["available", "fallback", "failover"],
        "fallback": "Available.png",
        "node": False,
    },
    {
        "key": "load-balance",
        "label": "负载均衡",
        "pattern": r"(负载均衡|負載均衡|均衡|Load[-\s]?Balance|Round[-\s]?Robin|Balancing)",
        "keywords": ["round_robin", "load_balance", "loadbalance"],
        "fallback": "Round_Robin.png",
        "node": False,
    },
    {
        "key": "netflix",
        "label": "Netflix",
        "pattern": r"(Netflix|奈飞|奈飛)",
        "keywords": ["netflix"],
        "fallback": "Netflix.png",
        "node": False,
    },
    {
        "key": "youtube",
        "label": "YouTube",
        "pattern": r"(YouTube|油管)",
        "keywords": ["youtube"],
        "fallback": "YouTube.png",
        "node": False,
    },
    {
        "key": "disney-plus",
        "label": "Disney+",
        "pattern": r"(Disney\+?|迪士尼)",
        "keywords": ["disney"],
        "fallback": "Disney.png",
        "node": False,
    },
    {
        "key": "spotify",
        "label": "Spotify",
        "pattern": r"(Spotify|声破天|聲破天)",
        "keywords": ["spotify"],
        "fallback": "Spotify.png",
        "node": False,
    },
    {
        "key": "tiktok",
        "label": "TikTok",
        "pattern": r"(TikTok|抖音国际|抖音國際)",
        "keywords": ["tiktok"],
        "fallback": "TikTok.png",
        "node": False,
    },
    {
        "key": "bilibili",
        "label": "Bilibili",
        "pattern": r"(Bilibili|哔哩哔哩|嗶哩嗶哩|B站|B\s*站)",
        "keywords": ["bilibili"],
        # Qure 中该文件名为小写 bilibili.png（已核实）。
        "fallback": "bilibili.png",
        "node": False,
    },
    {
        "key": "emby",
        "label": "Emby",
        "pattern": r"(Emby|媒体库|媒體庫|影视|影視)",
        "keywords": ["emby"],
        "fallback": "Emby.png",
        "node": False,
    },
    {
        "key": "streaming",
        "label": "流媒体",
        "pattern": r"(流媒体|流媒體|国际媒体|國際媒體|海外媒体|海外媒體|Streaming|Foreign\s*Media)",
        "keywords": ["streaming", "foreignmedia", "foreign_media"],
        "fallback": "Streaming.png",
        "node": False,
    },
    {
        "key": "ai",
        "label": "AI 服务",
        "pattern": r"(OpenAI|ChatGPT|Claude|Gemini|Copilot|人工智能|AI\s*服务|AI\s*服務|\bAI\b)",
        "keywords": ["chatgpt", "openai", "claude", "ai"],
        "fallback": "ChatGPT.png",
        "node": False,
    },
    {
        "key": "telegram",
        "label": "Telegram",
        "pattern": r"(Telegram|电报|電報|纸飞机|紙飛機)",
        "keywords": ["telegram"],
        "fallback": "Telegram.png",
        "node": False,
    },
    {
        "key": "apple",
        "label": "Apple",
        "pattern": r"(Apple|苹果|蘋果|iCloud|App\s*Store)",
        "keywords": ["apple", "icloud"],
        "fallback": "Apple.png",
        "node": False,
    },
    {
        "key": "google",
        "label": "Google",
        "pattern": r"(Google|谷歌|Gmail|YouTube\s*Music)",
        "keywords": ["google", "gmail"],
        "fallback": "Google.png",
        "node": False,
    },
    {
        "key": "microsoft",
        "label": "Microsoft",
        "pattern": r"(Microsoft|微软|微軟|OneDrive|Office\s*365|Outlook)",
        "keywords": ["microsoft", "onedrive"],
        "fallback": "Microsoft.png",
        "node": False,
    },
    {
        "key": "github",
        "label": "GitHub",
        "pattern": r"(GitHub|GitLab|代码托管|代碼託管)",
        "keywords": ["github", "gitlab"],
        "fallback": "GitHub.png",
        "node": False,
    },
    {
        "key": "game",
        "label": "游戏",
        "pattern": r"(游戏|遊戲|Game|Gaming|Steam|PlayStation|Xbox|Nintendo|Epic\s*Games)",
        "keywords": ["game", "steam", "playstation", "xbox", "nintendo"],
        "fallback": "Game.png",
        "node": False,
    },
    {
        "key": "ads",
        "label": "广告拦截",
        "pattern": r"(广告拦截|廣告攔截|广告|廣告|去广告|去廣告|AdBlock|Ad[-\s]?Block|Advertising|Reject|拦截|攔截)",
        "keywords": ["advertising", "adblock", "reject"],
        "fallback": "Advertising.png",
        "node": False,
    },
    {
        "key": "global",
        "label": "全球 / 节点选择",
        "pattern": r"(节点选择|節點選擇|手动选择|手動選擇|全球|国际|國際|代理|Proxy|Select|Global|GLOBAL|出国|出國)",
        "keywords": ["global", "proxy"],
        "fallback": "Global.png",
        "node": False,
    },
    {
        "key": "direct",
        "label": "直连",
        "pattern": r"(直连|直連|直接连接|直接連接|国内|國內|大陆|大陸|Direct|Domestic|Bypass|China\s*Direct)",
        "keywords": ["direct", "domestic", "bypass"],
        "fallback": "Direct.png",
        "node": False,
    },
    {
        "key": "final",
        "label": "漏网之鱼",
        "pattern": r"(漏网之鱼|漏網之魚|兜底|其他|其它|Final|Others?|MATCH|Unknown|未分类|未分類)",
        "keywords": ["final"],
        "fallback": "Final.png",
        "node": False,
    },
]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="proxy-icons-hub 构建脚本：同步上游图标库并生成 gallery / docs / clients / dist 产物。"
    )
    parser.add_argument(
        "--sources",
        default="sources.json",
        help="上游图标库清单 JSON 路径（默认 sources.json）",
    )
    parser.add_argument(
        "--only",
        default="",
        help="仅构建指定 id，逗号分隔，如 orz3,cc63（默认构建全部启用库）",
    )
    parser.add_argument(
        "--out-dir",
        default=".",
        help="产物输出目录（默认当前目录 .，测试时可指向 /tmp/... 隔离输出）",
    )
    parser.add_argument(
        "--zip",
        action="store_true",
        help="额外生成 <out-dir>/dist/icons-<id>.zip 与 <out-dir>/dist/all-icons.zip",
    )
    parser.add_argument(
        "--cache-dir",
        default="",
        help="克隆缓存目录；不传则使用临时目录并在结束时清理。"
        "缓存目录下已存在的 <id> 子目录会被直接复用、不重新克隆",
    )
    parser.add_argument(
        "--keep-cache",
        action="store_true",
        help="保留缓存目录（不传 --cache-dir 时保留自动创建的临时目录）",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="允许超过 30% 上游库失败时仍覆盖全量产物（默认保护性中止）",
    )
    return parser.parse_args(argv)


def load_sources(sources_path):
    """读取 sources.json，兼容顶层数组与 {"sources": [...]} 两种格式。"""
    with open(sources_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        sources = data.get("sources", [])
    elif isinstance(data, list):
        sources = data
    else:
        raise ValueError("sources 文件格式不正确：应为 JSON 数组或 {\"sources\": [...]}")
    if not isinstance(sources, list):
        raise ValueError("sources 字段应为数组")
    for entry in sources:
        for field in ("id", "name", "repo", "branch", "paths", "description"):
            if field not in entry:
                raise ValueError("sources 条目缺少字段 %r：%r" % (field, entry))
        if not isinstance(entry["paths"], list) or not entry["paths"]:
            raise ValueError("sources 条目 %r 的 paths 应为非空数组" % entry.get("id"))
    return sources


def select_sources(sources, only_arg):
    """按 enabled 与 --only 过滤；--only 出现未知 id 时报错退出。"""
    enabled = [s for s in sources if s.get("enabled", True)]
    if not only_arg.strip():
        return enabled
    wanted = [part.strip() for part in only_arg.split(",") if part.strip()]
    known_ids = {s["id"] for s in sources}
    unknown = [w for w in wanted if w not in known_ids]
    if unknown:
        print("ERROR: --only 包含未知 id：%s（已知 id：%s）" % (", ".join(unknown), ", ".join(sorted(known_ids))), file=sys.stderr)
        return None
    selected = [s for s in enabled if s["id"] in wanted]
    disabled = [w for w in wanted if w not in {s["id"] for s in selected}]
    if disabled:
        print("WARNING: 以下 id 在 sources 中被禁用（enabled=false），已跳过：%s" % ", ".join(disabled), file=sys.stderr)
    return selected


def clone_source(source, cache_dir):
    """浅克隆单个上游库到 <cache_dir>/<id>。

    缓存目录下已有非空的 <id> 目录时直接复用（离线复测 / 增量调试用）。
    返回克隆目录 Path；失败时打印 WARNING 并返回 None（不抛异常）。
    """
    target = cache_dir / source["id"]
    if target.is_dir() and any(target.iterdir()):
        print("[cache] 复用已有克隆目录：%s" % target)
        return target
    if target.exists():
        shutil.rmtree(target, ignore_errors=True)
    url = "https://github.com/%s.git" % source["repo"]
    cmd = [
        "git", "clone",
        "--depth", "1",
        "--single-branch",
        "--branch", source["branch"],
        url,
        str(target),
    ]
    print("[clone] %s (%s@%s)" % (source["id"], source["repo"], source["branch"]))
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except OSError as exc:
        print("WARNING: %s 克隆失败（无法执行 git：%s），已跳过该库" % (source["id"], exc), file=sys.stderr)
        return None
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip().splitlines()
        tail = detail[-1] if detail else "git exit code %d" % result.returncode
        print("WARNING: %s 克隆失败（%s），已跳过该库" % (source["id"], tail), file=sys.stderr)
        shutil.rmtree(target, ignore_errors=True)
        return None
    return target


def scan_source(source, clone_dir):
    """扫描声明的 paths 子目录，返回图标记录列表。

    每条记录：{source_id, name(stem), rel_path, category(父目录), abs_path,
    jsdelivr, raw}。rel_path 为相对上游仓库根目录的 POSIX 路径。
    """
    icons = []
    seen = set()
    clone_root = clone_dir.resolve()
    for declared in source["paths"]:
        base = clone_dir / declared
        if not base.is_dir() or base.is_symlink():
            print(
                "WARNING: %s 声明的目录不存在或为软链接，已跳过：%s" % (source["id"], declared),
                file=sys.stderr,
            )
            continue
        for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
            # 忽略隐藏目录，并保证遍历顺序稳定
            dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
            for filename in sorted(filenames):
                if filename.startswith("."):
                    continue
                if Path(filename).suffix.lower() not in IMAGE_EXTENSIONS:
                    continue
                abs_path = Path(dirpath) / filename
                if abs_path.is_symlink():
                    continue
                try:
                    resolved = abs_path.resolve()
                    resolved.relative_to(clone_root)
                except (OSError, ValueError):
                    continue
                rel_path = abs_path.relative_to(clone_dir).as_posix()
                if rel_path in seen:
                    continue
                seen.add(rel_path)
                encoded = urllib.parse.quote(rel_path, safe="/")
                parent = Path(rel_path).parent.as_posix()
                icons.append(
                    {
                        "source_id": source["id"],
                        "name": Path(filename).stem,
                        "rel_path": rel_path,
                        "category": "" if parent == "." else parent,
                        "abs_path": abs_path,
                        "jsdelivr": "https://cdn.jsdelivr.net/gh/%s@%s/%s"
                        % (source["repo"], source["branch"], encoded),
                        "raw": "https://raw.githubusercontent.com/%s/%s/%s"
                        % (source["repo"], source["branch"], encoded),
                    }
                )
    icons.sort(key=lambda icon: icon["rel_path"].lower())
    return icons


def write_json(path, payload, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        if compact:
            json.dump(payload, fh, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def write_gallery(out_dir, built):
    """生成 gallery/<id>.json、<id>-raw.json、all.json、all-raw.json。

    built: [(source, icons), ...]，仅包含成功构建的库。
    all*.json 中图标 name 使用 "<id>/<stem>" 并去重，保证订阅端名称唯一。
    """
    gallery_dir = out_dir / "gallery"
    gallery_dir.mkdir(parents=True, exist_ok=True)
    all_jsdelivr = []
    all_raw = []
    used_names = {}
    for source, icons in built:
        write_json(
            gallery_dir / ("%s.json" % source["id"]),
            {
                "name": source["name"],
                "description": source["description"],
                "icons": [{"name": icon["name"], "url": icon["jsdelivr"]} for icon in icons],
            },
        )
        write_json(
            gallery_dir / ("%s-raw.json" % source["id"]),
            {
                "name": source["name"],
                "description": source["description"],
                "icons": [{"name": icon["name"], "url": icon["raw"]} for icon in icons],
            },
        )
        for icon in icons:
            base_name = "%s/%s" % (source["id"], icon["name"])
            name = base_name
            counter = used_names.get(base_name, 0)
            if counter:
                name = "%s-%d" % (base_name, counter + 1)
            used_names[base_name] = counter + 1
            all_jsdelivr.append({"name": name, "url": icon["jsdelivr"]})
            all_raw.append({"name": name, "url": icon["raw"]})
    write_json(
        gallery_dir / "all.json",
        {
            "name": "proxy-icons-hub (all)",
            "description": "全部上游图标库合集（jsDelivr CDN）",
            "icons": all_jsdelivr,
        },
    )
    write_json(
        gallery_dir / "all-raw.json",
        {
            "name": "proxy-icons-hub (all, raw)",
            "description": "全部上游图标库合集（GitHub Raw）",
            "icons": all_raw,
        },
    )


def write_docs_data(out_dir, built, generated_at):
    """生成 docs/data.json（紧凑格式，供网页画廊读取）。"""
    payload = {
        "generated_at": generated_at,
        "total": sum(len(icons) for _, icons in built),
        "sources": [
            {
                "id": source["id"],
                "name": source["name"],
                "repo": source["repo"],
                "branch": source["branch"],
                "description": source["description"],
                "count": len(icons),
            }
            for source, icons in built
        ],
        "icons": [
            {
                "n": icon["name"],
                "s": icon["source_id"],
                "p": icon["rel_path"],
                "c": icon["category"],
            }
            for _, icons in built
            for icon in icons
        ],
    }
    write_json(out_dir / "docs" / "data.json", payload, compact=True)


def copy_index_html(out_dir, out_dir_arg):
    """--out-dir 不是 "." 时，把仓库现有的 docs/index.html 同步复制到输出目录。"""
    if out_dir_arg == ".":
        return
    candidates = [
        Path(__file__).resolve().parent.parent / "docs" / "index.html",
        Path.cwd() / "docs" / "index.html",
    ]
    for src in candidates:
        if src.is_file():
            dst = out_dir / "docs" / "index.html"
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.resolve() != dst.resolve():
                shutil.copyfile(src, dst)
                print("[docs] 已复制 %s -> %s" % (src, dst))
            return
    print("WARNING: 未找到 docs/index.html，未复制到输出目录", file=sys.stderr)


def keyword_match_score(stem_lower, keyword):
    """图标 stem 与关键词的匹配得分（越小越好），不匹配返回 None。

    0 = 整名相等；1 = 以关键词为首段（keyword_xxx / keyword-xxx）；
    2 = 包含关键词（仅长度 >= 3 的关键词允许，避免短词误伤）。
    """
    if stem_lower == keyword:
        return 0
    if stem_lower.startswith(keyword + "_") or stem_lower.startswith(keyword + "-"):
        return 1
    if len(keyword) >= 3 and keyword in stem_lower:
        return 2
    return None


def find_category_icon(rule, all_icons):
    """为分类规则挑选图标 URL。

    优先从本次已索引图标中匹配真实 URL，排序键：
    (库优先级 qure>orz3>whatsinstash>blackmatrix7>其他,
     是否位于 Color 目录（彩色优先）, 匹配得分, 路径长度, 路径字典序)。
    未匹配到时回落到 Koolson/Qure IconSet/Color 下已核实存在的真实文件。
    返回 {"jsdelivr": ..., "raw": ..., "matched": bool}。
    """
    best = None
    best_key = None
    for icon in all_icons:
        # 归一化分隔符，使 "Hong Kong" / "Hong-Kong" 也能命中 hong_kong 关键词
        stem_lower = icon["name"].lower().replace(" ", "_").replace("-", "_")
        scores = [
            score
            for score in (keyword_match_score(stem_lower, kw) for kw in rule["keywords"])
            if score is not None
        ]
        if not scores:
            continue
        rel_lower = icon["rel_path"].lower()
        color_penalty = 0 if "/color/" in rel_lower or rel_lower.startswith("color/") else 1
        key = (
            SOURCE_PRIORITY.get(icon["source_id"], 4),
            color_penalty,
            min(scores),
            len(icon["rel_path"]),
            rel_lower,
        )
        if best_key is None or key < best_key:
            best_key = key
            best = icon
    if best is not None:
        return {"jsdelivr": best["jsdelivr"], "raw": best["raw"], "matched": True}
    encoded = urllib.parse.quote(
        "%s/%s" % (FALLBACK_DIR, rule["fallback"]), safe="/"
    )
    return {
        "jsdelivr": "https://cdn.jsdelivr.net/gh/%s@%s/%s" % (FALLBACK_REPO, FALLBACK_BRANCH, encoded),
        "raw": "https://raw.githubusercontent.com/%s/%s/%s" % (FALLBACK_REPO, FALLBACK_BRANCH, encoded),
        "matched": False,
    }


def resolve_category_icons(all_icons):
    """为全部 CATEGORY_RULES 解析图标，返回带 icon 字段的规则副本列表。"""
    resolved = []
    for rule in CATEGORY_RULES:
        entry = dict(rule)
        entry["icon"] = find_category_icon(rule, all_icons)
        resolved.append(entry)
    return resolved


def render_clash_override(resolved_rules, generated_at):
    rules_js = json.dumps(
        [
            {
                "key": rule["key"],
                "label": rule["label"],
                "pattern": rule["pattern"],
                "icon": rule["icon"]["jsdelivr"],
            }
            for rule in resolved_rules
        ],
        ensure_ascii=False,
        indent=2,
    )
    return """// proxy-icons-hub · Mihomo / Clash Verge Rev / FlClash 全局覆写脚本
// 生成时间：%(generated_at)s（由 scripts/build.py 动态生成，请勿手改）
//
// 用法：
//   - Clash Verge Rev：订阅右键 -> 编辑覆写脚本（或全局扩展脚本），粘贴本文件全部内容。
//   - FlClash：配置 -> 覆写脚本中粘贴本文件全部内容。
//   - Mihomo Party / 其他支持 function main(config) 覆写的客户端同理。
//
// 行为：按策略组名称中的中英文关键词（地区 / 流媒体 / AI / 游戏 / 广告拦截 /
// 直连 / 漏网之鱼等）为 config["proxy-groups"] 中每个命中的策略组设置 icon
// （覆盖已有 icon；未命中的策略组保持原样）。图标 URL 来自上游图标库的
// jsDelivr CDN 直链。规则按顺序首个命中生效，地区规则优先于服务规则。

const ICON_RULES = %(rules_js)s;

function main(config) {
  if (!config || typeof config !== "object") {
    return config;
  }
  const groups = config["proxy-groups"];
  if (!Array.isArray(groups)) {
    return config;
  }
  const compiled = ICON_RULES.map(function (rule) {
    return { label: rule.label, icon: rule.icon, regex: new RegExp(rule.pattern, "i") };
  });
  groups.forEach(function (group) {
    if (!group || typeof group.name !== "string") {
      return;
    }
    for (let i = 0; i < compiled.length; i++) {
      if (compiled[i].regex.test(group.name)) {
        group.icon = compiled[i].icon;
        break;
      }
    }
  });
  return config;
}
""" % {"generated_at": generated_at, "rules_js": rules_js}


def render_substore_operator(resolved_rules, generated_at):
    node_rules = [rule for rule in resolved_rules if rule.get("node")]
    rules_js = json.dumps(
        [
            {
                "key": rule["key"],
                "label": rule["label"],
                "pattern": rule["pattern"],
                "icon": rule["icon"]["jsdelivr"],
            }
            for rule in node_rules
        ],
        ensure_ascii=False,
        indent=2,
    )
    return """// proxy-icons-hub · Sub-Store 脚本操作符
// 生成时间：%(generated_at)s（由 scripts/build.py 动态生成，请勿手改）
//
// 用法：在 Sub-Store 的订阅 / 组合订阅中添加「脚本操作」操作符，
// 粘贴本文件全部内容（或填入本文件在你仓库中的 Raw / jsDelivr 链接）。
//
// 行为：按节点名称中的地区关键词（中英文：香港 / 台湾 / 新加坡 / 日本 /
// 美国 / 韩国 / 英国 / 德国 / 法国 / 俄罗斯 / 澳大利亚 / 加拿大 / 印度 /
// 土耳其 / 阿联酋等）为节点补齐 icon 字段；默认保留节点已有 icon，
// 传入参数 overwrite=true（$arguments.overwrite）时强制覆盖已有 icon。
// 未命中任何地区规则的节点保持原样。图标 URL 为上游图标库的 jsDelivr 直链。

const ICON_RULES = %(rules_js)s;

function operator(proxies, targetPlatform, context) {
  if (!Array.isArray(proxies)) {
    return proxies;
  }
  const args = typeof $arguments !== "undefined" && $arguments ? $arguments : {};
  const overwrite =
    args.overwrite === true || args.overwrite === "true" || args.overwrite === 1;
  const compiled = ICON_RULES.map(function (rule) {
    return { label: rule.label, icon: rule.icon, regex: new RegExp(rule.pattern, "i") };
  });
  proxies.forEach(function (proxy) {
    if (!proxy || typeof proxy.name !== "string") {
      return;
    }
    if (proxy.icon && !overwrite) {
      return;
    }
    for (let i = 0; i < compiled.length; i++) {
      if (compiled[i].regex.test(proxy.name)) {
        proxy.icon = compiled[i].icon;
        break;
      }
    }
  });
  return proxies;
}
""" % {"generated_at": generated_at, "rules_js": rules_js}


def write_clients(out_dir, built, generated_at):
    """生成 clients/ 三件套：clash-override.js、substore-icons.js、surge-icon-map.json。"""
    all_icons = [icon for _, icons in built for icon in icons]
    resolved = resolve_category_icons(all_icons)
    clients_dir = out_dir / "clients"
    clients_dir.mkdir(parents=True, exist_ok=True)
    (clients_dir / "clash-override.js").write_text(
        render_clash_override(resolved, generated_at), encoding="utf-8"
    )
    (clients_dir / "substore-icons.js").write_text(
        render_substore_operator(resolved, generated_at), encoding="utf-8"
    )
    write_json(
        clients_dir / "surge-icon-map.json",
        {
            "name": "proxy-icons-hub surge icon map",
            "description": "常见策略组与服务的图标 URL 映射（Surge / Shadowrocket / Sing-box 可直接取用 jsdelivr 或 raw 字段）",
            "generated_at": generated_at,
            "icons": {
                rule["key"]: {
                    "label": rule["label"],
                    "pattern": rule["pattern"],
                    "jsdelivr": rule["icon"]["jsdelivr"],
                    "raw": rule["icon"]["raw"],
                }
                for rule in resolved
            },
        },
    )
    matched = sum(1 for rule in resolved if rule["icon"]["matched"])
    print(
        "[clients] 分类图标 %d/%d 命中本次已索引图标，其余回落 Koolson/Qure IconSet/Color"
        % (matched, len(resolved))
    )


def render_credits(sources_list):
    lines = [
        "# Upstream Sources & Credits",
        "",
        "All icon assets remain the copyright of their respective upstream repositories and authors.",
        "This archive is auto-aggregated for personal proxy client use only.",
        "",
    ]
    for source in sources_list:
        lines.append("- **%s** (`%s`): https://github.com/%s (branch `%s`)" % (
            source["name"], source["id"], source["repo"], source["branch"]
        ))
    lines.append("")
    return "\n".join(lines)


def write_zips(out_dir, built):
    """生成 dist/icons-<id>.zip 与 dist/all-icons.zip（ZIP_DEFLATED）。

    ZIP 内部路径统一为 <id>/<rel_path>，避免不同上游库同名文件互相覆盖。
    """
    dist_dir = out_dir / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    for source, icons in built:
        zip_path = dist_dir / ("icons-%s.zip" % source["id"])
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("SOURCES_AND_CREDITS.md", render_credits([source]))
            for icon in icons:
                zf.write(icon["abs_path"], "%s/%s" % (source["id"], icon["rel_path"]))
        print("[zip] %s（%d 个文件）" % (zip_path, len(icons)))
    all_zip_path = dist_dir / "all-icons.zip"
    total = 0
    with zipfile.ZipFile(all_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("SOURCES_AND_CREDITS.md", render_credits([s for s, _ in built]))
        for source, icons in built:
            for icon in icons:
                zf.write(icon["abs_path"], "%s/%s" % (source["id"], icon["rel_path"]))
                total += 1
    print("[zip] %s（%d 个文件）" % (all_zip_path, total))


def main(argv=None):
    args = parse_args(argv)
    started = datetime.datetime.now(datetime.timezone.utc)
    generated_at = started.strftime("%Y-%m-%dT%H:%M:%SZ")

    try:
        sources = load_sources(args.sources)
    except (OSError, ValueError) as exc:
        print("ERROR: 读取 sources 失败：%s" % exc, file=sys.stderr)
        return 2
    selected = select_sources(sources, args.only)
    if selected is None:
        return 2
    if not selected:
        print("ERROR: 没有可构建的源库（检查 enabled 与 --only）", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.cache_dir:
        cache_dir = Path(args.cache_dir)
        cache_dir.mkdir(parents=True, exist_ok=True)
        temp_cache = None
    else:
        temp_cache = tempfile.mkdtemp(prefix="proxy-icons-hub-cache-")
        cache_dir = Path(temp_cache)

    built = []
    failed = []
    try:
        for source in selected:
            clone_dir = clone_source(source, cache_dir)
            if clone_dir is None:
                failed.append(source["id"])
                continue
            icons = scan_source(source, clone_dir)
            if not icons:
                print(
                    "WARNING: %s 未扫描到任何图片（检查 paths 声明：%s）"
                    % (source["id"], ", ".join(source["paths"])),
                    file=sys.stderr,
                )
            print("[scan] %-16s %6d 个图标" % (source["id"], len(icons)))
            built.append((source, icons))

        if not built:
            print(
                "ERROR: 全部 %d 个选中源库均拉取失败（%s），构建中止"
                % (len(selected), ", ".join(failed)),
                file=sys.stderr,
            )
            return 1

        if failed and not args.allow_partial and (len(failed) / len(selected)) > 0.30:
            print(
                "ERROR: %d/%d 个上游源库拉取失败（%s），超过 30%% 保护阈值，中止覆盖全量产物（如需强行覆盖请传 --allow-partial）"
                % (len(failed), len(selected), ", ".join(failed)),
                file=sys.stderr,
            )
            return 1

        write_gallery(out_dir, built)
        write_docs_data(out_dir, built, generated_at)
        copy_index_html(out_dir, args.out_dir)
        write_clients(out_dir, built, generated_at)
        if args.zip:
            write_zips(out_dir, built)
    finally:
        if temp_cache is not None:
            if args.keep_cache:
                print("[cache] 已保留临时缓存目录：%s" % temp_cache)
            else:
                shutil.rmtree(temp_cache, ignore_errors=True)
        elif args.cache_dir and not args.keep_cache:
            # 显式传入的 --cache-dir 默认保留（便于复用与离线复测），仅提示位置。
            print("[cache] 克隆缓存保留在：%s（如需刷新请删除对应子目录后重跑）" % cache_dir)

    total_icons = sum(len(icons) for _, icons in built)
    elapsed = (datetime.datetime.now(datetime.timezone.utc) - started).total_seconds()
    print("-" * 60)
    print("构建完成：%d/%d 个源库成功，共 %d 个图标，耗时 %.1f 秒" % (len(built), len(selected), total_icons, elapsed))
    for source, icons in built:
        print("  %-16s %6d  %s@%s" % (source["id"], len(icons), source["repo"], source["branch"]))
    if failed:
        print("  失败跳过：%s" % ", ".join(failed))
    print("产物目录：%s（gallery/、docs/data.json、clients/%s）" % (out_dir, "、dist/" if args.zip else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
