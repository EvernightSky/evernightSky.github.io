# QA 报告 · 夜航观测手记 / EvernightSky

测试对象：本仓库当前交付的构建（8 个 HTML 页面；纯静态 HTML/CSS/JS，无后端）。测试时间：2026-12-26 至 2026-12-27。环境：Windows、Python 3.13；真实浏览器为 Microsoft Edge（Chromium，Playwright 无头控制）；本地用 Python `ThreadingHTTPServer` 起站。无障碍规则库为 axe-core 4.10.3。

> **部署后注记（2026-12-27）**：部署前只把 `content/site.json` 的 `url` 从占位 `https://evernightsky.example` 改为 `https://evernightsky.github.io`（`base` 保持 `""`）并执行 `python build.py` 重新生成；没有改模板、样式或脚本。下列 406 项静态检查、48 个响应式上下文、32 个 axe 上下文、3076 条像素对比度采样与 104 项交互断言，都是域名修改前的样站构建所测得；域名替换后未重跑全部浏览器测试。

## 结论一览

| 检查 | 结果 |
|---|---|
| 构建与静态完整性（title/canonical/OG/JSON-LD/sitemap/feed/robots/字体引用等） | **406 项检查，0 失败** |
| 链接审计（全站 href/src/锚点） | **232 个链接引用，0 失败**；无外链，唯一邮件链接为占位 `hello@example.com` |
| 响应式 + 运行时（8 页 × 360 / 768 / 1440 × 深 / 浅 = 48 个上下文） | **48 个上下文全部通过**，0 控制台报错、0 破图、0 横向滚动、0 元素溢出、每页 1 个 h1、字体全部 loaded |
| axe-core（8 页 × 1440 / 360 × 深 / 浅 = 32 个上下文，WCAG 2.0/2.1/2.2 A + AA 标签） | **0 violations**；32 个上下文有 axe 无法自动算完的 incomplete，已单独处理，见下 |
| 文本对比度逐点像素审计（3076 条文本采样） | **3073 通过；3 条 flagged 均证实为装饰图形进入文字 bbox 的采样假阳性**，未发现真实文字对比度失败 |
| 交互自动化（主题、键盘、Skip link、时钟、动效、计时器、禁用 JS） | **104 项断言全部通过** |
| 新条目「去示例化」开关 | 页面/首页列表/OG HTML 的示例标记随 `sample: false` 消失；当前交付仍全为 `true` |
| Lighthouse | **未取得分数**：本环境无法获取 Lighthouse CLI（详见文末），没有可报告的分数，不把替代检查当成 Lighthouse 结果 |

## 1. 构建与静态审计

- 页面：`/`、`/about/`、三篇 `/work/<slug>/`、两篇 `/notes/<slug>/`、`/404.html`。
- 8 个页面各有唯一的 `<title>` 与 `<meta name=description>`；均有 `lang=zh-CN`、一个 `<main>`、一个 `<h1>`、viewport、skip link。没有未替换的 `{{…}}` token。
- 7 个可索引页各有且仅有一个 canonical；实测时是占位 origin `https://evernightsky.example`，发布前改成 `https://evernightsky.github.io` 并重建后已按新地址重新生成。canonical 的集合与 sitemap 的 7 个 `<loc>` 完全一致，`lastmod` 均为合法日期。`404.html` 没有 canonical、robots 为 `noindex, follow`、不在 sitemap 中。
- 每页的 `og:title`、`og:description`、`og:image`、`og:image:alt`、`og:image:width=1200`、`og:image:height=630`、`og:type`、`og:site_name`、`og:locale` 以及 Twitter card 标签齐全；`og:url` 与 canonical 一致（404 为 `/404.html`）。7 张 JPG 实际均为 1200×630：`home`、`about`、`work-shiguang`、`work-wanfeng`、`work-yixiaoshi`、`note-why-this-site`、`note-a-poster-three-meters`。
- 图片替代文字：当前页面没有内容位图 `<img>`（原创图形是带可访问名称的内联 SVG/CSS）；所有实际 `<img>` 都有 alt；OG 的 `og:image:alt` 按每张卡的实际内容分别描述（works 卡是「标题与简介＋原创界面草图（不是截图）」）。
- JSON-LD 只声明有依据的实体：首页 `Person`、`WebSite`、`BreadcrumbList`；关于页 `Person`（含 `PostalAddress`：上海 / CN）、`BreadcrumbList`；项目页 `CreativeWork`、`BreadcrumbList`；手记页 `BlogPosting`、`WebPage`、`BreadcrumbList`；404 无 JSON-LD。没有 `aggregateRating`、`review`、`award`、客户或业绩字段。`Person.name`/`alternateName` 来自站主给的名字，没有假学历、职位。
- `feed.xml` 是 RSS 2.0，2 条 item，链接为两篇手记，pubDate 可解析。`robots.txt` 为 `User-agent: * / Allow: / / Sitemap: …/sitemap.xml`。`site.webmanifest` 的图标路径与实际的 192/512 PNG 尺寸一致；`favicon.svg` 有 viewBox；`favicon-32.png` 32×32；`apple-touch-icon.png` 180×180。
- 静态资产存在且大小合理：6 个 woff2 合计 511,580 B（169–185 KB 的两款中文字体子集为主），`site.css` 62,858 B，`site.js` 13,608 B；CSS 中 6 个 `@font-face` 引用的 woff2 全都存在。全部字体为本地加载，没有第三方请求。
- 全站 232 个链接引用（含导航、正文、前后篇、图示、sitemap、feed 等）逐个解析：**FAILURES 0**；`external: []`，`mailto: ['hello@example.com']`（占位，必须在发布前替换，见 README）。
- 新条目开关的单元式检查：把某条目 `sample` 设为 `false` 后，该条目详情页不再输出示例 tag 与 banner，首页计数相应减少，OG 模板不再输出 `<span class="og-sample">`。当前交付所有条目均为 `sample: true`。
- 关于 404：交付根目录有自定义 `404.html`；GitHub Pages 会用该文件响应未知路径。已在浏览器中直接访问 `/404.html` 验证可读、可键盘导航。Python 自带 `http.server` 对不存在路径可能显示它自己的内置报错页，属本地服务器行为。

