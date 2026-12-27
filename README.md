# 夜航观测手记 · EvernightSky

长夜临空（EvernightSky）的个人站。[公开地址](https://evernightsky.github.io/) · [仓库](https://github.com/EvernightSky/evernightSky.github.io)。

这是 **2026-12-27 的「三栏观测台」版**。首页参考 [incimathcal.github.io](https://incimathcal.github.io/) 的页面骨架：桌面摊开成三栏、每栏各自滚动；窄屏变成带 sticky 分区标签的单栏。视觉仍是自己的「夜航观测手记 / The Night Log」：深墨蓝、暖星白、暮光橙，宋体大标题、等宽读数、星图与天光配色。参考站的三栏结构见 [INSPIRATION.md](INSPIRATION.md)；没有复制它的源码、头像、文字或配色。

> **上线状态与占位说明**：站点已于 2026-12-27 上线到 GitHub Pages（改版提交 e8d974e）。页面的 canonical、OG、sitemap、RSS 与 robots 已按正式地址 `https://evernightsky.github.io` 构建。观测档案中的 CHUNITHM B30 是真实可下载的软件；两篇夜航手记及关于页的经历、日常与取名叙述仍是示例；联系邮箱 `hello@example.com` 仍是占位，**不能用来真正联系**。详见文末「仍需替换」。

## 页面与内容

| 路径 | 内容 |
| --- | --- |
| `/` | 三栏首页：左「观测者」身份、导航、上海此刻；中「夜航手记」两张阅读卡；右「观测档案」下载卡 |
| `/downloads/chunithm-b30/` | **中二节奏 B30 · 成绩图生成器** 的完整说明、两平台下载、安装步骤、数据来源、模式、校验值与限制 |
| `/notes/why-this-site/` | 示例手记：《把一页星图，摊成三栏》——这次改版的设计笔记 |
| `/notes/drawing-a-rating/` | 示例手记：《把一串 Rating，画成一张成绩图》——这个工具的排版笔记 |
| `/about/` | 关于我，和这个站；名字由来、做什么、联系方式（占位）；Colophon |
| `/404.html` | GitHub Pages 的 404 页；「这颗星还没有被点亮。」 |
| `/feed.xml` · `/sitemap.xml` · `/robots.txt` · `/site.webmanifest` | RSS 2.0（两条手记）、5 个可索引 URL 的站点地图、crawl 规则、PWA 图标清单 |

第一版的三个示例项目（拾光、晚风放映、一小时）及 `/work/` 下的页面、样张、旧手记素材、相关 OG 图和模板已全部删除。首页和通栏导航没有「项目」入口。

## 当前发布的两份文件

两个文件都放在 [`assets/downloads/`](assets/downloads/) 中，原文件在 workspace 的 `output/chunithm-b30-win64.zip` 与 `output/chunithm-b30-android.apk`（未被改动）。

| 版本 | 文件 | 大小 | 要求 | SHA-256 |
| --- | --- | --- | --- | --- |
| Windows | `chunithm-b30-win64.zip` | 48,113,067 B（45.9 MiB） | Windows x64，免装 Python；PyInstaller onedir，解压后运行 `dist/chunithm-b30/chunithm-b30.exe` | `0d7432e3c381724374bcea4fe9a6964a40ea4520ab0b0769e318af0b0d3dfcfb` |
| Android | `chunithm-b30-android.apk` | 38,423,920 B（36.6 MiB） | Android 7.0+（minSdk 24），仅 arm64-v8a；v1.0.0（versionCode 1），第三方自签名 APK | `83733dc171c8ab1b33c8390319072abbc526b20cf1a0666d0a5b3540973a3d02` |

- Windows ZIP 内另有 `dist/chunithm-b30-logout/chunithm-b30-logout.exe`（清除 Otogame 本地凭证）和包内 README。Android 包的包名是 `com.shlil.chunithmb30`，权限只有 INTERNET；首次启动要初始化几秒。
- 它是第三方非官方工具：只读使用者自己的成绩，成绩图默认保存到 Android 的 `Pictures/ChunithmB30`。站上把它标为「第三方非官方工具」，没有声称游戏官方发布、没有编造用户数或奖项。**不要公开开发签名 keystore 与口令。**
- 首页与详情页的「成绩排版示意」是手写 SVG 的原创排版图，**不是软件截图**，旁注已经说明。页面按实际内容描述 B30 / B50 / NEXT、2080 像素宽输出、四套主题（azure / rose / violet / emerald）与数据来源。

## 目录

```text
evernight-sky/
├── build.py                     # 无第三方依赖的静态生成器（约 1,000 行）
├── content/
│   ├── site.json                # 名称、域名、邮箱、更新日期等全网设置
│   ├── notes/<slug>/            # meta.json + body.html（两篇示例手记）
│   └── downloads/<slug>/        # meta.json + body.html（目前只有 chunithm-b30）
├── templates/                   # base / home / note / download / about / 404
├── assets/
│   ├── css/site.css             # 设计变量、两套配色、基础排版与组件
│   ├── css/nightlog.css         # 三栏观测台、卡片、下载按钮、手机 tabs
│   ├── js/site.js               # 主题、上海时钟、Canvas 星点、三栏/分区标签
│   ├── fonts/                   # 6 个自托管 WOFF2 子集 + licenses/
│   ├── downloads/               # 上述 ZIP 与 APK
│   ├── og/                      # 5 张 1200×630 JPEG 分享图
│   ├── icons/ · images/grain.png
├── tools/
│   ├── subset_fonts.py          # 按全站实际用字重新子集化六款字体
│   ├── make_og.py               # 用真实页面样式渲染五张 OG 卡片
│   └── make_brand_assets.py     # 重画 favicon / 应用图标 / 颗粒纹理
├── index.html · about/ · downloads/ · notes/ · 404.html  # 构建产物
├── feed.xml · sitemap.xml · robots.txt · site.webmanifest
├── .nojekyll · .build-manifest.json · .gitignore
└── README.md · INSPIRATION.md · QA_REPORT.md
```

根目录的 HTML、`feed.xml`、`sitemap.xml`、`robots.txt`、`site.webmanifest` 和 `.build-manifest.json` 由 `build.py` 生成，**不要直接手改产物**；改源文件后重建。

## 本地运行

在项目根目录打开终端，启动一个普通静态服务器即可；不需要 Node、npm 或构建服务：

```powershell
python -m http.server 8000
# 打开 http://localhost:8000/
```

- 不要直接双击 `index.html` 用 `file://` 打开：字体、相对资源和脚本在真实 HTTP 环境下才是正式表现。
- `python build.py` 只用 Python 标准库（本机用 Python 3.13 验证）；它读取 `content/` 与 `templates/`，写回生成文件并检查静态资源是否齐全。
- 改文案后若中文新字不在字体子集里，先运行 `python tools/subset_fonts.py`。它需要 `fonttools` 与 `brotli`；源 TTF 默认缓存在 `.cache/fonts-src/`，缺少时会从 Google Fonts 的开源仓库下载。首次要联网，之后可离线。
- 重新出 OG 图需要 `playwright` 与 `pillow`，并会使用已安装的 Microsoft Edge（也可用 `EDGE_PATH` 指向 Edge，或安装 Playwright Chromium）。具体：

```powershell
python -m pip install fonttools brotli playwright pillow
python tools/subset_fonts.py
python tools/make_og.py            # 无参数：重画全部 5 张
python tools/make_og.py home about # 或只画指定卡片
python build.py
```

`--allow-missing-assets` 可跳过资源齐全检查，只用于调试。`.cache/`、`__pycache__/`、`.evernight-work/` 等临时物不应提交；`.nojekyll` 和 `.build-manifest.json` 要留在发布树里。

## 上线（GitHub Pages，当前仓库）

这是用户站，不是项目站：仓库 `EvernightSky/evernightSky.github.io` 的默认分支 `main` 根目录就是发布源，GitHub Pages 自动构建；发布地址为 **https://evernightsky.github.io/**（主机名小写）。

2026-12-27 已按以上设置推送改版提交 `e8d974e`，并确认 GitHub Pages 构建完成、线上页面可访问。下面步骤保留给以后的更新。

1. 在本项目执行上面的重建流程。
2. 确认 `content/site.json` 的 `url` 是 `https://evernightsky.github.io`，`base` 是 `""`。`url` 只写 origin，不要带仓库路径；只有把站搬到 `https://<user>.github.io/<repo>/` 这种子路径时，才把 `base` 设为 `"/repo"` 并重建。
3. 提交并推送到 `main`：`git add -A` → `git commit -m "…"` → `git push origin main`。仓库的 **Settings → Pages → Build and deployment** 选 **Deploy from a branch**、`main`、`/ (root)`；不需要 Actions 工作流。
4. 等一两分钟，看仓库的 Actions/Pages 状态或打开线上地址。`https://evernightsky.github.io/404.html` 可直接查看 404 页；不存在的地址也应返回该页（GitHub Pages 返回 HTTP 404）。

根目录的 `.nojekyll` 必须保留，它让 Pages 原样提供这些静态文件。若换自定义域名：先把 `site.json.url` 改成新 origin，重建；再在 Pages 里配置域名。如果只在本地看，`python -m http.server 8000` 就够。

## 改文案：从哪里下手

### 1) 全站设置 `content/site.json`

| 字段 | 作用 |
| --- | --- |
| `name`、`latin` | 页头品牌、关于页/JSON-LD 的名称与英文名；`name` 也会传到首页模板 |
| `description` | 首页 meta description、WebSite JSON-LD |
| `url`、`base` | 绝对地址前缀与子路径；改完必须重建，所有 canonical / OG / sitemap / RSS / JSON-LD 跟着变 |
| `email`、`email_note` | 关于页联系卡 `mailto:` 与占位说明 |
| `updated`（ISO `YYYY-MM-DD`）、`updated_display` | 关于页更新日期、Colophon、sitemap 的 lastmod；`updated` 的年份还用于页脚 © |
| `role`、`location`、`coordinates` | 目前只是资料备忘，**没有**被构建读取；可见的「上海 · 高二在读」、坐标等在模板/`build.py`/`tools/make_og.py` 里写死。只改这里不会改到页面 |

首页正文在 [`templates/home.html`](templates/home.html)；首页动态块（项目卡、手记卡、星图）由 `build.py` 的 `build_home`、`note_cards`、`download_card`、`chart_svg` 等生成。关于页正文在 [`templates/about.html`](templates/about.html)，Colophon 也在其中。404 在 [`templates/404.html`](templates/404.html)。

若改显示名/英文名/定位，请全站搜索对应旧字串并同步 `build.py` 的 description、JSON-LD、`tools/make_og.py` 的 OG 品牌字，然后重出 OG。`tools/subset_fonts.py` 会扫描 content、templates、tools、css、js 里用到的字符。

### 2) 修改一篇夜航手记

每篇是 `content/notes/<slug>/meta.json` + `body.html`。主页卡片显示 `number`、`category`、`title`、`excerpt`、`date`、`date_iso`、`reading`；详情页另用 `deck`、`seo_title`、`seo_description`、`og_image`、`og_label`、`sample_note`。`body.html` 可直接写语义 HTML。

- 首页卡片顺序由 `order`（升序、同值按 slug）决定；详情页上下篇按 `date_iso` 倒序。两个 slug 不能重名。
- `cover` 控制卡片左侧的原创小图：`columns`、`scores` 有其他值时落到默认星形。新增的 cover 风格要在 `build.py` 的 `note_cover_svg` 里加分支。
- `sample: true` 会显示「示例手记」标签、详情页顶部说明条与 OG 的示例 pill；`sample:false` 会去掉这些标记。**换成自己的真实内容后才设 false，不要只删标记。**
- 改完先 `python tools/subset_fonts.py`（中文新字），再 `python tools/make_og.py note-<slug>`，最后 `python build.py`。

### 3) 新增一篇手记

复制 `content/notes/why-this-site/` 为 `content/notes/<新-slug>/`，改 `meta.json` 的 `slug` 为目录名，写入自己的标题、日期与正文；在 `assets/og/` 准备 `note-<新-slug>.jpg`（可让 `tools/make_og.py note-<新-slug>` 生成，它使用的是手记标题模板）。设置唯一 `order` 与 `number` 后重建。sitemap 与 RSS 由 `build.py` 自动遍历 `NOTES` 生成；首页会自动列出所有 `NOTES`。

### 4) 换下载文件 / 改下载说明

把新文件放进 `assets/downloads/`，更新 `content/downloads/chunithm-b30/meta.json` 的 `downloads[].file`、`size`、`format`、`req`、`sha256`（也可同步 `version`、`facts`、`flags`），并修改 `body.html` 的使用步骤、来源与已知限制。站上的下载链接由 `download_buttons()` 按 `file` 生成。下载文件及其名称在 `REQUIRED_STATIC` 中检查，文件缺失时 `build.py` 会报错。

目前首页的 `build_home` 只把 `DOWNLOADS[0]` 做成主卡，`download_card()` 的原创示意图、非官方提示与 `build_download_pages` 的 JSON-LD `operatingSystem` 都面向 CHUNITHM B30。**如果新增第二个不同工具，不是复制一个目录就自动出现**：需要扩展首页卡片循环、示意图函数和对应的 JSON-LD/OG 模板。现有下载页改文字/换文件则按上一段即可。

### 5) 换图、OG 与图标

- **OG 分享图**：5 张均在 `assets/og/`（`home.jpg`、`about.jpg`、`download-chunithm-b30.jpg`、`note-why-this-site.jpg`、`note-drawing-a-rating.jpg`），由 `tools/make_og.py` 用站内真实样式渲染 1200×630 JPEG。改标题/摘要/首页星图后可 `python tools/make_og.py` 全量重出；某条目的 `og_image` 要指向存在的文件。
- **手记封面 / 星图 / 下载示意 / 404 星图**：不是位图，是 `build.py` 里的手写 SVG，直接改函数或颜色变量。没有使用外部图片。
- **图标**：`assets/icons/favicon.svg`、`favicon-32.png`、`apple-touch-icon.png`、`icon-192.png`、`icon-512.png` 由 `tools/make_brand_assets.py` 生成；纹理是 `assets/images/grain.png`。改动后重建检查。
- **字体**：Noto Serif SC（标题）、Noto Sans SC（正文）、Cormorant Garamond Italic（英文显示体）、IBM Plex Mono（坐标、标签）；都是 Google Fonts 开源字体，SIL OFL 1.1，许可原文在 `assets/fonts/licenses/`。换字体需改 CSS 的 `@font-face`、`--font-*` token 与 `tools/subset_fonts.py` 的来源/输出。

## 仍需替换或确认的占位内容

| 位置 | 当前内容 | 上线前怎么处理 |
| --- | --- | --- |
| 联系邮箱 | `content/site.json` 的 `email` 是 `hello@example.com`，`email_note` 是「示例邮箱 · 发布前请替换」；关于页会显示成 `mailto:`，它不能收到信 | 换成真正会看的邮箱；对应改 `email_note`（例如「写信请…」或清空）。如果暂时不公开邮箱，请把 `mailto:` 链接也要一起替换/移除 |
| 两篇夜航手记 | `sample:true`，页面/首页/OG 有「示例手记」标记；内容分别讲本次改版与 B30 成绩图排版（基于本站和工具的真实取舍，不是用户案例） | 可保留为示例阅读；如果要作为「我的写作」，按上面流程换成自己真实的文字并把 `sample` 改 false。不要删除示例标记而保留占位文 |
| 关于页第一人称叙述 | `templates/about.html` 的日常、名字故事等是为演示版式写的示例；页内 note-box 已注明；没有获奖/客户/数据 | 按自己的真实说法改；不要抄虚构经历。Colophon 里「更新」日期与文字也要同步 |
| 下载工具信息 | 「v1.0.0 / Windows x64 / Android 7.0+ arm64-v8a / 四套主题 / 2080px 等」来自 workspace 的 `README.md` 与 APK/zip；文件真实，工具第三方非官方 | 若以后改版本/文件，以这个 README 的「换下载文件」节同步 bytes、sha256、步骤与限制；发布正式版应更换开发签名 key |
| 正式域名 | `content/site.json.url` 已设 `https://evernightsky.github.io`，`base` 为空 | 换域名/子路径按「上线」节改完重建；不要改生成 HTML 本身 |
| 年份 | 页脚 © 取 `updated` 的年份，目前 2026 | 每年更新 `updated` 时会自动换；模板自己写死的年份只在 `build.py` 的 footer 生成代码 |

## 体验、降级与已知取舍

- 1440 宽：三栏均在同一屏高内，左栏身份/导航、中栏手记、右栏档案；三栏**各自**有独立滚动条，`window` 不滚。每栏的内容都比它的 `100dvh` 高时在自己的滚动容器里滚。窄于等于 1040px：固定品牌条与三个 sticky 分区标签（观测者 / 夜航手记 / 观测档案），只显示当前分区；URL hash 可直达、前进后退可用。
- 默认跟随系统的深/浅色，可点击太阳/月亮按钮切换；偏好存 `localStorage.es-theme`，清除后重新跟随系统。浅色是「天光」米纸色，深色是「夜间」深墨蓝。配色由 `--bg` 等 CSS 自定义属性控制，深色与浅色各有一处 scope 定义。
- 首焦点 `跳过导航` → Enter 把焦点送到 `main`；星图三个锚点是真链接；键盘可完成主题切换、手机 tabs、页面全部操作。`:focus-visible` 2px 暮光橙 outline + 4px offset；星图另用内环。
- `prefers-reduced-motion: reduce`：Canvas 星点静态、CSS 动画/平滑滚动/转场时间均归零（0.01ms），内容立即显示。
- **无 JavaScript**：三栏在手机上按「观测者 → 夜航手记 → 观测档案」顺序展开，分区标签与主题按钮隐藏，并显示一条 `<noscript>` 说明；所有内容、下载链接和正文目录仍可读。No JS 时上海时刻显示 `--:--` 而不假装是实时时钟。
- 首页没有第三方脚本、统计、字体 CDN 或远程图片。两个本地 CSS、一个本地 JS、6 个字体子集（WOFF2）+ 5 张 OG + 两份二进制。页面在 `prefers-reduced-motion` 和首次载入不依赖滚动事件隐藏正文。
- **没有**把旧「一小时」计时器带进这一版：它属于已删除的旧项目；`site.js` 的 `initTimer` 现在找不到目标会自动退出。没有后端、没有表单、没有评论/登录，不存在「假发送」。
- 已知限制：在 Safari/Firefox 与真实读屏器上未做完整实测；没有做 Lighthouse 分数（本机 Lighthouse CLI 获取失败，见 QA_REPORT）。另：浅色下 `--ink-3` 在渐变底上做过像素对比度补测，具体数字见 QA_REPORT。

## QA 与依据

最终构建的实测结果在 [QA_REPORT.md](QA_REPORT.md)：静态审计 466 项 0 失败；6 页 × 3 视口 × 2 配色 = 36 个浏览器上下文无 console 报错、无横向溢出/破图；axe-core 24 个上下文 0 违规 934 条通过；5004 个文字/背景采样 0 个低于阈值；桌面交互 31/31、手机交互 34/34、键盘 77/77。Lighthouse 没有跑成，不把替代指标冒充分数。

## 来源与许可

- 设计调研、参考、取舍与改写后的三栏方案：[INSPIRATION.md](INSPIRATION.md)。
- 字体许可见 `assets/fonts/licenses/`；字体原稿来自 [Google Fonts](https://github.com/google/fonts)。
- 星图、四芒星、手记封面、成绩排版示意、favicon、颗粒纹理全部是本站用 SVG / Canvas / Pillow 代码生成的原创图形；没有图库、游戏截图或别人的插画。
- CHUNITHM、中二节奏及曲目相关名称/成绩属于 SEGA 与各自权利人。这个下载工具是非官方第三方作品，只用于整理、分享使用者自己的成绩。
