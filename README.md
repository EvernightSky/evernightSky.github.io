# 夜航观测手记 · EvernightSky

长夜临空（EvernightSky）的个人网站源码：一个上海高二学生的观测记录，放小项目和学校社团里的事。站点把夜空当作一张可以读的图纸：深墨蓝的夜、暖星白的字、暮光橙的一颗四芒星，标题用衬线大字，内容像手记一样分章节。

- 设计调研、三方向比较和最终概念：[INSPIRATION.md](INSPIRATION.md)
- 实测记录、无障碍说明与已知限制：[QA_REPORT.md](QA_REPORT.md)
- 站点不需要安装依赖就能看；重新生成只需要 Python 标准库。

> **先读这一条：站点已按真实地址部署到 GitHub Pages（2026-12-27），但仍是设计样站。** 公开地址：<https://evernightsky.github.io/>。三个项目和两篇手记是示例，页面上标着「示例」；邮箱 `hello@example.com` 仍是占位；「关于」页的社团、片单、经历也是为展示版式写的示例文字。发布前已把 `content/site.json` 的 `url` 设为 `https://evernightsky.github.io`（用户站，`base` 为 `""`）并重建。请按下面的清单换成你的真实内容。没有编造奖励、客户、评价或业绩。

## 本地查看

在项目根目录（本文件所在目录）运行：

```bash
python -m http.server 8000
```

打开 <http://localhost:8000/>。请用本地服务器，不要直接双击 HTML 文件：站的链接与字体按站点根路径和子路径（`base`）工作。Windows 如果没有 `python` 命令，可试 `py -m http.server 8000`。

改完内容后重新生成：

```bash
python build.py
```

脚本只用 Python 标准库（本次在 Python 3.13 下运行），会重写根目录的 HTML、`sitemap.xml`、`feed.xml`、`robots.txt`、`site.webmanifest`；`assets/`、`content/`、`templates/` 是源文件，不要弄混。根目录的页面（如 `index.html`、`about/index.html`）是生成物，不要手改，否则下次构建会覆盖。`.build-manifest.json` 记录生成的文件，重建时会删掉已不存在的旧页面；`.nojekyll` 用于 GitHub Pages。

## 目录：源文件在哪里

```text
evernight-sky/
├─ content/
│  ├─ site.json                 名字、简介、域名、邮箱、更新日期等全站信息
│  ├─ works/<slug>/             meta.json + body.html + specimen.html（项目）
│  └─ notes/<slug>/             meta.json + body.html（手记）
├─ templates/                   base / home / work / note / about / 404
├─ assets/
│  ├─ css/site.css              设计变量、组件、响应式、降级样式
│  ├─ js/site.js                主题、上海时钟、星点、滚动显现、25 分钟计时器
│  ├─ fonts/                    6 个自托管 woff2 子集 + licenses/（OFL）
│  ├─ icons/                    favicon.svg、PNG 图标、apple-touch-icon、manifest 图标
│  ├─ images/grain.png          128×128 本地颗粒纹理
│  └─ og/                       7 张 1200×630 分享图（JPG）
├─ tools/
│  ├─ subset_fonts.py           重新取源、子集化六款字体
│  ├─ make_og.py                用真实字体与配色重画 Open Graph 卡
│  └─ make_brand_assets.py      重画图标与颗粒纹理
├─ build.py                     唯一构建入口
├─ INSPIRATION.md / QA_REPORT.md / README.md
├─ index.html、about/、work/、notes/、404.html   生成物
├─ sitemap.xml、feed.xml、robots.txt、site.webmanifest   生成物
└─ .build-manifest.json、.nojekyll、.gitignore
```

`.preview/`、`.cache/` 只会在重跑 QA / 字体 / OG 工具时产生，已写进 `.gitignore`，不随站发布；交付包中已清理。

## 上线前必须替换 / 确认的占位

