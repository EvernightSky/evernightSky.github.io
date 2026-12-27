# QA 与交付检查 · 夜航观测台版

检查日期：2026-12-27（Asia/Shanghai）。对象：`evernight-sky/` 的三栏首页改版与 CHUNITHM B30 下载页，最终构建（`build.py` 输出 10 个文件，`All required static assets are present.`）。所有下列数字均在**改了关于页占位说明、重新子集化字体并重建之后**完整重跑取得；临时测试脚本与浏览器缓存不随项目交付。上线后经系统代理的部署复核见文末「线上部署复核」。

## 结论一览

| 检查 | 结果 |
| --- | --- |
| 构建与链接/SEO 静态审计 | **466 项，0 失败**，检查到 180 个资源引用和 6 处占位邮箱 `mailto:` |
| 真实浏览器扫描 | **36 个上下文**（6 页 × 360 / 768 / 1440 × 深/浅色）**0 个问题**：0 console error / pageerror / requestfailed，0 可见元素越界，0 破图，0 横向滚动，每页恰好 1 个 `h1`，字体 loaded |
| axe-core 自动化可访问性 | **24 个上下文，0 个 violations，934 条 passes**（axe-core 4.10.3；WCAG 2.0/2.1/2.2 A/AA tags） |
| 文字/背景像素对比度抽审 | **5,004 个文本运行，0 个低于阈值**（360/1440 × 深/浅色；逐屏/逐分区滚动采样） |
| 桌面交互 | **31 / 31 通过**（10.2 s） |
| 手机交互 | **34 / 34 通过**（7.5 s） |
| 键盘走查 | **77 / 77 通过**（24.8 s） |
| 下载文件完整性 | ZIP 48,113,067 B、APK 38,423,920 B，SHA-256 与页面/`meta.json` 一致 |
| Lighthouse | **未跑成，没有分数**（原因见文末；不把上面的替代证据冒充 Lighthouse 结果） |
| 上线后复核 | **已上线** GitHub Pages（改版提交 `e8d974e`）；经系统代理核对 36 个公开文件逐字节一致；线上 Edge smoke **34 / 34** |

以上全部是本次最终构建的实测，而不是估计值。无头 Microsoft Edge（Playwright 驱动，Chromium 内核），本地 Python `ThreadingHTTPServer` 提供站点；`qa_scan` 与 `axe`/对比度测试用 `reduced_motion=reduce` 上下文，交互/键盘测试另外覆盖正常动效。

## 这次改版改了什么

- 首页从「长页作品集」改成 3 栏「观测台」：左栏身份、导航、上海时刻与星图；中栏「夜航手记」两张卡；右栏「观测档案」CHUNITHM B30 主卡与两个下载按钮。桌面三栏各自滚动；≤1040px 变成 sticky 品牌条 + 观测者 / 夜航手记 / 观测档案三个标签，一次显示一个分区。
- 旧版本 **3 个示例项目（shiguang / wanfeng / yixiaoshi）与旧计时器页面**全部删除：`work/`、`content/works/`、旧 `templates/work.html`、旧 note `a-poster-three-meters/`、旧 3 张 work OG 与旧 note OG 等不存在；生成的 HTML/XML 与 `build.py` 里没有旧 slug。保留的「一小时」文案只是手记里的改版反思，不再是可以点的项目。
- 新增 `/downloads/chunithm-b30/` 完整说明页（安装、Windows/Android 步骤、数据来源、B30/B50/NEXT 解释、校验值与免责声明），并把真实文件放入 `assets/downloads/`：`chunithm-b30-win64.zip` 与 `chunithm-b30-android.apk`。
- 两篇夜航手记改写为当前版本的示例：`/notes/why-this-site/`《把一页星图，摊成三栏》、`/notes/drawing-a-rating/`《把一串 Rating，画成一张成绩图》；两篇继续明确标「示例手记」。关于页重写：页内说明明确日常/取名叙述也是示例、邮箱仍是占位，而 CHUNITHM 下载是真实文件。
- 全新 5 张 1200×630 OG：home、about、download-chunithm-b30、note-why-this-site、note-drawing-a-rating。所有图形仍为本站代码绘制的原创图形（星图、四芒星、手记封面、成绩排版示意），没有使用游戏截图或外部插画。
- 字体子集重新生成：Noto Serif SC 600、Noto Sans SC 400/600、Cormorant Garamond Italic 500、IBM Plex Mono 400/500，六款 WOFF2 共约 480 KB；每个字体都附 OFL 1.1 原文。页面无第三方脚本、统计、CDN 或远程图片。

## 静态、SEO 与链接（466 项）

