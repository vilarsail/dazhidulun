---
name: dialogue-theater-page
description: Generate single-file interactive "dialogue theater" (对话流剧场) teaching HTML pages for classical Chinese texts written in question-answer argumentation form (问答体/论辩体：释论、论疏、语录、章句之属，如《大智度论》《中论》式文本，可含白话对照与词语注释). Use whenever the user wants a teaching or self-study web page for such a classic (even for a single 卷/章/品), wants to visualize 问曰/答曰 voices, 复次 chains, nested debate rounds, or mentions 对话流剧场/教学页/读经页/经典学习网页. NOT for definition-taxonomy treatises (定义分类型，如《瑜伽师地论》——那是思维导图式的领域) or pure narrative sutras.
---

# 对话流剧场：问答体古文教学页

把「问曰…答曰…复次…」式论辩文本变成自包含 HTML（无外部依赖，双击即开）：
六种声部分层着色、复次链进度轨、辩诤回合卡、问卡、领读注、术语弹卡、
白话对照、全书地图。

**产出粒度铁律：一卷（章/品）一页**——`study/N.html` 一页一卷。
「自包含」指单页无外部依赖，**绝不是**把多卷内容合并进同一个 HTML：
合并页体积失控、各卷术语表互相污染、阅读进度与侧栏定位无法独立工作。
多卷任务（如「把 2 到 10 卷都做了」）见第 2.5 节，必须逐卷出页 + 目录页。

## 0. 先判定适用

- **适用**：文本以问答推进（问曰/答曰、或「难曰/通曰」「论曰/释曰」等变体），
  论证呈「一大问 → 多重并列理由（复次/又一/再者）」或「多轮攻防」结构。
- **不适用**：定义—分类体系型（概念表、法门目录）→ 建议思维导图式页面；
  纯叙事型（本生故事、因缘经）→ 建议故事地图/时间线式页面。拿不准时先通读再做。
- 输入最好是「原文 + `> 白话` 逐段对照」的 markdown（本项目 split/ 目录即此格式），
  外加 `① 术语　释义` 式注释文件；没有白话和注释也能做（相应交互自动退化）。

## 1. 通读与结构分析（先于一切设计）

通读目标卷/章全文，然后跑统计验证直觉：

```bash
f=split/1.md
grep -o "问曰" $f | wc -l      # 问的密度
grep -o "复次" $f | wc -l      # 并列理由密度
grep -o "譬如" $f | wc -l      # 譬喻密度
grep -c "^【经】" $f           # 经文 lemma 数（释论型文本）
```

回答四个问题并写进页面文案：① 大问有几个、各自铺成几重因缘；② 哪些位置是
嵌套攻防（答中再起问）；③ 故事/偈颂/引文分布在哪；④ 读者会在哪里迷路。

## 2. 标注语义层（本 skill 的核心价值，机械解析替代不了）

复制模板并改语义层（模板内所有「◆ 每卷重写」处）。**每次都从本 skill 的 assets
复制全新模板**，不要复制其他卷用过的旧脚本，避免携带上一卷的语义残留：

```bash
# $SKILL_DIR 指本 skill 所在目录，如 .claude/skills/dialogue-theater-page
# （客户端未注入该变量时，按实际安装路径手工替换即可）
cp "$SKILL_DIR/assets/build_template.py" build_N.py
python3 build_N.py split/N.md split/N.notes.md study/N.html
```

语义层数据结构（锚点=段首 6–15 字，必须截在该段首个术语角标之前）：

| 结构 | 形式 | 用途 |
|---|---|---|
| `CHAIN` | [(标签, 锚点, 领读), …] | 一大问下的并列理由链；渲染左侧编号轨+侧栏 |
| `ROUND_GROUPS` | [(组名, [(锚点, 回合题, 领读), …], 组止点), …] | 嵌套攻防切成回合；组内回合自动接续 |
| `STORIES` | [(起锚点, 止锚点), …] | 故事/对话区间，止点允许落在段中 |
| `PREF_LEADS` | {锚点: 领读} | 序/导言内插的领读注 |
| `NANnan` | {问锚点, …} | 区分「论主设问」与「他宗问难」（虚线边+「问难」签） |
| qcard 规则 | 自动：每个以「问曰」起头的回合首块 + 手工节开篇集 | 问题升级为带「问」章的问卡 |

领读（一句预告本单元形状/结论）是教学质量所在：宁可短，不可缺；
描述性内容写成「问…—答…」式总结最佳。每个大节还应有节级导语、
读毕区写「带走三件事 + 自测三问」。