| 项 | 在哪里 | 现在是什么 | 要做什么 |
|---|---|---|---|
| 站点地址 | `content/site.json` → `url` | `https://evernightsky.github.io`（已设置） | 本次部署已用该 origin；若换域名/账号，改成新的 origin（协议 + 域名，**不要**带 `/repo` 或尾斜杠）并重建 |
| 子路径 | `content/site.json` → `base` | `""` | 项目型 GitHub Pages 用 `"/仓库名"`；用户站或独立域名用 `""` |
| 公开邮箱 | `content/site.json` → `email`、`email_note` | `hello@example.com`、`示例邮箱 · 发布前请替换` | 填真实邮箱和一句说明；页脚和关于页都会读它。没有公开邮箱就不要留假地址 |
| 五条示例内容 | `content/works/` 三条、`content/notes/` 两篇 | 均 `"sample": true` | 改成自己的项目/记录；核实后把对应项改为 `"sample": false`，示例标签和横幅会自动去掉 |
| 首页的样站声明 | `templates/home.html` 的「编者便签」 | 「这是一版带示例内容的样站……」 | 全部换完后删掉或改写这段 |
| 关于页示例 | `templates/about.html` | 社团、片单、经历为示例；有「占位说明」`note-box` | 按真实情况改写；删除占位说明，补 / 删照片与链接 |
| 更新日期 | `content/site.json` → `updated`、`updated_display` | `2026-12-26`、`2026.12.26` | 用实际改版日期；`sitemap` 的 lastmod 与页面日期会跟着变 |
| 昵称/定位变了 | `templates/`、`build.py` 的 JSON-LD 文字、`tools/make_og.py`（品牌条、页脚、`home_html()`、`about_html()` 与圆章） | 页面多处及 OG 卡上写死/烘焙了「长夜临空 / 上海 · 高二在读」等字 | 同时改这些固定字并重跑 `python tools/make_og.py`（全量）；重画后检查文字是否溢出 |
| 站内绝对链接 | `build.py` 的 `abs_url()` / `href()` | 用 `url + base` 拼接 | 不用逐个改；前提是 `url` 只写 origin，`base` 只写子路径 |

资料里没有给的社交账号、照片、学校名、具体日期，目前就没有写。不要把示例文字原样当真；`content/` 里各 `meta.json` 的 `sample_note` 也有「示例」说明，换成真实内容时一起改。

## 上线路径：GitHub Pages（当前状态：已部署）

截至 2026-12-27，本目录已推送到 `https://github.com/EvernightSky/evernightSky.github.io` 的 `main` 分支（用户站仓库），站点地址为 <https://evernightsky.github.io/>；`content/site.json` 的 `url` 已设为该 origin、`base` 为 `""`。GitHub Pages 发布仓库根目录里的生成文件。以后改完内容执行 `python build.py`，再把已生成的文件 commit / push 到 `main` 即可。以下是首次建立或换账号时的通用步骤，本仓库不需要重做。

1. 按上面的清单改 `content/site.json` 和真实内容，再到项目根运行 `python build.py`，按「本地查看」过一遍。
2. 在 GitHub 新建仓库（公开仓库免费 Pages 即可），把本目录作为一个普通 Git 仓库推上去。`.gitignore` 已排除 `.preview/`、`.cache/`、Python 缓存；`.build-manifest.json` 和 `.nojekyll` 要保留。
3. 仓库的 **Settings → Pages → Build and deployment**，Source 选 **Deploy from a branch**，Branch 选 `main`、目录选 `/(root)`，保存。无需 Actions 或 Node 构建；根目录已有生成好的 HTML。
4. 等 GitHub 给出访问地址，再核对 `url`、`base` 是否与之一致，然后 `python build.py` 并推送更新。

三种常见发布位置的设置：

| 发布位置 | `site.json` → `url` | `site.json` → `base` |
|---|---|---|
| 用户/组织站 `https://<用户名>.github.io` | `https://<用户名>.github.io` | `""` |
| 项目站 `https://<用户名>.github.io/<repo>` | `https://<用户名>.github.io` | `"/<repo>"` |
| 自己的域名（含已绑定的 GitHub Pages 自定义域） | `https://你的域名` | `""` |

自定义域还需要按 GitHub 的说明配置 DNS 与 `CNAME` 文件（这不是静态站内部链接所必需；不配就用上面默认的 `github.io` 地址）。任何能托管静态文件的服务也可以直接用仓库根目录发布：上传根目录除 `.preview/`、`.cache/` 之外的文件，无需构建命令；保留 `404.html` 才能正确显示自定义的 404 页。

这里没有后端、数据库、留言表单或第三方 API；联系只有一条 `mailto:` 链接，点击后由你本地的邮件客户端接手。站内没有第三方字体/CDN、统计或追踪脚本。

## 日常改文字

### 全站信息

`content/site.json` 的字段：`name`、`latin`、`role`、`description`、`url`、`base`、`email`、`email_note`、`updated`、`updated_display`、`location`、`coordinates`。构建实际读取的是 `name`（页头、JSON-LD）、`latin`（JSON-LD/社交标题）、`description`、`url`、`base`、`email`、`email_note`、`updated`、`updated_display`；`role`、`location`、`coordinates` 目前是资料备忘，页面上对应的中文仍写在模板/OG 脚本里，改定位时请按下面的「固定文案」一同改，别只改 JSON。