用 Python 标准库解析生成后的 HTML/XML/JSON，不靠目测：

- 六页（`/`、`/about/`、`/downloads/chunithm-b30/`、两篇 note、`/404.html`）各有一份 `title`、`description`、OG/Twitter 标签、1200×630 的本地 `og:image`、viewport meta、`lang=zh-CN`、恰好一个 h1、无重复 id。
- 5 个可索引页的 `canonical` 与 `og:url` 都精确等于 `https://evernightsky.github.io` + 各自路径；404 没有 canonical，robots 含 `noindex`，`og:url` 指向 `/404.html`。sitemap 恰好是这 5 页；`robots.txt` 的 Sitemap 是该 origin；RSS 有 2 个 item，均指向两篇手记。
- JSON-LD 解析无误，URL 均为同源或 schema.org：首页 `WebSite`+`Person`，手记 `BlogPosting`，下载 `SoftwareApplication`，关于 `AboutPage`/`Person`，并有 `BreadcrumbList`；没有虚构 `aggregateRating` / `review` / `award` / `ratingValue`。
- 180 个站内 href/src 与 6 处 `mailto:hello@example.com` 均经过检查（站内文件存在、fragment 对应的 id 存在；邮箱只有示例占位这一个地址）。无外部资源请求。
- 旧 slug 均已移除：`work-shiguang`、`work-wanfeng`、`work-yixiaoshi`、`note-a-poster-three-meters`、`/work/*`、`content/works`、旧 `work`/note 目录与旧 OG 不存在，生成物与 `build.py` 里也搜不到这些旧 slug。
- 下载文件 SHA-256 已用 hashlib 全量读取验证：Windows `0d7432e3c381724374bcea4fe9a6964a40ea4520ab0b0769e318af0b0d3dfcfb`；Android `83733dc171c8ab1b33c8390319072abbc526b20cf1a0666d0a5b3540973a3d02`。两个文件都实际存在于 `assets/downloads/`，详情页与首页的 `<a download>` 都指向它们。
- 构建还做了模板 token 泄漏检查（生成 HTML/XML 不能残留 `{{…}}` 标记）、`.nojekyll`/`.build-manifest.json` 存在性检查与必需静态资源检查。

## 响应式浏览器扫描（36 个上下文）

视口：360×800、768×1024、1440×900；每档深/浅两套 `prefers-color-scheme`。对六页在 localhost 真实载入、等字体 loaded，检查文档 scrollWidth 与 innerWidth、可见且非装饰的 body 后代是否越过视口、所有 `<img>` 是否 complete 且 naturalWidth>0、h1 数量、console error、pageerror 与 requestfailed。实际聚合：**36/36 通过，0 errors、0 over、0 badImgs、0 个 h1 数量异常；36 个上下文 document.fonts.status = loaded、html.dataset.ready = true。**

- 1440 背景：深色 `rgb(7, 11, 21)`（#070B15），浅色 `rgb(242, 236, 223)`（#F2ECDF）；字体 home 载入 6 个、内页载入 4 个（设计如此）。
- 1440×900 首页：三栏同时显示，宽约 info 331 / notes 543 / download 563px；各 stage `clientHeight=900`，`scrollHeight` 分别约 1147 / 900 / 1029px——中栏刚好一屏，左/右栏可以在各自容器内滚。页面 body `overflow-y:hidden`，窗口本身不滚。1440×720 时三栏 scrollHeight 1141 / 847 / 1029，`clientHeight` 都是 720。
- 360×800 首页：初始只显示 `#info`，另两个 stage display:none；`#info` 自己的 scrollHeight 与 clientHeight 约 1196（页面滚动由 body 承担），没有横向溢出。切换到 notes/download 后的几何与交互另见下一节。
- 768×1024：仍走移动分区布局（宽度 ≤1040px），不是 3 栏。内部还有 520/400 的小屏断点。
- 注：`qa_scan` 的移动首页初始状态只显示 info；另外的 34 条手机交互断言逐一点击三个 stage tabs 并检查切换后内容可见、无破图、无错误；对所有 6 页 3 视口两配色的 36 个上下文则只断言页面/文档级溢出和资源。

## 可访问性：axe-core 与手工对比度

### axe-core 4.10.3

注入 axe-core，24 个上下文 = 6 页 × 360/1440 × 深/浅；`reduced_motion=reduce`；`axe.run(document, runOnly tags wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa)`。结果：**violations = 0，passes 合计 934，15.8 s 跑完**。