## 2. 响应式与运行时

在 360×800、768×1024、1440×900 三个视口，分别以 `prefers-color-scheme: dark` 与 `light` 打开全部 8 个页面（48 个上下文），每个上下文等待 `document.fonts.ready` 后检查：

- HTTP 成功加载；0 个 console error、0 个 pageerror、0 个失败请求；
- `documentElement.scrollWidth` 不大于 `innerWidth`（无横向滚动）；可见且参与布局的元素没有越出视口左右边界；
- 无破图（所有 `img.complete && naturalWidth > 0`）；
- 每页 h1 数量为 1；字体 `document.fonts.status === 'loaded'` 且至少载入 6 个字体；
- 深色/浅色首屏 body 背景分别实测为 `rgb(7, 11, 21)` / `rgb(242, 236, 223)`。

注：首页的 8 个 `[data-reveal]` 区块初始不显示是有意的 IntersectionObserver 滚动显现，不是内容丢失；交互测试验证了滚动后 8/8 变为不可见→可见，禁用 JS 与 reduced-motion 时则初始全部可见。自动扫描不等同于真人用眼评审；本报告不夸大它有美学判断能力。

## 3. 无障碍、键盘与降级

### 3.1 axe-core 结果

axe 在关闭动画偏好的上下文（`reduced_motion='reduce'`）中运行，仅运行 WCAG 2.0 A/AA、2.1 A/AA、2.2 A/AA 标签：**32 个上下文，0 violations，804 次规则通过**。早期的首页 color-contrast 报错是 0.7s reveal 过渡进行到一半时测到的瞬时透明态；改为 reduced-motion/过渡结束后消失，不是静态颜色问题。

32 个上下文仍各有 axe 的 **incomplete**：`color-contrast` 14–49 个节点（背景为渐变、星空 Canvas、纹理或半透明层，axe 不能自动算），`link-in-text-block` 1 个节点（正文链接与周围文字在颜色之外仅靠下划线区分；样式表里链接有可见下划线与 0.22em 偏移，不是仅靠颜色）。Incomplete 不等于 violation，也不能当作通过；我们用下面的逐点像素审计与手算复核。

### 3.2 对比度逐点审计

用浏览器真实绘制像素作为背景，对 8 页 × 深/浅 × 1440/360 的可见文本采样 3076 条，按字号/粗细套用 WCAG 公式（普通文字 4.5:1，大字 3:1）。**3073 通过，3 条 flagged：**

1. 深色 1440 首页 `span.hero__title-line`「临空」：worst 2.11 / median 14.69（阈值 3）。采样点落在了大标题内部的橙色装饰 SVG 四芒星上（`hero__title-star`），不是文字颜色对背景的比值；文字实际为暖星白大字。
2. 浅色 1440 同一位置：worst 2.22 / median 12.58（阈值 3）。同一装饰图形假阳性。
3. 深色 360 `/notes/a-poster-three-meters/` 的「4 分钟 阅读」：worst 3.92 / median 6.61（阈值 4.5）。9 个采样点只有 1 个异常点，该点正好有一颗 Canvas 小星点；隐藏星空层后回到正常深色底色 `rgb(17,27,39)`，其余 8 个点正常。不是文本/底色配色问题。