### 首页与关于页的固定文案

- `templates/home.html`：首屏标题、`此刻 / NOW` 的介绍、「关于这个站」的短说明、各节标题和「编者便签」。内容区的数量由构建脚本填。
- `templates/about.html`：四个章节（先认识一下、名字故事、这里会有什么、想聊点什么）、右侧速写卡、联系卡与 colophon。联系邮箱来自 `site.json`。
- `build.py` 的 `build_home()`、`build_about()`、`build_work_pages()`、`build_note_pages()` 里有各页 `<title>` 与 `meta description` 的固定中文；改页面名称时顺手改这里。条目的 SEO 标题/描述优先读对应 `meta.json` 的 `seo_title`、`seo_description`。
- 页面骨架、导航、页脚与 `<head>` 在 `templates/base.html`。这些模板是无逻辑的 `{{token}}` 占位替换；未替换的占位会被构建拒绝。

模板和正文用普通 HTML，重新构建即可。已有样式类可直接复用：`lead`（导语段）、`pullquote`（摘句块）、`note-box`（便签）、`prose-list`（列表）、`chapter`（章节）、`schedule-list`（带日期的清单）；不确定时对照已有正文。

### 改 / 加一个项目

一个项目是 `content/works/<slug>/` 三个文件：

- `meta.json`：`slug`（=目录名=URL 段，用小写英文与连字符）、`order`、`number`、`title`、`subtitle`、`kicker`、`year`、`date_label`、`status`、`role`、`tools`、`reading`、`sample`、`deck`、`card_desc`、`card_meta`、`plate`、`seo_title`、`seo_description`、`og_image`、`og_label`、`facts`、`sample_note`、`visual_caption` 等。
- `body.html`：正文（为什么做、我的角色、做法、结果、卡住的地方）。
- `specimen.html`：标题下的原创界面草图/图版。`plate` 可用 `board`、`wave`、`orbit`；新的视觉可直接换成自己的 `<img>` 或内联 SVG。

步骤：复制一份现有项目目录，改成新 slug；逐项改 `meta.json`；写正文和图版；把 `og_image` 设为 `assets/og/work-<新slug>.jpg`；运行 `python tools/make_og.py work-<新slug>` 出新分享图，再 `python build.py`。`sample` 为 `true` 时页面、首页列表与 OG 卡会出现「示例」标记；改为 `false` 后自动移除（若 OG 没有自动消失，清浏览器缓存或检查是否设了 `sample_label`）。新增条目会进入项目导航、上下篇、首页列表和 sitemap。

> 首页星图目前只为**前三个** `order` 最小的项目画了三颗编号星（`build.py` 里 `chart_svg()` 的 `pts` / `label_pos` 固定坐标与标签，三颗星直接链接到各自的 `/work/<slug>/` 详情页；下面列表的行 `id` 是 slug 本身，没有 `work-` 前缀）。第 4 个及以后的项目仍会出现在列表与详情页，但不会自动多出一颗星；想保持星图真实对应，需改 `chart_svg()` 的坐标、标签、`works[:3]` 截取和星图标题里的「3 STARS」。不想动 SVG 时就维持三个精选项目。

### 改 / 加一篇手记

一篇手记是 `content/notes/<slug>/`：`meta.json`（`slug`、`order`、`number`、`title`、`category`、`date`、`date_iso`、`reading`、`sample`、`excerpt`、`deck`、`seo_title`、`seo_description`、`og_image`、`og_label`、`sample_note`）与 `body.html`。复制一篇现有手记改值，写正文；`og_image` 用 `assets/og/note-<新slug>.jpg`，运行 `python tools/make_og.py note-<新slug>`，再 `python build.py`。它会自动进入首页「夜航手记」、上下篇、RSS（`feed.xml`）与 sitemap。`sample: false` 同上会去掉示例标记。

### 换图与图片规格

当前版面没有用图库照片：星图、星点、四芒星、界面草图都是原创 SVG/CSS/Canvas；唯一位图纹理是 `assets/images/grain.png`。

