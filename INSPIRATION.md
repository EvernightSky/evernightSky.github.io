# 设计调研与方向说明 / INSPIRATION

> 为「长夜临空 / EvernightSky」个人站做的调研记录。初版调研日期：2026-12-26；**2026-12-27 三栏观测台改版后更新**。方式：直接读取公开页面的正文与 HTML/CSS 结构、查看页面元素；另读了两篇 Awwwards 案例页。这里记录「看见什么、为什么好、借什么、不借什么」，没有复制任何参考站的源码、头像、图片、插画、照片、商标或个人文案。

## 一句话结论

**当前最终方向 = 「夜航观测台 / The Night Log」**：首页借 [incimathcal.github.io](https://incimathcal.github.io/) 的三栏骨架——左「观测者」、中「夜航手记」、右「观测档案」，桌面三栏各自滚动；≤1040px 收成 sticky 分区标签。皮肤、字体、图形、交互全部是本站自己的 Night Log：深墨蓝与暖星白的观测手记，暮光橙强调，宋体大标题、等宽读数、原创四芒星与星图。

最初的 2026-12-26 调研得出的是同一母题的「单页手记」：一页长星图，用星图做导航。2026-12-27 的新要求是**模仿 incimathcal 的布局、保留原有特色、撤掉旧示例项目、加入 CHUNITHM B30 下载**，因此我保留视觉语言，换掉空间结构，把一页星图「摊成三栏」。三栏不是把别人的页面穿上我的颜色：每一栏的内容、组件、层次、mobile tabs 和可访问性都是按自己的内容重做的，具体见第 4、5 节。

---

## 1. 初版调研：十个真实个人网站（2026-12-26 访问）

### 01 · Brittany Chiang — https://brittanychiang.com/
- **看见**：深灰蓝的单页，左侧固定身份栏，右侧 About / Experience / Projects / Writing 顺次排列；章节用 `01`、`02` 等宽小字编号，经历是竖向时间线。
- **好在**：身份一直在左，读长内容不丢上下文；少颜色，结构而非装饰建立可信度。
- **借 / 不借**：借编号、低饱和底色、单一亮色与连续记录的结构；不照搬她的配色、文案、头像或正式履历密度。当前三栏只保留了编号/低饱和的克制，不是因为求职而做。

### 02 · Josh W. Comeau — https://www.joshwcomeau.com/
- **看见**：友好的前端教学博客；文章列表旁有可亲手拨动的交互示例，奶油底 + 高亮记号 + 手绘感插图。
- **好在**：互动服务于要解释的概念，第一人称像朋友讲话。
- **借 / 不借**：借「用第一人称解释取舍、用可操作的东西说明难点」；不借他的手绘素材/暖黄色，也不把站做成教程或满屏 demo。改版后仅保留少量有意义的机制（主题切换、实时上海时钟、可聚焦星图、Canvas 星点）。

### 03 · Lynn Fisher — https://lynnandtonic.com/
- **看见**：首页几乎只剩名字与一句「Designer for the Web」，一张随版本变的主视觉；还有一个很小的 `v. XIX mode` 切换。
- **好在**：一个视觉母题就够成为签名，敢留白。
- **借 / 不借**：借一页一个主视觉的胆量与玩心细节（四芒星、昼夜切换、走动的上海时间、观测编号）；不复制她的连载插画、复古字体或页面。

### 04 · Bruno Simon — https://bruno-simon.com/
- **看见**：可驾驶小车的 3D 作品集；首页先教 WASD/SHIFT/CTRL 操作，作品散落在可探索场地。
- **好在**：浏览本身变成记忆点。
- **借 / 不借**：只借「让访客做一个主动作」的想法（现在是在星图/索引里选一颗星）；不借 3D 与 WebGL，成本高且对低端手机、键盘和 reduced-motion 不友好。

### 05 · Maggie Appleton — https://maggieappleton.com/
- **看见**：The Garden，把 Essays、Notes、Patterns 等作为生长中的知识花园；大量视觉随笔与手绘示意图。
- **好在**：允许内容不完整，承认它们还在长。
- **借 / 不借**：借「边做边记」与第一人称的示例手记；不借十多个栏目（新站会空着）、她的手绘与纸色。当前只留两篇示例笔记，不假装长期积累。

### 06 · Rauno Freiberg — https://rauno.me/
- **看见**：几乎纯文字首页，短句、Craft / Projects / Field Notes 分组，把个性放在字距、节奏和几处很细的交互上。
- **好在**：排版本身足够有表现力，克制有温度。
- **借 / 不借**：借大字号/宽字距的排版信心与「只做几处」的分寸；不借纯文字清单，因为夜航临空更需要视觉签名，也不复制他的品牌式短句。

### 07 · Paco Coursey — https://paco.me/
- **看见**：很短的居左列表，Building / Projects / Writing / Now / Connect 分组；几乎只有黑、白、很浅的灰。
- **好在**：干净，访问成本低，分组的每条路都通向确实存在的东西。
- **借 / 不借**：借短说明 + 题目的条目、有内容的入口；不借所有项目都一行的极简，因为没有足够多的成品撑住空白。

### 08 · Emil Kowalski — https://emilkowal.ski/
- **看见**：浅灰极简排版，顶部用现在时自我介绍，下面 Projects 与 Writing 两组收束。
- **好在**：现在时把人和站连在一起，密度与留白刚好。
- **借 / 不借**：借「此刻」「上海时间」与清楚的当下状态；不借他的浅灰底与近无图风格。

### 09 · Lee Robinson — https://leerob.com/
- **看见**：终端式签名，Notes 与 Blogs 大量条目混排成可一直滚动的时间流，多年积累。
- **好在**：短笔记与长文章可在一个屋檐下持续出现。
- **借 / 不借**：借手记作为可持续生长的内容单位；不借无止境 feed，不以数量制造热闹。当前首页只列两篇，清楚标「示例手记」。

### 10 · Cassie Evans — https://cassie.codes/
- **看见**：动画、亮色、代码小把戏，自我介绍从 MySpace 与 Neopets 讲起，语气顽皮。
- **好在**：个性来自她真的这样说话，不是装饰贴纸。
- **借 / 不借**：借一点点玩笑（如 404、观测编号）与好奇心；不借成堆的动画和贴纸，也不把别人的叙述借来当自己的故事。

---

## 2. 两篇设计案例 / 讨论（2026-12-26 访问）

### Awwwards · Portfolio 2025 — Rauno Freiberg（Honorable Mention，2025-09-01）
- 链接：https://www.awwwards.com/sites/portfolio-2025
- 页面列出 Hero Reveal、Horizontal Scroll、Philosophy、Contact、Minimap 等拆解元素；配色只有白 `#FFFFFF` 与亮黄 `#FFFF02`，分类是 Web & Interactive / Animation / Clean Portfolio。
- **收获 / 不借**：两组颜色也能成立，把见面、滚动、联系拆成节奏。没有借横向滚动、强动画与极小化导航——它们会让形式压过中文长标题与手机内容。只借「章节要有节奏、对比要有节制」。

### Awwwards · Eva Sánchez — 「The result of a collaboration」Case Study（2025-07-04）
- 链接：https://www.awwwards.com/eva-sanchez-portfolio-the-result-of-a-collaboration-case-study.html
- 页面说先把「字体必须是主角」说清楚，再用 fractal 与 liquid reflection 两个中心元素贯穿模糊、液态字体、悬停、转场；实现依赖 WebGL 与 shader，并承认性能是挑战。
- **收获 / 不借**：先有一个能贯穿界面的核心概念，再让每个决定服务它；不借 WebGL、模糊变形等昂贵效果。本站的贯穿母题是「夜间观测」：星图是导航，四芒星是记号，配色是夜色/天光，排版是观测手记。

---

## 3. 初版三种方向与选择（现在如何被继承）

| 方向 | 主要参考 | 优点 | 为什么不做主方向 | 决定 |
| --- | --- | --- | --- | --- |
| **A. 克制的工程师简历** | Brittany Chiang、Paco Coursey、Emil Kowalski、Lee Robinson | 清楚、可信、手机友好、长期可沿用 | 需要履历与作品密度；没有雇主、奖项、客户，硬套会变成一张空简历 | 借结构与编号，不做主方向 |
| **B. 编辑式数字花园** | Maggie Appleton、Josh W. Comeau | 允许内容生长；短手记与长文都能放；第一人称自然 | 只学「像杂志」会像花哨博客模板；需要持续写作 | 取内容心态与手记这种单位 |
| **C. 互动创意作品集** | Bruno Simon、Lynn Fisher、Cassie Evans、Eva Sánchez | 记忆点强，个性可在首屏 | 3D / 重动画成本高、压过内容，没有持续视觉素材时容易成模板 | 只取一个母题和少量交互，不做炫技 |

第一版合成「B 的编辑骨架 + A 的清晰结构 + C 的一个记忆点」。第二版不是推翻 B 的内容形态，而是接受新的空间约束：**把竖向长首页换成三栏观测台**。这样在 1440×900 里第一眼就能同时看到「这是谁 / 可以读什么 / 可以带走什么」，读长手记仍靠原有宋体、行高与正文宽度；窄屏则把三栏变成三次点击的距离。

---

## 4. 新布局参考：incimathcal.github.io（2026-12-27 读取）

链接：https://incimathcal.github.io/ （及其当时公开的 `_astro/global.*.css`）。以下只描述观察到的结构：

- **桌面**：没有可见的全局 header。`.page` 是最大约 1600px 宽的三栏 grid，三列（约 260–330px / 1fr / 1fr），页面高度 `100dvh`；每列是 `.col`，独立 `overflow-y:auto`，有细滚动条和 `border-left`。左栏为个人资料：圆头像（约 96px）、姓名与 handle、短 bio、分隔线、Links 小标题与描边 link rows（文字在左、id 在右，悬停加深边框并有 ring）。
- **中、右**：中栏 Blog，右栏 Works（上方还有分类 chips）。每项是一张横向小卡：左封面（约 1 份宽）+ 右正文（约 4 份宽），正文里有日期、标题、一行摘要与标签；悬停边框加深并有 2px 外环。整体几乎纯用直角、黑/白与一个低饱和蓝 `#1e4e8c`，Segoe UI / 系统中文字体，没有大图形、没有深色模式。
- **窄屏（原站 ≤900px）**：顶部固定 52px 高 header（brand + nav）；带 JS 时信息、Blog、Works 三块叠在同一个 grid-area，默认显示 profile，其余 pane 不可见，用 sticky 在 header 下的标签切换。无 JS 时顺序展开三块。
- **为什么好**：三栏不只是省滚动，而是把「认识这个人 / 读他的想法 / 看他的成品」三种任务并排放在一个视野里；左栏锚定人，另外两栏保持可读宽度；条目小而密、信息层级明确；手机端把三栏收成有名字的标签，不让长页面失去指路。它敢不用大 hero，内容本身承担第一屏。
- **我们借了什么**：三栏骨架与「每栏独立滚动」这一空间判断；分栏章节名和编号/标签的坐标感；窄屏 sticky 品牌条 + 三个分区标签；不靠大块 hero 占位、用真实可点的内容做主视觉。
- **我们没借什么**：没有取用其 HTML/CSS、头像、名字、bio、链接、文章、封面、图标、蓝白配色、字体或任何文字；不复制其反复制彩蛋/控制台小把戏；不把它做成纯 light、不做「资料/博客/作品」的通用模板，也不把自己的栏目命名成它的栏目。首页不用圆头像、没有伪造的履历/链接。
- **如何变成自己的**：我们的桌面三栏是 `clamp(280px,23vw,350px) minmax(0,1fr) minmax(0,1.04fr)`，最大 1600px，每栏 `height:100dvh; overflow-y:auto`、相邻有细线。左栏是一页观测者的 field card：原创四芒星徽章、长夜临空大字、EvernightSky 斜体、现在时一句「这里放着做完的小工具，也放着还没想明白的问题」、四条索引（夜航手记 / 观测档案 / 关于 / RSS）、原创 compact 星图（三颗编号星分别去 notes / download / about）、上海此刻与页脚。中栏是两篇原创封面的「夜航手记」；右栏只有真实的「观测档案」CHUNITHM B30 主卡。三栏不是原站内容的挪用，而是自己的信息架构。
- **窄屏**：1040px 以下改用本站原生的 sticky 品牌条（不是 52px 的复制）+ 三格分区标签（观测者 / 夜航手记 / 观测档案），ARIA 的 `aria-current` 跟着当前分区；有 URL hash（`/#notes`、`/#download`）、前进/后退、未知 hash 回到观测者；无 JS 时三个分区按顺序全展开、标签隐藏。这比原站 JS-only 的 tab 更接近本站「不靠脚本也有全部内容」的底线。

---

## 5. 最终概念：「夜航观测台 / The Night Log」

### 概念与语气
- 名字「长夜临空」给了夜、天、远的方向：把高中课外做的小东西当作「夜间观测」记下来，不写成宏大宣言。
- 左栏说「谁在看」：上海 · 高二在读。不编造职位、雇主、客户、奖项、用户数或收入。做不完、还没想清楚的，也只写真实存在的内容。
- 中栏是过程与随笔；右栏是能带走的真实工具。首页的先后不是随意：**身份 → 可以阅读的东西 → 可以带走的工具**，三栏并排正是这个价值顺序。
- 访客的价值/下一步：想读设计过程→进夜航手记；想要成绩图工具→直接点 Windows/Android 下载；想了解这个人→关于页。首页右上「观测档案」有明确主下载按钮与说明页链接，不存在无效的空壳链接。

### 视觉系统（2026-12-27 最终值）
- **夜间**：底 `#070B15`、表面 `#0D1525` / `#111D2E`，暖星白字 `#EFE8D8`、次级 `#C4BEAE` / `#96A0B1`，暮光橙 `#F28258`，暗金 `#D7B47C`，细线由暖白 14% 混成。**天光**：米纸底 `#F2ECDF`、表面 `#ECE4D4` / `#E2D7C3`，墨蓝字 `#16212C`、次 `#303C48` / `#3A4652`，铁锈橙 `#933217`，暗金 `#816423`，focus 用同一铁锈橙。两套都是同一本星图在夜间/纸上的样子，默认跟随 `prefers-color-scheme`，可用按钮切换并存入 localStorage；不是紫蓝渐变或毛玻璃。
- **字体**：标题 Noto Serif SC（黑体/宋体的印刷笔意、宽字距、大字号）；正文 Noto Sans SC；英文显示体 Cormorant Garamond Italic；坐标、编号、读数与按钮尺寸用 IBM Plex Mono。全部本地 WOFF2 子集，SIL OFL 许可随附。没有外部字体 CDN。
- **格与细节**：桌面三栏竖向细线、直角为主、卡片小圆角（约 2–4px），月牙/太阳图标、1px 边、数字与中英小标签；触屏上点击目标至少 44×44px，焦点环 2px 橙色 + 4px offset。不是满屏圆角玻璃卡。
- **图形**：所有视觉均为项目里写的代码：`sparkle_d()` 四芒星、`chart_svg()` 三个环形刻度与三颗星（含 label/coord 的衬底保证文字对比）、`brand_mark` 印章、`note_cover_svg()` 两幅原创笔记封面（columns / scores）、`kit_plate_svg()` B30 卡片排版示意、`404` 星图、favicon 与颗粒纹理由 Pillow 生成。**成绩排版示意是原创图，不是软件截图，旁注写明。** 没有外部图库、照片、游戏截图或盗用插画。
- **运动**：少量、慢——Canvas 低透明星点（`opacity:.22`）缓慢呼吸，星图刻度很慢地转，链接/按钮的边框与箭头轻变化；`prefers-reduced-motion: reduce` 全静止并立即可见。没有滚动劫持、自动播放、全屏模糊、自定义光标或满屏视差。

### 当前页面与叙事
1. **首页观测台**（`/`）：左上品牌/工具 → 观测者自述与「此刻」→ 星图与索引 → 中栏两张阅读卡 → 右栏 CHUNITHM B30 主卡（两平台下载、原创示意、详情入口）→ 底部 RSS。桌面无全局页头页脚，三栏像三张摊开的档案；≤1040px 用分区标签。
2. **观测档案详情**（`/downloads/chunithm-b30/`）：面包屑 → FIELD KIT 标题 → 两平台下载与 SHA-256 details → 目录与七章正文（这是什么、下载前先看、Windows/Android 步骤、成绩从哪来、Rating 与 next、校验与限制）→ 上下篇/返回。明确写出第三方非官方、工具非官方、定数表可能过时、风险与限制。
3. **夜航手记两篇示例**（`/notes/why-this-site/`、`/notes/drawing-a-rating/`）：杂志式内页，标题、摘要、日期/阅读时长、章节编号与可选目录、文末上一页/下一页；页顶和列表均写「示例手记」。
4. **关于 / Colophon**（`/about/`）：第一人称「关于我，和这个站」、名字故事、现在做什么、写信、事实卡；明显的占位说明与邮箱示例。
5. **404**：「这颗星还没有被点亮。」带原创星图与回到观测档案/首页的路。

### 交互机制
- **三栏各自滚动**：桌面宽屏每栏独立 `overflow-y:auto`，`overscroll-behavior:contain`，`window` 不抢滚；左栏滚到下方仍保有当前导航。焦点进入栏内链接时该栏滚到可见。
- **分区 tabs**：窄屏（≤1040px）`role` 语义的链接 + `aria-current=location`，点击会切换 stage、更新 hash、让目标标题获焦、把视口回到顶部；刷新/深链（`/#notes`、`/#download`）定位到 chrome 下方而不被 sticky 遮住。前进/后退与 resize 均同步。无 JS 顺序展开。
- **夜色 / 天光**：系统默认 + 可切换 + 存 `localStorage.es-theme`；`meta theme-color` 随当前底色变化；星点 Canvas 用主题色。
- **上海此刻**：`Intl.DateTimeFormat(… timeZone: Asia/Shanghai)` 显示上海时间，按秒更新，与访问者时区无关；无 JS 显示 `--:--`。
- **原创星图**：三个可聚焦的 SVG 链接到 notes / download / about，文字和键盘都有可达的目标；图形的 aria-label 与可见文字索引互为补充。
- **无后端**：没有表单、没有虚假提交、没有「已发送」；没有统计、评论、登录或第三方请求。

### 明确的「不做」
- 不做 3D、滚动劫持、横向滚动、自定义光标；不自动播声音/视频；不把主内容藏在 JS 或 hover 后面。
- 不做毛玻璃、紫蓝渐变、漂浮光球、技能 90% 条；不编造获奖、客户、评价、用户量、收入或测试成绩。
- 不复制参考站的头像、源码、文案、品牌、插画；参考只在文档里出现，线上不加载任何外站资源。
- 旧示例项目、旧计时器页、旧 `/work/` 全部撤掉，不在导航或 listing 里留旧入口。

### 授权与来源
- 字体：Noto Serif SC、Noto Sans SC、Cormorant Garamond、IBM Plex Mono，均来自 Google Fonts 开源仓库（https://github.com/google/fonts），SIL Open Font License 1.1；许可全文见 `assets/fonts/licenses/`。中文完整 TTF 经 `tools/subset_fonts.py` 按本站用字裁成 6 个 WOFF2。
- 图形/星图/封面/示意/颗粒：本项目用 Python + SVG + Canvas + Pillow 自己画；没有外部位图。下载的 ZIP/APK 是用户指定要上传的 CHUNITHM B30 工具，不是参考站的素材，也不冒充官方游戏截图。
- 参考链接全部列在下面；访问日期 2026-12-26，新增布局参考于 2026-12-27。

### 全部参考链接
- https://brittanychiang.com/
- https://www.joshwcomeau.com/
- https://lynnandtonic.com/
- https://bruno-simon.com/
- https://maggieappleton.com/
- https://rauno.me/
- https://paco.me/
- https://emilkowal.ski/
- https://leerob.com/
- https://cassie.codes/
- https://www.awwwards.com/sites/portfolio-2025
- https://www.awwwards.com/eva-sanchez-portfolio-the-result-of-a-collaboration-case-study.html
- https://incimathcal.github.io/ （2026-12-27；仅学布局，不抄内容/代码）