有效文本样本的最低值：浅色为 4.59:1（360 宽的手记阅读时间），深色为 5.12:1；其余更小的示例标签也 ≥4.81:1。**设计过程中修掉的真问题是浅色主题的强调色与小号弱文字**：把浅色 `--ink-2` `#44515D → #303C48`、`--ink-3` `#4F5A65 → #3A4652`、`--accent` 与 `--focus` `#A63F1E → #933217`（以及对应 wash），随后重建重测，原浅色失败全部消失；深色主色板未改。检查的是最终 CSS 的合成结果，包括滚动后显现的区块与内联图片上的文字。

### 3.3 键盘与焦点

- 全站第一个 Tab 焦点是「跳到主要内容」skip link；按 Enter 后 hash 为 `#main` 且焦点到 `<main>`，可以继续按 Tab 到正文链接。
- 首页在普通动效下完整 Tab 巡检：应到的 24 个可聚焦元素全部到达（含主题按钮、3 颗星图上的链接），顺序符合 DOM，无焦点陷阱，每个焦点都在视口内、有可见 `:focus-visible` 焦点样式；星图链接用可见的 SVG 聚焦环。
- 其余 7 页在 `prefers-reduced-motion: reduce` 下逐一完整 Tab 巡检，焦点样式/视口/无隐藏焦点全部通过。
- 可交互元素都是原生 `<a>` / `<button>`；主题切换、计时器都用按钮并可 Space/Enter 操作。计时器状态通过可见文字与 `aria-live` 状态区域同步，环形进度是装饰。
- 没有自动播放的轮播、视频、滚动劫持或必须靠鼠标悬停才能访问的内容。

### 3.4 主题、时钟与动效

- 未选择过主题时跟随系统：系统深色→`rgb(7, 11, 21)`，系统浅色→`rgb(242, 236, 223)`；首次渲染前由内联 boot 脚本读取 `localStorage['es-theme']`，减少主题闪烁。
- 主题按钮可点击、Enter、Space 切换 night↔light，更新 `aria-label`（「切换到日间配色」/「切换到夜间配色」）、数据属性与 `meta name=theme-color`（`#070b15` / `#f2ecdf`）；选择写入 localStorage 并在 reload 后保留，系统主题变化不会覆盖已保存的选择；清除选择后重新跟随系统。全过程无控制台错误。
- 「上海此刻」用 `Intl.DateTimeFormat` 的 `Asia/Shanghai` 时区：把浏览器时区设成 America/New_York 后，显示的 `18:53:15` 与 UTC+8 实际时间一致，1.25s 后跳到下一分钟；`datetime` 也更新。禁 JS 时显示 `--:--` 占位，不冒充时间。
- 普通动效下：8 个 `[data-reveal]` 初始 opacity 0（不会遮挡无 JS/打印的阅读），逐段滚动后 8/8 获得可见类且 opacity 1；星空 Canvas 在约 450ms 两次像素快照不同（有缓慢闪烁）。没有滚动劫持。
- `prefers-reduced-motion: reduce`：8/8 初始可见、opacity 1、transform none；`scroll-behavior: auto`；transition 时长实测 1e-05s（0.01ms 的全局降级）；运行的动画数为 0；Canvas 两次快照相同（静态星空）；无报错。

### 3.5 「一小时」计时器（唯一有状态的工具）

完全在浏览器本地运行，不发送、不存储任务；离开页即复位（reload 回到 idle）。用 Playwright 键盘与假时钟验证：

- idle：`25:00`、按钮「开始 25 分钟」、状态「准备好了吗」；Space 开始 →「暂停」「正在计时」，1.5 秒后数字变小；
- Space 暂停 →「继续」「已暂停」，1.2 秒内数字冻结；Enter 继续再次走动；reset 回到 idle 25:00；
- 开始后把 `Date.now` 人为前移 1500000ms → 到点显示 `00:00` /「再来一轮」/「这一轮结束了」；再按 Space 回到新的 25:00 运行态；
- 全部状态切换可键盘操作，ring 随状态显示/隐藏，无控制台错误。这是一个明确标注的「一小时」示例项目演示，不是承诺会追踪你的学习时间。

### 3.6 JavaScript 关闭

- 首页仍可读：`html` 不挂 `.js` 类，8 个 reveal 全部 opacity 1，标题与正文可读，主题按钮隐藏（无法切换是预期的）；顶部可见 `<noscript>` 提示「JavaScript 已关闭：主题切换与『一小时』示例计时器暂不可用，页面其余内容仍可阅读」。
- `work/yixiaoshi/` 在无 JS 时，计时器的操作区、提示和假窗口控件被 `<noscript><style>` 隐藏，保留静态的 25:00 表盘插图与说明文字；正文可读。
- 说明：无 JS 下主题固定为默认的深色（仍随系统 `prefers-color-scheme` 的 CSS 规则）；字体、导航、所有文章、示例草图、前后篇链接不依赖 JS。

## 4. Lighthouse 与没做完的部分