- **项目图版**：把本地压缩过的图放到 `assets/images/`（推荐 WebP；宽度按容器准备 1200 左右够用，写明原始 `width` / `height` 防抖动）。在 `specimen.html` 里使用 `<img src="{{base}}/assets/images/example.webp" alt="画面内容说明" width="1200" height="750" loading="lazy" decoding="async">`。现有全局样式已给 `img { display:block; max-width:100% }`；需要细调时在 `assets/css/site.css` 加具体类。同步改 `meta.json` 的 `visual_caption`（图注）与 `alt`（alt 写画面表达什么，不要只写「图片」）。
- **分享图 OG**：`assets/og/*.jpg` 固定 1200×630。小改文字可运行 `python tools/make_og.py`（或只传 `home`、`about`、`work-<slug>`、`note-<slug>`）。它用本机 Edge/Chromium 截图：需要 `pip install playwright pillow`，可设 `EDGE_PATH` 指向浏览器可执行文件；找不到会退回已安装的 Playwright Chromium。脚本生成到 `assets/og/`，临时文件在 `.cache/og-raw/`。换图后重新构建。
- **图标 / 纹理**：`python tools/make_brand_assets.py` 会重新生成 `assets/icons/` 下的 SVG 与 PNG 图标、`favicon.svg` 和颗粒纹理。改配色（`assets/css/site.css` 顶部的变量）时要同时考虑 OG 卡和图标里的颜色。

### 改了字之后：字体子集

站内只带 6 个按当前文案裁过的 woff2（中文宋体 600、黑体 400/600、Cormorant Garamond 斜体、IBM Plex Mono 400/500），所以首次打开不需要下载 40MB 的完整字体。如果加了当前子集里没有的字，浏览时会退回系统字体，不报错但样式会有细微差别。

改完文案后建议先重裁字体、再构建：

```bash
pip install fonttools brotli
python tools/subset_fonts.py
python build.py
```

脚本会扫描 `content/`、`templates/`、`assets/css/`、`assets/js/`、`tools/` 和 `build.py` 用到的字符。第一次运行会把 OFL 源字体下载到 `.cache/fonts-src/`（约 50MB），之后复用缓存；它不会把整包字体放进站里。字体授权在 `assets/fonts/licenses/`。如果只是改英文标点/微调，也可以跳过重裁，但要对新汉字负责。

## 工具与环境

| 目的 | 命令 | 额外需要 |
|---|---|---|
| 本地预览 | `python -m http.server 8000` | Python 3 |
| 重建全站 | `python build.py` | Python 3 标准库 |
| 重裁字体 | `python tools/subset_fonts.py` | `fonttools`、`brotli` |
| 重画 OG 图 | `python tools/make_og.py [名字…]` | `playwright`、`pillow`、Chromium 或 Edge |
| 重画品牌图标/纹理 | `python tools/make_brand_assets.py` | `pillow` |

`python build.py --allow-missing-assets` 可在分享图等静态资产尚未生成时先出 HTML；正式发布前不加这个参数，让构建对缺失资产报错。

## 已知限制（也见 QA 报告）

- 域名、邮箱、所有内容都是示例，且没有真实照片/社交链接——需要你用自己的真实素材替换后才是可发布状态。
- 无后端：没有搜索、评论、留言表单、登录或内容后台；修改靠改文件并重跑 `python build.py`。
- 首页星图只画三颗星，项目多于三个需要手动改 SVG；详见图版是 HTML/SVG，不是可以自由上传的后台。
- JavaScript 关闭时，主题切换、实时上海时钟、滚动显现动画和「一小时」计时器不可用；所有阅读内容、导航、链接、示例插图与图的替代文字仍可读，页面有 `<noscript>` 说明。
- 浏览器检查在 Windows 的 Edge（Chromium）完成，其他现代浏览器未逐个实机验证；Lighthouse CLI 在此环境无法下载，未得到可引用的 Lighthouse 分数。无障碍用 axe-core、逐点对比度像素审计、键盘/降级/主题/计时器自动化代替，详见 [QA_REPORT.md](QA_REPORT.md)。
- 这是没有第三方追踪、分析、广告或外部字体请求的站；上线后若要添加，先重新审视隐私与性能。

## 提交前再确认

- [ ] `content/site.json` 的 `url` / `base` / `email` / `email_note` 已是真实值，并在 `python build.py` 后检查 `sitemap.xml` 与页面 canonical。
- [ ] 五条内容与关于页不再含不是事实的经历；已改的文字不是示例。
- [ ] 已删「这是一版带示例内容的样站」和「占位说明」。
- [ ] 已运行 `python build.py`，在 360 / 768 / 1440 宽度看过网页，Tab 走一遍，检查没有残留「示例」。
- [ ] 上线后打开 `https://evernightsky.github.io/`（换域名则用新地址）、一个详情页、一个不存在的路径（应看到 404）和一个分享链接（看 OG 图）。