## 2.5 多卷任务（「把 N 到 M 卷都做了」）

逐卷串行执行第 2–3 步，**一卷通过全部校验后才能开始下一卷**：

- 每卷独立产出：`build_N.py` + `study/N.html`。语义层可以选择外置为
  `study/sem_N.json`（一卷一个文件，构建脚本读它），但无论哪种形态，
  **构建必须一卷一跑、输出必须一卷一页**。
- 明确禁止：多卷共用一次渲染；把多卷内容写进同一个 HTML；一个 sem 文件
  装多卷语义。（历史教训：曾把卷 2–10 合并成 1.2MB 单页，术语表与进度全部失效。）
- 全部完成后生成 `study/index.html` 目录页：复用百卷地图签条（已生成卷高亮
  且可点击），下方每卷一张链接卡（卷号、品名、大问数、故事数一行摘要）。
- 单个会话建议 ≤3 卷：语义层标注质量随批量明显下降；更多卷拆到多个会话做，
  靠 sem_N.json 资产保持跨会话连续性。
- 可用子代理并行加速，但**同时运行的子代理 ≤2**，且每个子代理一次只做 ≤3 卷、
  内部仍严格一卷一跑一验；HTTP 服务器共用一个端口（GET 并发无冲突），
  只有确认无人监听时才启动，绝不各自绑第二个端口或合并渲染。

## 3. 生成与程序化校验

脚本自带断言（锚点找不到会报错退出）。生成后必须核验：

```bash
python3 build_N.py split/N.md split/N.notes.md study/N.html
# 输出应为 无译文块=0；再查：
grep -o 'class="qcard has-trans"' study/N.html | wc -l   # 问卡数
grep -o 'class="rail"' study/N.html | wc -l               # = 链条数
grep -o 'class="rtag"' study/N.html | wc -l               # = 回合数
# 容器配平检测（权威检查，必须 0/0）：
python3 - <<'PY'
from html.parser import HTMLParser
class DivChecker(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth = 0; self.extra = 0
    def handle_starttag(self, tag, attrs):
        if tag == 'div': self.depth += 1
    def handle_endtag(self, tag):
        if tag == 'div':
            if self.depth: self.depth -= 1
            else: self.extra += 1
c = DivChecker(); c.feed(open('study/N.html', encoding='utf-8').read())
print('未闭合div:', c.depth, '多余闭合:', c.extra)
PY
```

注意：**勿用正则 token 栈模拟回合嵌套**——段落闭合也输出 `</div></div>`，
token 计数会假阴性（配平了也可能嵌套）。嵌套正确性由模板 open-stack 版
`emit_range` 保证；浏览器端再用 DOM 复核（第 4 步）。

任何一项不符 → 检查锚点（最常见原因：锚点跨过了术语角标、或该段被
问答切分改写了段首）。切分规则见模板 `split_qa_pairs`：合写的问答段在
`问曰：/答曰：` 处切开，译文按 `问：/答：` 逐一对位，数量不符则整段译文
挂给每个片段——绝不允许出现无译文的段。

## 4. 浏览器验证（必做）

```bash
python3 -m http.server 8765 --directory study
```
（放后台运行：支持 `&` 的 shell 直接加 `&`；不支持的客户端用其后台任务/新终端机制。
页面本身自包含，也可直接以 `file://` 打开，HTTP 服务仅用于避免个别浏览器的本地文件限制。）

用浏览器打开后逐项验证，截图至少三区（扉页+地图 / 链条区 / 回合区）：

1. **交互四项**：白话总开关、点段展开译文、点术语角标弹注释、侧栏滚动定位高亮；
2. **点击隔离回归**（曾出过 bug）：点术语时段落译文**不得**同时开合——
   实现上段落开关监听器开头必须有 `if(e.target.closest('.term'))return;`；
3. **回合嵌套回归**（曾出过 bug）：浏览器 DOM 检查
   `document.querySelectorAll('.round .round').length === 0`
   （回合容器内不得再嵌回合）；
3. **截图时机**：页面是 smooth scroll，程序截图前用
   `scrollIntoView({behavior:'instant'})` 并等 ~500ms，否则截到的是半途画面。

视觉标准与字号阶梯见 `$SKILL_DIR/references/design-system.md`（改动 CSS 前先读它）。

## 5. 实现层已踩过的坑（改模板前必读）