- axe 每上下文报告的 **incomplete** 不算通过，也没有忽略：color-contrast 因渐变/纹理/叠层背景 axe 不能自动判定（每上下文 14–56 个节点）；about/download/notes/404 各有 1 个 `link-in-text-block` incomplete。前者由下面的像素对比度抽审补；后者已人工核对：CSS 对正文 `a` 设置了带下划线的链接样式（不只靠颜色），且这些链接的焦点样式、文本用法都有实测。
- axe 的 `color-contrast` 自动规则在 reduced-motion 下运行，避开入场过渡期间半透明的干扰；全站扫描未出现 color-contrast violation。

### 文本运行 vs 实际背景像素（5004 个，0 个 flagged）

方法：Playwright + Pillow。对 360×800 与 1440×900 × dark/light 的六个页面，逐屏/逐分区滚过全部内容（1440 首页把三列各自的 scrollTop 走完；360 首页点击三个 stage tabs），从每个可见文本节点取 client rect，记录 computed color / font-size / font-weight / 累计透明度；把全部字符着色设为 transparent 后截图，再从原始像素里对每个文本 bbox 的**实际背景颜色**（渐变、阴影、星点和图案都包括在内）计算 WCAG 对比比值，取该文本的最差背景点。阈值：普通文本 4.5，大字（≥24px，或 ≥18.66px 且 bold）3。用 `checkVisibility()` 与命中最上层元素去掉被遮住或隐藏的文本。

**结果：5,004 条，0 条 worst < 阈值。** 分上下文：

| 视口 | 配色 | 检查文本 | flagged | 最低 worst |
| --- | --- | ---: | ---: | ---: |
| 360×800 | 深色 | 1,078 | 0 | 5.13 |
| 360×800 | 浅色 | 1,078 | 0 | 4.34 |
| 1440×900 | 深色 | 1,424 | 0 | 4.92 |
| 1440×900 | 浅色 | 1,424 | 0 | 4.34 |

- 4.34 是浅色的大号显示字 `EvernightSky`（Cormorant Garamond，约 34–40px，threshold 3，所以 4.34 仍有余量），不是小字；小字的最低可见样本是浅色 360 的「示例手记」标签 4.72（threshold 4.5）、下载页 facts 的「主题」4.92（深色 1440）、两个下载按钮尺寸 5.07、占位 note-box 标签 5.07。浅色正文色已从早期的灰蓝调到 #303C48 / #3A4652，rust accent 调到 #933217；深色仍为 #EFE8D8 / #F28258，保证与背景的对比。
- 本次修复的对比度问题（不是把测试阈值放松）：星图内环线/星座线/坐标曾穿过文字、360 的星图坐标两项曾相碰（已用 label/coord `rect` 衬底把层隔开并给坐标字距 +0.03em）；Canvas 星点曾把深底文字背景的一个采样点拉低（把 `.atmosphere__stars` 的不透明度降到 0.22，保证仍可感知夜空的装饰性）；星图 360 的标签在 360 宽内重新定位。
- 限制：像素法对渐变/底色采用 `getComputedStyle` 的颜色和不透明度，**不会**自动考虑 `filter`、混合模式或 SVG painting 的全部细节；且以 reduced-motion 静态为准，没逐帧采样 Canvas 动画的最大峰值（星点已压到 0.22 并留有明显余量）。axe 的 incomplete 已在上面列出，两者互补而不是“全套 WCAG 认证”。

## 真实交互与键盘

### 桌面（31/31）

- 1440×900 三个 stage 都 `display` 可见且同处一屏（见上）。1440×720 时分别把鼠标放在 info / notes / download 栏上滚动，三个栏各自 scrollTop 从 0 → 421 / 0 → 127 / 0 → 309，而 window.scrollY 始终为 0——确认各自独立滚动不是一整页滚动伪装出来的。
- 主题默认跟随系统：系统深色初始背景 #070B15，系统浅色初始 #F2ECDF；切换按钮后反转，`aria-label` 从「切换到日间配色」变成「切换到夜间配色」并更新 `meta[name=theme-color]` #f2ecdf ↔ #070b15；`localStorage.es-theme` 记 night/light，reload 保留；清除 stored 偏好后重新跟随系统；系统浅色时也能主动切夜间。
- 时钟在浏览器的时区设为 America/New_York 时仍显示 Asia/Shanghai 的时间，`datetime` 新鲜且 1 秒后文本递增；不依赖访问者本地时区。
- 普通模式 Canvas 星点在 450ms 后图像数据改变（有动画）；`reduced_motion=reduce` 两次取样相同（静止）、scrollBehavior 为 auto、transition 时长 0.00001s、运行中 CSS animation 数为 0。

### 手机（34/34）