- **Lighthouse 未取得分数**。本环境里 PATH 没有 `node`/`npm`；使用随运行时捆绑的 Node 24.22.3 + pnpm 24 尝试 `pnpm dlx lighthouse@12.6.1 --version`，120 秒超时；`curl -I -m20 https://registry.npmjs.org/lighthouse` 也超时，无法取得 CLI 包。没有导出的 Lighthouse JSON，因此这里不给出 Performance / Accessibility / SEO 分数，也不声称已满足「Seo≥90 / 性能≥85」。
- 替代证据是上列 406 项静态完整性审计、48 个上下文运行时扫描、32 个 axe 上下文、3076 条像素对比度采样与 104 项交互断言。它们能证明结构/标签/链接/对比度/主题/键盘等事实，不能替代 Lighthouse 的模拟节流性能分数。
- 建议上线后或本地有 Chrome 时，对实际 URL 跑一次 Lighthouse（移动端 + 桌面端），重点看 LCP 字体加载、CLS（字体尺寸已用 woff2 + 本地预载控制，但未实测 Lighthouse 指标）。若加上第三方字体、统计、图片或视频，务必重跑。
- 未做：Safari、Firefox 实机；真实读屏软件（NVDA/VoiceOver）朗读；真人可用性测试。自动化只能作为这些检查的补充。添加真实内容 / 图片 / 新文字后，颜色、换行与朗读顺序可能变化，请重新查看并尽量再跑 axe。

## 5. 与最终交付一起说明的占位

- 域名已设为真实的 GitHub Pages 地址 `https://evernightsky.github.io` 并重建；`og:url`、canonical、sitemap、feed、robots 与 JSON-LD 中的绝对 URL 随之改为该 origin。邮箱 `hello@example.com` 仍是保留示例。以后换域名时改 `content/site.json` 后必须重建。
- 三条项目（拾光、晚风放映、一小时）与两篇手记（为什么是今晚/为什么是星空、一张海报的三米视野）均为示例，页面有「示例」标签/横幅；关于页的社团、片单、经历及说明为排版示例。这些不能当作作者真实经历直接发布。
- 没有给资料的内容（真实获奖、客户、评价、学校名称、社交账号、照片）没有编造；代码里也没有评分、客户数、统计接口。
- 两个示例手记的日期、项目的年份/状态均为示例元数据；上线前替换。
- 站点无后端、无表单、无 Cookie / localStorage 除主题偏好 `es-theme`；联系为 `mailto:`，在任何地方都不存在「假提交成功」。

## 6. 部署上线复核（2026-12-27）

- GitHub 仓库 `EvernightSky/evernightSky.github.io` 的 `main` 已推送站点（首次部署 commit `15a9f4e9cee4119a9ca681de260d242e682812a37b19be4c63a105f63917f36c`）；推送后的 GitHub Pages build 状态为 `built`、`error` 为 null（42 秒完成）。仓库的 GitHub Pages Source 为 `main` / 根目录，`https://evernightsky.github.io/` 强制 HTTPS。
- 通过匿名 HTTPS 获取全部 37 个对外公共文件（8 个 HTML、6 个 woff2、4 份字体许可文本、7 张 OG JPG、CSS/JS、5 个图标、颗粒纹理、feed/sitemap/robots/manifest）：全部 HTTP 200，字节逐一与本地已提交文件相同。robots、sitemap、feed、canonical 与 OG URL 均使用 `https://evernightsky.github.io`。
- 请求不存在的地址得到 HTTP 404，响应体与自定义 `404.html` 完全一致（标题「404 · 星图之外｜长夜临空」，主句「这颗星还没有被点亮。」）。
- 用 Microsoft Edge（Playwright 无头，reduced motion）对线上做 7 个上下文的部署抽检：首页 1440 深色 / 360 浅色、`/about/` 768 深色、`/work/yixiaoshi/` 360 浅色、`/notes/why-this-site/` 1440 浅色、`/404.html` 360 深色，以及一个不存在的地址。正常页面的 HTTP 状态均为 200，0 console error、0 page error、0 失败请求；6 个字体面 loaded，图片无破损，`scrollWidth` 等于视口宽度，`data-ready=true`。在桌面首页点击主题按钮后 `data-theme=light` 且 `localStorage['es-theme']=light`；在「一小时」页点击开始后倒计时从 25:00 变为 24:59、状态「正在计时」。不存在的地址按预期 404，并产生浏览器对文档 404 的唯一一条资源加载日志——这是对 404 响应的正常记录，不是脚本错误。
- 这是部署后的抽样上线复核，不等同于重跑前述全部 406 项静态审计、48 个响应式上下文、32 个 axe 上下文、3076 条像素对比度采样或 104 项交互断言；也没有在线跑 Lighthouse，Lighthouse 的未取得分数与适用范围见上一节。