- **译文丢失**：原文与 `> 译文` 之间隔有空行——解析器必须跳空行再收译文。
- **锚点被角标阻断**：`十二因缘㉝甚深` 里锚点不能横跨 ㉝；同理「结使⑱病」。
- **回合容器状态**：分节渲染时回合开/闭状态不能跨调用共享——每次调用
  按本节范围过滤回合列表（模板 `emit_range` 已实现）。
- **两个 document 级 click 监听器互不隔离**：`stopPropagation` 拦不住同级
  监听器，必须用 `closest('.term')` 早退（见第 4 步回归项）。
- **回合容器嵌套（引擎级 bug，曾发生）**：关闭检查若只看「队头下一个回合」
  （`while lr[k].end <= i: close; k+=1`），回合 open 后指针前移，**已开回合的
  end 永不再被检查**——前回合 `</div></div>` 不输出，后续回合嵌套进其容器，
  且总数配平使 grep 校验看不出来。正确做法是「已开栈」：开启时压栈，每段先
  `while open_stack and lr[open_stack[-1]].end <= i: close; pop`，范围末尾清栈；
  并对 lr 断言「start 单调且 start<end」fail fast。模板已实现，勿回退。
- **百卷地图「当前卷」高亮**：禁止用追加在签条末尾的装饰条表示当前卷（会在
  错误位置亮红签）；必须给当前卷的签条本身加 `.on` 类（模板 HERE 变量实现）。
- **容器校验只信 HTMLParser div 配平**：正则 token 栈模拟会把段落闭合输出的
  `</div></div>` 一并计入 token，产生假阴性——配平了也可能嵌套；嵌套由模板
  open-stack `emit_range` 保证，浏览器端用 `.round .round` DOM 复核。
- **class 拼接空格**：`f'v-{voice}{kind}'` 这类拼接，kind 必须自带前导空格
  （`' nan'`），否则拼出 `v-qnan`，CSS `.v-q.nan` 永不命中且不报错。qcard 同理。
- **对话轮换守卫**：`问曰：/答曰：` 只有在段首或紧邻句末标点
  （`。？！；：”`，模板 PUNCT_TURN）后才允许切分——否则「摩犍提**问曰：**」
  「尔时……以偈**答曰：**」里的行文标记会被误切成碎片；`mark_inline` 高亮同守卫。
- **段尾悬挂标记**：段落以「……。问曰：」结尾（标记后无内容）时，须把标记
  移挂到下一块开头，否则出现只有标记没有正文的问题段。
- **轨总数用 CHAIN_TOTAL**：rail 标题「因缘 n/总数」的总数必须由
  `CHAIN_TOTAL = len(链列表)` 计算，复制旧脚本改卷时硬编码数字必错。
- **段尾粘连小节标题**：有的卷小节标题粘在上一段末尾（如「……四众义释论第七」），
  锚点找不到先查这种情形，必要时人工拆段。
- **经论交替卷**：`【经】/【论】` 标记 → divider 分隔条；紧随的短经文（≤60 字）
  出经文卡 lemma-card，长经文用 v-jing 声部；手工经文卡之后记得复位 jing_next。
- **孤立的 `问曰：` 单独成行**：解析时并入下一块。

## 6. 交付

输出单文件 `study/N.html` + 生成脚本入库（语义层即教学资产，可复审修订）。
向用户说明：数据来源（split/N.md、N.notes.md）、语义层是手工标注可校对、
以及可调的密度参数（链条/回合/问卡/领读都能整体开关或缩减）。

## 7. 跨客户端兼容说明（Claude Code / Trae / Cursor 等）

- 本 skill 只依赖 `python3` 与浏览器，不使用任何客户端专有工具名，各端行为一致。
- `$SKILL_DIR` 是本 skill 安装目录的约定写法，并非所有客户端都会注入该环境变量：
  支持 `.claude/skills` 的客户端通常可直接使用 `.claude/skills/dialogue-theater-page`
  这一相对/绝对路径；也可在命令前先 `SKILL_DIR=$(cd "$(dirname ...)" && pwd)` 自行赋值。
- 前台命令示例中的 `&` 后台写法并非所有 agent shell 都支持：可改用客户端提供的
  后台任务/新终端机制；页面自包含，也可直接 `file://` 打开验证。
- 第 2.5 节提到的子代理并行属可选优化：客户端不支持子代理时，改为串行逐卷执行，
  仍遵守「一卷一跑、一卷一页」与「单会话 ≤3 卷」的限制。
- frontmatter 仅保留 `name` / `description` 两个通用字段，避免某些客户端因未知字段
  拒绝加载。

