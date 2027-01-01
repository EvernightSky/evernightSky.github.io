# 夜航观测手记 · EvernightSky

长夜临空（EvernightSky）的个人站。[公开地址](https://evernightsky.github.io/) · [仓库](https://github.com/EvernightSky/evernightSky.github.io)。

**当前为 2027-01-01 改版**：首页是「夜航观测台 / The Night Log」。桌面摊开三栏：左栏是谁与通往各处的索引，中栏两篇夜航手记，右栏能直接下载的观测档案；窄屏变成带固定分区标签的单栏。视觉语言来自上海的高二夜空：深墨蓝、暖星白、暮光橙，宋体大标题、等宽读数、星图与天光配色。空间结构参考 [incimathcal.github.io](https://incimathcal.github.io/)；借鉴与放弃的部分记在 [INSPIRATION.md](INSPIRATION.md)，没有取用其源码、内容或图像。

> 本次 2027-01-01 改版修好了 `/#work` 深链并保留 `/#download` 兼容别名；联系只走公开的 GitHub 途径；首页每个下载按钮下直接列出完整 SHA-256；增加年度回退、星图提示与三条「计划中」的写作题目。最终验收和线上复核见 [QA_REPORT.md](QA_REPORT.md)。

## 页面与内容

| 路径 | 内容 |
| --- | --- |
| `/` | 三栏首页：左「观测者」身份、索引、GitHub `rel="me"` 链接与上海此刻；中「夜航手记」两张阅读卡与写作计划；右「观测档案」CHUNITHM B30 主卡、两平台下载按钮及各自完整的 SHA-256 |
| `/downloads/chunithm-b30/` | **中二节奏 B30 · 成绩图生成器** 的完整说明、下载、安装步骤、数据来源、模式、校验值与限制 |
| `/notes/why-this-site/` | 《把一页星图，摊成三栏》——这个站为什么变成三栏的制作手记 |
| `/notes/drawing-a-rating/` | 《把一串 Rating，画成一张成绩图》——成绩图排版与实现手记 |
| `/about/` | 本站说明「关于这个站，不写自传」；现在有什么、怎样在 GitHub Issues 联系，以及速写事实卡与 Colophon |
| `/404.html` | 自定义 404：「这颗星还没有被点亮。」 |
| `/feed.xml` · `/sitemap.xml` · `/robots.txt` · `/site.webmanifest` | RSS 2.0（两条手记）、5 个可索引 URL 的 sitemap、crawl 规则、图标清单 |

## 当前发布的两份文件

两个文件都在 [`assets/downloads/`](assets/downloads/)，是用户提供的 CHUNITHM B30 工具原件，未改动内容。

| 版本 | 文件 | 大小 | 要求 | SHA-256 |
| --- | --- | --- | --- | --- |
| Windows | `chunithm-b30-win64.zip` | 48,113,067 B（45.9 MiB） | Windows x64；解压即用，运行 `dist/chunithm-b30/chunithm-b30.exe` | `0d7432e3c381724374bcea4fe9a6964a40ea4520ab0b0769e318af0b0d3dfcfb` |
| Android | `chunithm-b30-android.apk` | 38,423,920 B（36.6 MiB） | Android 7.0+，仅 arm64-v8a；v1.0.0，第三方自签名 APK | `83733dc171c8ab1b33c8390319072abbc526b20cf1a0666d0a5b3540973a3d02` |

- Windows ZIP 内还带 `dist/chunithm-b30-logout/`（清除 Otogame 本地凭证）与包内 README。Android 包名 `com.shlil.chunithmb30`，权限只有 INTERNET。
- 它是第三方非官方工具，不是游戏官方发布。站上首页和下载详情页都显著提示 **Android 版是自签名 APK**，安装可能出现「发布者不明」，请先核对 SHA-256。
- 站上的成绩排版示意为手写 SVG 的原创图，**不是软件截图**。文字按实际内容描述 B30 / B50 / NEXT、2080 像素宽输出、四套主题与数据来源。**不要公开开发签名 keystore 与口令。**

## 目录

```text
evernight-sky/
├── build.py                     # 只用 Python 标准库的静态生成器
├── content/
│   ├── site.json                # 名称、地址、描述、GitHub 与更新日期等全网设置
│   ├── notes/<slug>/            # meta.json + body.html（两篇设计/制作手记）
│   └── downloads/<slug>/        # meta.json + body.html（目前只有 chunithm-b30）
├── templates/                   # base / home / note / download / about / 404
├── assets/
│   ├── css/site.css             # 设计变量、深浅色、基础排版与组件
│   ├── css/nightlog.css         # 三栏观测台、卡片、下载哈希与窄屏 tabs
│   ├── js/site.js               # 主题、上海时钟、Canvas 星点、stage 路由、年度与提示
│   ├── fonts/                   # 6 个自托管 WOFF2 子集 + licenses/
│   ├── downloads/               # 上述 ZIP 与 APK
│   ├── og/                      # 5 张 1200×630 JPEG 分享图
│   └── icons/ · images/grain.png
├── tools/
│   ├── subset_fonts.py          # 按全站实际用字子集化六款字体
│   ├── make_og.py               # 用真实页面样式渲染五张 OG 卡片
│   └── make_brand_assets.py     # 重画 favicon / 应用图标 / 颗粒纹理
├── index.html · about/ · downloads/ · notes/ · 404.html  # 构建产物
├── feed.xml · sitemap.xml · robots.txt · site.webmanifest
├── .nojekyll · .build-manifest.json · .gitignore
└── README.md · INSPIRATION.md · QA_REPORT.md
```

根目录的 HTML、`feed.xml`、`sitemap.xml`、`robots.txt`、`site.webmanifest` 与 `.build-manifest.json` 由 `build.py` 生成，**不要直接手改产物**；改源文件后重建。

## 本地运行

在项目根目录打开终端，启动普通静态服务器即可；不需要 Node、npm 或构建服务：

```powershell
python -m http.server 8000
# 打开 http://localhost:8000/
```

- 不要用 `file://` 双击 `index.html`：字体、相对资源和脚本在真实 HTTP 环境下才是正式表现。
- `python build.py` 只用 Python 标准库（本机用 Python 3.13 验证）；读取 `content/` 与 `templates/`，生成 10 个根级/页面文件并检查静态资源是否齐全。
- 改文案后若新增汉字不在字体子集里，运行 `python tools/subset_fonts.py`。它需要 `fonttools` 与 `brotli`；源字体缓存在 `.cache/fonts-src/`（不提交），缺失时会从 Google Fonts 开源仓库下载，需联网。
- 重新出 OG 图需要 `playwright` 与 `pillow`，会使用本机 Microsoft Edge（也可用 `EDGE_PATH` 指向 Edge，或安装 Playwright Chromium）：

```powershell
python -m pip install fonttools brotli playwright pillow
python tools/subset_fonts.py
python tools/make_og.py            # 无参数：重画全部 5 张
python tools/make_og.py home about # 或只画指定卡片
python build.py
```

`--allow-missing-assets` 只用于调试。`.cache/`、`__pycache__/`、临时截图和 QA 脚本不应提交；`.nojekyll` 与 `.build-manifest.json` 要留在发布树里。

## 上线（GitHub Pages，当前仓库）

这是用户站，不是项目站：仓库 `EvernightSky/evernightSky.github.io` 的默认分支 `main` 根目录就是发布源，GitHub Pages 自动构建；正式地址 **https://evernightsky.github.io/**。`.nojekyll` 必须保留，GitHub Pages 会原样提供这些静态文件。

1. 按上面的流程重建并核对 `content/site.json` 的 `url` 是 `https://evernightsky.github.io`，`base` 是 `""`。
2. 提交并推送到 `main`：`git add -A` → `git commit -m "…"` → `git push origin main`。
3. 仓库 **Settings → Pages → Build and deployment** 保持 **Deploy from a branch**、`main`、`/ (root)`；不需要 Actions 工作流。
4. 等构建完成后打开正式地址与 `https://evernightsky.github.io/404.html` 复核。本次上线的结果见 [QA_REPORT.md](QA_REPORT.md)。

若搬到 `https://<user>.github.io/<repo>/` 的子路径，把 `site.json.base` 改成 `"/repo"` 后重建。若换自定义域名，先把 `site.json.url` 改成新 origin 重建，再到 Pages 配置域名。

## 改文案：从哪里下手

### 1) 全站设置 `content/site.json`

| 字段 | 作用 |
| --- | --- |
| `name`、`latin` | 页头品牌、关于页/JSON-LD 的名称与英文名 |
| `description` | 首页默认 meta description 与 WebSite JSON-LD；首页 OG 描述在 `build.py` 的 `build_home` 单独设置 |
| `url`、`base` | 绝对地址前缀与子路径；改完必须重建，所有 canonical / OG / sitemap / RSS / JSON-LD 跟着变 |
| `github`、`github_handle` | GitHub 个人主页与显示账号；首页左栏、关于页、页脚用 `rel="me"` 指向它，SVG 图标是本站原创的分叉节点图 |
| `contact_url`、`contact_label`、`contact_note` | 关于页和页脚的 GitHub Issues 联系入口与说明。页面不提交内容；访客需 GitHub 账号并在表单中主动提交 |
| `updated`（ISO `YYYY-MM-DD`）、`updated_display` | 关于页更新日期、Colophon 与 sitemap 的 lastmod；页脚 © 不再取此字段 |
| `role`、`location`、`coordinates` | 资料备忘，目前**没有**被构建读取；可见的「上海 · 高二在读」与坐标在模板/`build.py`/`tools/make_og.py` 里写死 |

首页正文在 [`templates/home.html`](templates/home.html)；首页动态块（手记卡、下载卡、星图）由 `build.py` 的 `build_home`、`note_cards`、`download_card`、`chart_svg` 生成。关于页正文与 Colophon 在 [`templates/about.html`](templates/about.html)，404 在 [`templates/404.html`](templates/404.html)。改显示名/定位时全站搜索旧字串并同步 `build.py`、模板、OG 和 `<title>`/JSON-LD；最后重出 OG 与字体。

### 2) 修改一篇夜航手记

每篇是 `content/notes/<slug>/meta.json` + `body.html`。卡片使用 `number`、`category`、`title`、`excerpt`、`date`、`date_iso`、`reading`；详情页另用 `slug`、`deck`、`seo_title`、`seo_description`、`og_image`、`og_label`、`cover`。`body.html` 写语义 HTML。

- `order` 决定首页卡片顺序（升序、同值按 slug）；详情页上下篇按 `date_iso` 倒序。两个 `slug` 不能重名。
- `cover` 目前有 `columns`、`scores`（其他值落回默认星形）；新增样式要在 `build.py` 的 `note_cover_svg` 里加分支。
- 改完先 `python tools/subset_fonts.py`，再 `python tools/make_og.py note-<slug>`，最后 `python build.py`。

### 3) 新增一篇手记

复制 `content/notes/why-this-site/` 为 `content/notes/<新-slug>/`，把目录名同步到 `meta.json` 的 `slug`，写自己的标题、日期与正文；在 `assets/og/` 准备 `note-<新-slug>.jpg`（可让 `python tools/make_og.py note-<新-slug>` 生成）。设置唯一 `order` 与 `number` 后重建。sitemap、RSS、首页手记卡、手记计数和星图 `aria-label` 都会从 `NOTES` 自动更新。

首页中栏的「接下来想写的题目」是 `templates/home.html` 里的静态 `writing-plan` 区，**不会从 meta.json 自动生成**；当前恰有三条，每条都标「计划中」。改题目请改模板、重子集字体并重建，不要写成已经存在的文章。

### 4) 换下载文件 / 改下载说明

把新文件放进 `assets/downloads/`，更新 `content/downloads/chunithm-b30/meta.json` 的 `downloads[].file`、`size`、`format`、`req`、`sha256`（同时可改 `version`、`facts`、`flags`），并改 `body.html` 的使用步骤、来源与限制。首页按钮下的完整哈希由 `download_buttons(..., with_hash=True)` 从 `sha256` 自动写出；详情页也会读同一字段。下载文件在 `REQUIRED_STATIC` 中检查，缺失时 `build.py` 报错。

目前 `build_home` 只把 `DOWNLOADS[0]` 做成主卡，`download_card()` 的示意图、自签名提示与 `build_download_pages` 的 JSON-LD 面向 CHUNITHM B30。**新增第二种工具不是复制目录就自动出现**：要扩展首页卡片循环、示意图函数和对应 JSON-LD/OG。现有文件改版按上一段即可。

### 5) 换图、OG、图标与字体

- **OG 分享图**：5 张在 `assets/og/`（`home.jpg`、`about.jpg`、`download-chunithm-b30.jpg`、`note-why-this-site.jpg`、`note-drawing-a-rating.jpg`），由 `tools/make_og.py` 用站内真实样式渲染 1200×630 JPEG。改标题/摘要/首页星图后运行 `python tools/make_og.py` 全量重出；各条 `og_image` 要指向存在的文件。
- **手记封面 / 星图 / 下载示意 / GitHub 分叉节点 / 404 星图**都是 `build.py` 里手写的 SVG 或 CSS 图形，改函数或变量即可；不是外部位图。
- **图标**由 `tools/make_brand_assets.py` 生成，纹理是 `assets/images/grain.png`。改动后重建检查。
- **字体**：Noto Serif SC（标题）、Noto Sans SC（正文）、Cormorant Garamond Italic（英文显示体）、IBM Plex Mono（坐标/标签）；Google Fonts 开源字体，SIL OFL 1.1，许可在 `assets/fonts/licenses/`。换字体需改 CSS `@font-face`/`--font-*` token 与 `tools/subset_fonts.py` 的来源/输出。

## 仍需本人确认的内容与已知边界

- **联系**：全站没有公开邮箱，也没有邮件链接或表单。首页左栏的 GitHub 主页是 `rel="me"` 的个人身份链接；「去 GitHub 提 Issue」会新开仓库公开的 Issue 表单，提交需要 GitHub 账号。功能上已验证 GitHub 账号、仓库、Issues 与新表单路由可达；站本身不接收或存储消息。
- **关于页**：现在是一页只说明本站的「关于这个站，不写自传」，不再含日常或取名的第一人称自传；没有雇主、客户、奖项、评价或用户量声明。若事实或口吻不合，直接改 `templates/about.html` 后重建。
- **两篇夜航手记**写的是这个站和成绩图工具的设计/制作过程，不是外部客户案例，两篇都是完整成稿；若本人有新的真实经历，可继续新增或替换。
- **下载工具信息**（v1.0.0 / Windows x64 / Android 7.0+ arm64-v8a / 四套主题 / 2080px）来自工具包与其 README，文件真实、第三方非官方。新版本要同步 bytes、SHA-256、步骤与限制；正式版应换开发签名 key。
- **下一批文章**只有三条明确标「计划中」的题目，没有对应的假文章、假链接或空路由。
- 年份：页脚 © 由脚本取访问时当年；禁脚本时是构建年的静态回退。`updated` 仍由作者手动维护。

## 体验、降级与已知取舍

- **三栏**：1440 宽在同一屏高内；每栏独立 `overflow-y:auto`，`window` 不抢滚。≤1040px 固定品牌条与三个 sticky 分区标签，只显示当前分区。`/#notes`、`/#work`、`/#info` 可直达，`/about/` 是独立页面而不是首页分区；旧 `/#download` 归一到「观测档案」；未知 hash 显示观测者且不报错。窄屏带有效 hash 打开会选中标签并把焦点送到分区标题。
- **主题**：默认跟随系统的深/浅色，可点击切换并存 `localStorage.es-theme`。深色是深墨蓝、天光是米纸色，两套都打磨过。
- **焦点**：首焦点「跳过导航」→ Enter 把焦点送入 `main`；星图、索引、卡片、下载按钮、GitHub 链接均可键盘到达；`:focus-visible` 有 2px 焦点环与 4px offset，星图另有内环。
- **减少动效**：`prefers-reduced-motion: reduce` 下 Canvas 只画静态一帧，星图转子 `animation:none`，CSS 动画/平滑滚动归零，内容立即可见。正常模式保留低透明 Canvas 星点与很慢的转子。
- **星图提示**：三颗星是带 `data-chart-hint` 的真链接；悬停或聚焦会把图下说明换成对应去处，离开/失焦恢复默认；不用 `aria-live` 打扰。
- **无 JavaScript**：`html` 不带 `js` class；窄屏三栏按「观测者 → 夜航手记 → 观测档案」顺序全部展开可滚，标签与主题按钮隐藏；内容、下载链接与手记正文仍可读，`/#work` 的可滚动别名存在，`noscript` 说明可见。无脚本时上海时钟是 `--:--`；页脚年是构建年。
- **轻**：无第三方脚本、统计、CDN、远程图片或前端框架。不加载下载文件本身；字体 `font-display: swap`。没有后端、表单提交、登录、评论或追踪。
- **已知限制**：浏览器与读屏器实测限于 Windows Chromium/Edge（Playwright）；Safari/Firefox/iOS/Android 上未完整实测；Lighthouse 用本地服务器而非正式域名复核（线上只做响应与 smoke 复核）；移动端性能分数有运行波动。未对两平台应用做真机安装测试。

## QA 与依据

最终实测见 [QA_REPORT.md](QA_REPORT.md)：最终静态/交互/降级综合套件 **492 通过 / 0 失败**；深/浅色真实像素文本对比度 24 个上下文 **2,684 个文本运行 / 0 个低于 4.5**（最低深色 5.112、浅色 5.071）；axe-core 32 个上下文的违规为 0；Lighthouse 10 次（5 页 × 手机/桌面）的无障碍、最佳实践与 SEO 均为 100，性能手机 99 / 桌面 100，具体明细列在报告。

## 来源与许可

- 设计调研、参考、取舍与三栏方案：[INSPIRATION.md](INSPIRATION.md)。
- 字体许可见 `assets/fonts/licenses/`；字体原稿来自 [Google Fonts](https://github.com/google/fonts)。
- 星图、四芒星、手记封面、成绩排版示意、GitHub 分叉节点标记、favicon 与颗粒纹理均为本站代码生成的原创图形；没有图库、游戏截图或别人的插画。
- CHUNITHM、中二节奏及曲目相关名称/成绩属于 SEGA 与各自权利人。这个下载工具是非官方第三方作品，仅用于整理、分享使用者自己的成绩。
