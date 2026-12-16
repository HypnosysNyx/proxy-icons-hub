# proxy-icons-hub

聚合 12 个已实测可达的上游代理图标库，一次构建同时产出：

- **图标集订阅** `gallery/*.json`：Quantumult X / Loon / Stash 直接订阅（jsDelivr 与 GitHub Raw 双链路）；
- **网页画廊** `docs/index.html` + `docs/data.json`：搜索、按来源筛选、复制直链、勾选打包下载；
- **客户端脚本** `clients/`：Clash Verge Rev / Mihomo / FlClash 全局覆写、Sub-Store 脚本操作符、Surge 等的图标映射；
- **离线 ZIP** `dist/*.zip`：全量包与分库包，经 GitHub Release 固定 tag `latest` 发布。

构建脚本 `scripts/build.py` 为纯 Python 3 标准库实现，零第三方依赖；单个上游库拉取失败只会打印 `WARNING` 并跳过，不中断整体构建（全部选中库都失败时才以非 0 状态退出）。

## 特性

- **12 个上游库一处索引**：约 11,000+ 图标统一搜索，来源、路径、分类一目了然；
- **双链路直链**：每个图标同时提供 jsDelivr CDN 与 GitHub Raw 两种 URL，网页端可一键切换；
- **按需打包**：网页勾选任意图标，并发抓取（失败自动切换备选链路重试一次）后打包为 `proxy-icons-selected.zip`；
- **策略组自动配图**：Clash 覆写脚本内置丰富的中英文关键词规则（港澳台新日美韩英德法俄澳加印土阿、自动选择、故障转移、负载均衡、节点选择、Netflix / YouTube / Disney+ / Spotify / TikTok / Bilibili / Emby、OpenAI / ChatGPT / Claude / AI、Telegram / Apple / Google / Microsoft / GitHub、游戏、广告拦截、直连、漏网之鱼等）；
- **节点自动配图**：Sub-Store 脚本操作符按节点名中的地区关键词补齐 `icon`，支持 `overwrite` 参数强制覆盖；
- **自动同步**：GitHub Actions 每周一自动拉取上游、重建索引、提交产物并刷新 Release 的 ZIP；
- **图标 URL 真实可用**：客户端脚本中的图标优先从本次已索引的真实图标中按库优先级（`qure` > `orz3` > `whatsinstash` > `blackmatrix7` > 其他）匹配；`--only` 局部构建未包含对应库时，回落到 Koolson/Qure 仓库 `IconSet/Color/*.png` 的真实路径。

## 已收录的 12 个上游图标库