- 360×800 初始仅 info，顶部 sticky 品牌条高 57px，theme 按钮只有一个可见；分区 tabs sticky 在 top:57px，高 51px；页面可滚动，滚后 sticky 保持。
- 点击 tabs 后只显示对应 stage；`aria-current=location` 只落在当前 tab；URL hash 同步为 `#notes`/`#download`；切换后 `window.scrollY=0`，目标标题（h2）获焦。
- 从新鲜加载 `/#notes`、`/#download` 进入（以及 reload）时，stage top=108px，正好在 57+51 的 chrome 下方；标题 top=159px 可见，不被 sticky 遮住（修过 scroll-margin-top 84px，并重测通过）。
- 手机上的两个下载链接分别为 `/assets/downloads/chunithm-b30-win64.zip` 和 `/assets/downloads/chunithm-b30-android.apk`，链接点得进详情页；history 的 back/forward、未知 hash 回退到 info，无 console error；1040px 仍是 tabs，1041px 立即三栏全显示且 mobilebar 隐藏；768 仍 tabs，resize 后保留当前分区。

### 键盘（77/77）

- 所有可见交互控件都用真实 Tab 走完并绕回，无 trap、无漏项：首页 1440 共 17 个 tabbable（about 16、download 25、note1 22、note2 24、404 14、download 360 25、about 360 16、home 360 notes 状态 9）；每个焦点都来自原生控件、`:focus-visible` 生效、有可见焦点指示、在当前视口内、中心点 hit-test 命中该元素。
- 首页首 Tab 展现 `.skip-link`，样貌/位置明确（约 x16 y12 139×59），Enter 后 `activeElement` 是 `main` 且 hash `#main`；随后 Tab 进 info 内第一个控件。桌面 info 内索引链接/星图三颗星也都能聚焦，激活后对应栏 scrollTop 归零、目标栏标题获焦；主题按钮 Enter/Space 可切换；手机 tabs 可用键盘切换并保持 aria-current。
- 没有发现需要鼠标才能操作的控件；SVG 星图本身不替代文字链接：info 栏有同目标的索引链接，chart 中的星也带可访问名称。

### 无 JavaScript（真实 `java_script_enabled=False` 上下文）

- 360 首页：html 无 `js` class；三个 stage **按 观测者 → 夜航手记 → 观测档案 顺序全部显示**，位置约 top 161 / 1357 / 2153；不显示 tabs/主题切换（CSS 隐藏）；`<noscript>` 提示可见；标题/正文/两个下载链接可读可点，页面可滚。
- 无 JS 时没有实时时钟：上海时刻显示 `--:--`（不会误导成已走动的时钟），主题只跟随系统（在无 JS 下两个主题按钮都隐藏，CSS 的 prefers-color-scheme 仍能切天光）。
- 导航里的 `#notes`/`#download` 是原生锚点，无 JS 仍能跳到对应分区；下载链接是真实文件路径，不依赖脚本。

## 下载文件的来源与已知限制

- APK 由 aapt 读取的事实：package `com.shlil.chunithmb30`，label 中二节奏 B30，versionName 1.0.0 / code 1，minSdk 24，targetSdk 35，native-code 只有 arm64-v8a，权限 INTERNET；安装后启动 Activity 存在。
- ZIP 有 70 项，根 README.md + `dist/chunithm-b30/` 与 `dist/chunithm-b30-logout/`（PyInstaller onedir），不是安装器。站上没写明具体 Windows 10/11 版本要求（包 README 也未要求），只写 Windows x64；请以实际机器的 SmartScreen/杀软提示为准——第三方 PyInstaller 未签名二进制可能被误报。
- 没有在站上放一个安装过的 app 截图；排版示意是原创 SVG 并明确标注。没有声称这些文件经过游戏官方认可。
- 本站没有后端服务、表单、登录或用户数据收集；邮件链接只是 `mailto:`，因为地址是示例所以目前不可用。要公开真正的联系，请先换地址并实测能收发。

## 已知限制与没做的事