| ID | 仓库 | 分支 | 扫描目录 | 约略数量 | 说明 |
| --- | --- | --- | --- | ---: | --- |
| `qure` | [Koolson/Qure](https://github.com/Koolson/Qure) | `master` | `IconSet` | ~1354 | Quantumult X 经典策略图标库 (Color/Dark/mini) |
| `orz3` | [Orz-3/mini](https://github.com/Orz-3/mini) | `master` | `Alpha`, `Color` | ~753 | Orz-3 极简策略组图标集 (Alpha/Color) |
| `whatsinstash` | [shindgewongxj/WHATSINStash](https://github.com/shindgewongxj/WHATSINStash) | `main` | `icon`, `iconset` | ~219 | Stash 风格图标与白底/地标集 |
| `quanx-icon-rule` | [lige47/QuanX-icon-rule](https://github.com/lige47/QuanX-icon-rule) | `main` | `icon` | ~1623 | QuanX/Loon/Emby/机场/国旗/国产及代理软件图标 |
| `hand-painted` | [Semporia/Hand-Painted-icon](https://github.com/Semporia/Hand-Painted-icon) | `master` | `Rectangular`, `Rounded_Rectangle`, `Social_Media`, `Accommodation`, `Food-Delivery`, `Fitness`, `Universal`, `Google_Suite` | ~804 | 手绘风格 108px PNG 图标集 |
| `fmz200` | [fmz200/wool_scripts](https://github.com/fmz200/wool_scripts) | `main` | `icons` | ~2343 | Loon/Surge/QuanX 应用、国旗、动漫与机场图标 |
| `cc63` | [cc63/ICON](https://github.com/cc63/ICON) | `main` | `icons`, `Color`, `PNG` | ~110 | 适用于 Sub-Store / Surge 的精简图标库 |
| `erdongchanyo` | [erdongchanyo/icon](https://github.com/erdongchanyo/icon) | `main` | `Policy-Filter`, `taskicon`, `Policy-Country`, `Nav`, `Airport` | ~147 | Quantumult X 任务、策略组、国家与机场图标 |
| `tugepaopao` | [tugepaopao/Image-Storage](https://github.com/tugepaopao/Image-Storage) | `master` | `icon`, `cartoon`, `hand-painted`, `country-flags` | ~330 | 常用应用、卡通与手绘代理图标存储库 |
| `centralmatrix3` | [Centralmatrix3/Scripts](https://github.com/Centralmatrix3/Scripts) | `master` | `Gallery` | ~169 | Surge/Stash/QuanX 黑白与彩色策略图库 |
| `blackmatrix7` | [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script) | `master` | `icon` | ~1986 | blackmatrix7 规则库配套成套图标 (mini/qure/color/dark/task) |
| `toperlock` | [Toperlock/Quantumult](https://github.com/Toperlock/Quantumult) | `main` | `icon` | ~1580 | 二次元/动漫主题策略图标集 (火影/原神/宝可梦/哆啦A梦等) |

数量为收录时实测的约略值，会随上游更新变化。清单维护在 `sources.json`；如需增删库，修改该文件后重新构建即可（`enabled: false` 可临时禁用某个库）。

## 各代理软件接入指南

下文 `<owner>/<repo>` 请替换为你自己的 GitHub 用户名与仓库名；`<branch>` 为你仓库的默认分支（通常是 `main`）。

### 1. 下载全量 / 分库 ZIP

GitHub Actions 会把 ZIP 发布到固定 tag `latest` 的 Release，下载地址格式固定不变：

```text
全量包：https://github.com/<owner>/<repo>/releases/latest/download/all-icons.zip
分库包：https://github.com/<owner>/<repo>/releases/latest/download/icons-<id>.zip
```

例如分库包 `icons-qure.zip`、`icons-orz3.zip`、`icons-blackmatrix7.zip`（`<id>` 见上表）。
ZIP 内部路径为 `<id>/<上游仓库内相对路径>`，解压后不同库的同名文件不会互相覆盖。
网页画廊顶部也有全量与分库 ZIP 的快捷下载入口。

### 2. Quantumult X / Loon / Stash 订阅 gallery 图标集

把下面任一链接填入客户端的图标集 / 图标库订阅处：

```text
全部（jsDelivr）：https://cdn.jsdelivr.net/gh/<owner>/<repo>@<branch>/gallery/all.json
全部（GitHub Raw）：https://raw.githubusercontent.com/<owner>/<repo>/<branch>/gallery/all-raw.json
分库（jsDelivr）：https://cdn.jsdelivr.net/gh/<owner>/<repo>@<branch>/gallery/<id>.json
分库（GitHub Raw）：https://raw.githubusercontent.com/<owner>/<repo>/<branch>/gallery/<id>-raw.json
```

格式为 `{ "name": "...", "description": "...", "icons": [{ "name": "...", "url": "..." }] }`；
`all.json` 中的图标名带 `<id>/` 前缀并已去重。jsDelivr 在国内访问通常更顺畅，Raw 则始终指向最新提交。

### 3. Clash Verge Rev / Mihomo / FlClash 全局覆写

`clients/clash-override.js` 是标准的 `function main(config)` 覆写脚本：

- **Clash Verge Rev**：订阅右键 → 编辑覆写脚本（或在全局扩展脚本中），粘贴该文件全部内容；
- **FlClash**：配置 → 覆写脚本中粘贴全部内容；
- **Mihomo Party** 等支持覆写脚本的客户端同理。

脚本按策略组名称中的中英文关键词为命中的策略组设置 `icon`（覆盖已有图标，未命中的保持原样），
规则顺序为地区 → 自动选择 / 故障转移 / 负载均衡 → 流媒体与服务 → 游戏 / 广告拦截 → 全球 / 直连 / 漏网之鱼，
首个命中生效。脚本链接（便于收藏或在支持远程脚本的客户端中引用）：

```text
https://cdn.jsdelivr.net/gh/<owner>/<repo>@<branch>/clients/clash-override.js
https://raw.githubusercontent.com/<owner>/<repo>/<branch>/clients/clash-override.js
```

### 4. Sub-Store 脚本操作符

在 Sub-Store 的订阅 / 组合订阅中添加「脚本操作」操作符，粘贴 `clients/substore-icons.js` 全部内容，
或填入其 Raw / jsDelivr 链接。脚本按节点名称中的地区关键词（香港、台湾、新加坡、日本、美国、韩国、英国、德国、法国、俄罗斯、澳大利亚、加拿大、印度、土耳其、阿联酋等，含英文与机场代码）为节点补齐 `icon`：

- 默认保留节点已有 `icon`，只给没有图标的节点补齐；
- 传入参数 `overwrite=true`（即 `$arguments.overwrite`）时强制覆盖已有图标。

### 5. Surge / Shadowrocket / Sing-box

`clients/surge-icon-map.json` 是结构化的策略 / 服务图标映射，键为分类标识（如 `hong-kong`、`netflix`、`ai`、`direct`、`final`），
每项含 `label`、`pattern`（匹配策略组名的正则）以及 `jsdelivr` / `raw` 两种图标 URL。
在 Surge / Shadowrocket 的策略组 `icon-url`、Sing-box 的相关图标字段中，直接取对应分类的 URL 即可，例如：

```ini
# Surge 示例（URL 以 surge-icon-map.json 中实际生成值为准）
[Proxy Group]
香港 = select, policy-path=..., icon-url=https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Hong_Kong.png
Netflix = select, ..., icon-url=https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Netflix.png
```

### 6. 网页端按需勾选打包下载

打开 GitHub Pages 上的画廊页（见下方部署教程）：

```text
https://<owner>.github.io/<repo>/
```

可按关键词（图标名 / 路径 / 分类）搜索、按来源库筛选、切换 jsDelivr / GitHub Raw 链路；
点击卡片复制直链，勾选后点「打包下载所选 (N)」即可并发抓取并打包为 `proxy-icons-selected.zip`
（单次网页打包上限 300 个以防浏览器内存溢出，更多请直接下载顶部全量 / 分库 ZIP；单个图标抓取失败会自动切换备选链路重试一次）。
顶部快捷卡提供全量 / 分库 ZIP 下载，以及指向 jsDelivr / GitHub Raw 的订阅与脚本链接一键复制。

## 3 步部署到自己的 GitHub

### 第 1 步：Fork 或推送到自己的仓库

- 直接 Fork 本仓库；或
- 新建空仓库后把本项目文件推送上去：

```bash
git init
git add .
git commit -m "init proxy-icons-hub"
git branch -M main
git remote add origin https://github.com/<owner>/<repo>.git
git push -u origin main
```

### 第 2 步：开启 GitHub Pages（GitHub Actions 模式）

1. 进入仓库 **Settings → Pages**；
2. **Source** 选择 **GitHub Actions**（工作流会在每次同步后自动把 `docs/` 发布到 `https://<owner>.github.io/<repo>/`）。

### 第 3 步：开启 Actions 并首次同步

1. 进入仓库 **Settings → Actions → General**，确认 Actions 已启用，并在 **Workflow permissions** 中选择 **Read and write permissions**。
2. 进入 **Actions** 页，选中 **Sync Icons** 工作流，点 **Run workflow** 手动触发首次构建。
3. 构建完成后，仓库会自动更新 `gallery/`、`docs/data.json`、`clients/`，发布固定 tag `latest` 的全量与分库 ZIP，并同步部署 GitHub Pages 画廊。此后每周一 03:00 UTC（北京时间 11:00）自动同步。

## 本地构建与测试

环境要求：Python 3.9+、`git`（克隆上游库）；可选 `node`（校验生成的 JS 语法）。

```bash
# 完整构建：生成 gallery/、docs/data.json、clients/ 与 dist/*.zip
python3 scripts/build.py --zip

# 只构建指定库（逗号分隔），产物隔离输出到 /tmp 做测试
python3 scripts/build.py --only cc63 --out-dir /tmp/proxy-icons-hub-test --zip

# 只构建两个库并保留克隆缓存（缓存目录下已有的 <id> 目录会被复用、不重新克隆）
python3 scripts/build.py --only orz3,cc63 --cache-dir .cache --keep-cache

# 查看全部参数
python3 scripts/build.py --help
```

参数一览：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `--sources` | `sources.json` | 上游图标库清单路径 |
| `--only` | 全部启用库 | 仅构建指定 id，逗号分隔，如 `orz3,cc63` |
| `--out-dir` | `.` | 产物输出目录；不是 `.` 时会把 `docs/index.html` 一并复制过去 |
| `--zip` | 关 | 生成 `dist/icons-<id>.zip` 与 `dist/all-icons.zip` |
| `--cache-dir` | 临时目录 | 克隆缓存目录；已存在的 `<id>` 子目录直接复用（刷新需手动删除） |
| `--keep-cache` | 关 | 保留缓存目录（不传 `--cache-dir` 时保留自动创建的临时目录） |

产物结构：

```text
gallery/<id>.json        分库图标集（jsDelivr）
gallery/<id>-raw.json    分库图标集（GitHub Raw）
gallery/all.json         全部图标集（jsDelivr，名称带 <id>/ 前缀并去重）
gallery/all-raw.json     全部图标集（GitHub Raw）
docs/data.json           网页画廊紧凑索引
docs/index.html          网页画廊（单文件）
clients/clash-override.js    Mihomo / Clash Verge Rev / FlClash 覆写脚本
clients/substore-icons.js    Sub-Store 脚本操作符
clients/surge-icon-map.json  Surge / Shadowrocket / Sing-box 图标映射
dist/icons-<id>.zip      分库 ZIP（--zip 时）
dist/all-icons.zip       全量 ZIP（--zip 时）
```

本地预览画廊（需 HTTP 服务，直接以 `file://` 打开会拦截 `fetch("./data.json")`）：

```bash
python3 -m http.server 8000
# 浏览器打开 http://localhost:8000/docs/
```

语法自检：

```bash
python3 -m py_compile scripts/build.py
python3 -m json.tool sources.json > /dev/null
node --check clients/clash-override.js
node --check clients/substore-icons.js
python3 -m json.tool clients/surge-icon-map.json > /dev/null
python3 -m json.tool docs/data.json > /dev/null
```

## 说明

- 图标文件本身不提交进 Git 历史：`gallery/` 与 `clients/` 仅存直链索引，离线 ZIP 仅在 GitHub Actions 构建与 Release 中生成，并随包附带 `SOURCES_AND_CREDITS.md` 标明各上游仓库来源。
- 图标版权归各上游仓库作者所有，本项目仅做索引聚合与个人代理客户端自用；使用前请留意各上游仓库的许可与说明。
- 上游库改名、改分支或调整目录时，更新 `sources.json` 后重新构建即可；单个库拉取失败不会拖垮整轮同步，失败原因会以 `WARNING` 形式出现在构建日志中。