- **Lighthouse 没跑成。** 这台机器 PATH 无 node/npm；尝试用 bundled Node + pnpm 经网络取 Lighthouse CLI 时超过 120 s 失败（之前记录的 pnpm dlx `lighthouse@12.6.1 --version` 超时，curl npm registry 也超时）。因此这里**没有任何 Lighthouse 分数**，不能宣称达成“SEO/无障碍≥90、性能≥85”的 Lighthouse 门槛。上面列出的是可复核实测：axe、静态 SEO 审计、真实浏览器指标、像素对比度、交互/键盘测试。若要正式 Lighthouse：在装有 Node 的本机跑 `npx lighthouse <本地 URL> --view`（建议同时跑移动与桌面，在无扩展干净 profile 上），或部署后用 PageSpeed Insights。已知会占分数风险的是两份大文件（合计 86,536,987 B，约 86.5 MB / 82.5 MiB）与 6 个字体子集（480,124 B，约 480 KB），首页本身未加载下载文件；字体是 `font-display: swap`（若要看最终 LCP 应优先缓存/实测）。
- 只测了 Windows 的 Chromium/Edge（Playwright）。没有完整测 Safari、Firefox、真实 iOS/Android 设备或屏幕阅读器（NVDA/VoiceOver）；语义、焦点、对比度的可量化断言全部通过，但这不是跨浏览器/真人可用性认证。
- 主体可交互测试在 localhost 本地服务器上完成。上线后另做了 34 项 GitHub Pages 线上 smoke（见下一节），确认主题、移动端标签、下载详情和 404 在实际 HTTPS 域名上可用；没有把全部本地套件在线上重跑。
- 内容限制：邮箱和关于页叙述是示例/占位；两篇手记是示例内容。CHUNITHM B30 的文件、版本、模式、发行标签等按 workspace 的 README 与包内元数据写；多平台真实设备上的安装与运行不在本次网页 QA 范围。
- 依赖外部网络的操作（子集源字体下载、GitHub Pages 发布）由当时网络决定；一旦已生成资源在仓库里，查看站点不依赖这些工具或网络。

## 线上部署复核

2026-12-27 晚间，用户站 https://evernightsky.github.io/ 由 GitHub Pages 构建并已上线。

- **仓库与提交**：仓库 `EvernightSky/evernightSky.github.io`，分支 `main`。改版提交 `e8d974e304e36ca6757e7d5a43850cfa01036c0ed4f93daf161f98dc6425983a`（parent `1d06c27…` 保留，没有 force push）；该提交的 Git tree 含 59 个文件，逐项 hash 与本地最终发布树一致。GitHub Pages 的构建状态为 `built`，error 为 null；页面输出（代码、内容、下载文件与站点资源）没有因之后只更新 README / QA_REPORT 而改变。
- **系统代理下核对线上字节**：通过用户指定的系统代理 `http://127.0.0.1:7897` 的 curl 只读请求，取得并本地计算 **36 个公开文件**（6 个 HTML、5 张 OG、6 个 WOFF2、4 份 OFL、2 个 CSS、JS、5 个图标、grain、manifest、RSS、robots、sitemap 与 2 个下载文件）的字节数与 SHA-256，全部 HTTP 200 且与本地最终发布文件逐字节一致。ZIP 为 48,113,067 B，APK 为 38,423,920 B；两份文件在 HTTP 响应头中的长度也相同。
- **旧地址撤销**：通过同一代理请求旧 `/work/shiguang/`、`/work/wanfeng/`、`/work/yixiaoshi/`、`/notes/a-poster-three-meters/`、`/assets/og/work-shiguang.jpg` 都得到 HTTP 404，响应体与本地 404 页一致；随机不存在的 2026-12-27 检查路径同样返回 404 + 自定义 404 页面。
- **线上真实浏览器 smoke，34 / 34 PASS**：Playwright 驱动无头 Microsoft Edge，经上述代理访问正式域名；覆盖 1440×900 深色首页、360×800 浅色首页、下载说明页、关于页、两篇手记和不存在地址的 404，reduced-motion。验证三栏/移动端标签切换、跳到主内容、主题切换并在 reload 后持久化、字体加载、无横向溢出、无破图、标题层级、两下载链接、展开 SHA-256 详情后两平台校验值可读。除了浏览器在主动 reload/改页导航时自行取消 in-flight favicon 的 `ERR_ABORTED` 浏览事件（脚本只过滤这一类）外，无 console error、pageerror 或 requestfailed；missing URL 的 HTTP 404 及浏览器记录的资源 404 是故意触发，页面内容正常。
- 线上验证经系统代理进行（本机直连 github.io 时快时慢）；没有将任何 GitHub 凭据写进项目或本报告。完整本地可访问性/交互数据仍是上面段落记录的结果；本轮未再跑 Lighthouse。

## 与旧 QA_REPORT 的关系

2026-12-27 早些时候的「夜航观测台」前的 `QA_REPORT.md` 描述的是旧的三项目长页（406 项静态检查、48 语境等）。它已不适用于当前站；本文件取代它。工作区根目录的 `evernight-sky.zip` 已与最终构建同步刷新（包含两个下载文件）；以本目录/仓库当前文件为准。
