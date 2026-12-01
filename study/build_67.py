#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十七 · 叹信行品之余 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/67.md')
NOTES = os.path.join(ROOT, 'split/67.notes.md')
OUT = os.path.join(ROOT, 'study/67.html')

sys.argv = ['build_67.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷十五重推进 ----------------
CHAIN_TOTAL = 15
CHAIN = [
    ('大功德成就', '须菩提白佛言：“希有',
     '为一切众生行般若——非亲非故、无所贪利而勤苦，故名大功德；云何具足？不见色增相减相。'),
    ('不见诸法·具足修行', '“如是，菩萨摩诃萨具足',
     '不见是法非法、三世善恶、三界六度——诸法无相，是名具足修行般若。'),
    ('住不可思议则不具足', '知色是不可思议',
     '知色不可思议而住其中，即是取相——取不可思议相故，不具足般若。'),
    ('云何为久行', '云何菩萨摩诃萨久行六波罗蜜',
     '不分别色相色性、不分别三界六度十八不共法——是名久行六度种善根、亲近供养诸佛。'),
    ('没大海·谁当信解', '须菩提是时惊喜',
     '不可思议亦不可思议——须菩提于般若中不得依止如没大海；佛答：久行四久，信心牢固。'),
    ('相与性：异与不异', '或性相异，如见烟知火',
     '相积习成性；性相或异（烟非火）或不异（热是火相亦是火性）——地坚相何以言性。'),
    ('多有留难·当疾书写', '若欲书是般若波罗蜜时',
     '说般若时多有留难：书、读、诵、说、行，皆应疾疾成就，不欲令诸难起。'),
    ('佛力与十方佛护', '谁力故，令恶魔不能留难',
     '是佛力故、亦是十方现在诸佛力故，恶魔不能留难——法应尔，无能作留难。'),
    ('大能破小', '是故佛说：“恶魔虽欲留难',
     '离欲胜贪、慈悲胜瞋、智胜无智——般若真智慧力大，魔事虚诳；得其气分，魔不能坏。'),
    ('佛眼所摄天眼', '答曰：天眼有二种',
     '天眼二种：佛眼所摄者见三世无限无量；法眼入佛眼但见诸法，慧眼但见毕竟空。'),
    ('慧眼不观众生', '答曰：慧眼无相利故',
     '慧眼常与空无相无作相应，不中观众生；五众和合假名众生——为世谛故说，非第一义。'),
    ('般若南传北传', '佛般涅槃后，当至南方国土',
     '般若涅槃后南传→西传→北传，如日月五星右绕须弥——北方当作佛事，我法盛时无有灭相。'),
    ('北方作佛事·二种人', '是中说因缘：佛在时能断众疑',
     '佛灭五百岁正法渐灭，佛事转难；利根读诵、钝根书写——二种人久久皆当得度。'),
    ('大心·大施·大果报', '“大心”者，一切众生心',
     '所为心大，所受六尘亦大：大施→大善根→大果报；愿生他方佛前，闻深般若开化众生。'),
    ('吝法之戒', '若吝惜法，则常生边地',
     '为众生说法示教利喜令住六度，转身易得深经；吝惜法则常生边地无佛法处。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('相性之辩', [
        ('问曰：地是坚相',
         '地是坚相，何以言「性」？',
         '答：相积习成性——如人日习瞋恨成恶性；烟是火相而非火，热是火相亦是火性。'),
    ], '此中佛说因缘'),
    ('佛眼之辩', [
        ('问曰：为以天眼见',
         '天眼？佛眼？云何说佛眼见？',
         '答：天眼二种——佛眼所摄者见三世无限无量；法眼入佛眼但见诸法，慧眼但见毕竟空。'),
        ('问曰：佛眼所摄天眼',
         '佛眼所见是实是虚妄？',
         '答：佛眼所摄皆是实——众生于涅槃是虚妄，非于世界所见是虚妄。'),
        ('问曰：若尔者，何以不以佛眼',
         '何以不以慧眼见众生？',
         '答：慧眼无相利故，不中观众生；五众和合假名众生——为世谛故说，非第一义。'),
        ('问曰：未来世未有',
         '未来未有，云何眼见？',
         '答：如念力忆过去；般若中三世无分别——若见现在，过去未来亦应见。'),
        ('问曰：北方末法',
         '末法罪恶人，佛何以见知念？',
         '答：佛大悲彻骨髓；佛观是法末后炽盛，是人涅槃后佐助佛法——边地闻经能信，是为难有。'),
    ], '是人信解相大'),
]

PREF_LEADS = {}
STORIES = []
CUES = ()
# 真疑难：标「问难」
NANnan = {
    '问曰：为以天眼见', '问曰：佛眼所摄天眼',
    '问曰：未来世未有', '问曰：北方末法',
}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 122, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
_chain_prev = -1
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    assert i > _chain_prev, f'链锚点非单调: {anchor} @ {i}'
    _chain_prev = i
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    e = gend if isinstance(gend, int) else idx(gend)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else e
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {s for s, _, _, _, _, _ in ROUND_SPANS
         if BLOCKS[s]['orig'].startswith('问曰：')}
assert len(QCARD) == 6, f'问卡数异常: {len(QCARD)}'

CAPTION = {0, 1, 2}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has = ' has-trans' if t else ''
    is_nan = voice == 'q' and b['orig'].startswith(tuple(NANnan))
    kind = ' nan' if is_nan else ''
    vtag = '问难' if is_nan else VOICE[voice]
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card(b):
    inner = bt.termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def emit_range(s, e, covered):
    lr = [r for r in ROUND_SPANS if s <= r[0] <= e]
    assert all(b2[0] >= a[1] for a, b2 in zip(lr, lr[1:])), '回合区间重叠'
    k = 0
    jing_mode = False
    jing_first = False
    open_stack = []
    for i in range(s, e + 1):
        b = BLOCKS[i]
        o = b['orig']
        o0 = o.lstrip('◎')
        while open_stack and lr[open_stack[-1]][1] <= i:
            H.append('</div></div>'); open_stack.pop()
        while k < len(lr) and lr[k][0] == i:
            _, _, gname, lab, lead, rno = lr[k]
            H.append(f'<div class="round"><div class="rtag"><span class="rg">{gname}</span>'
                     f'<span class="rl">回合 {rno} · {lab}</span>'
                     + (f'<em class="rn">{lead}</em>' if lead else '')
                     + '</div><div class="rbody">')
            open_stack.append(k); k += 1
        if o0.strip() == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0.strip() == '【论】':
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if jing_first and len(o0) <= 60 and '造' not in o0[:6]:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            jing_first = False
            covered.add(i); continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note))
        covered.add(i); RENDER_LOG.append((i, 'seg'))
    while open_stack:
        H.append('</div></div>'); open_stack.pop()

H = []
RENDER_LOG = []

# ---------------- 章节结构 ----------------
def chat(s, e):
    return sum(len(BLOCKS[i]['orig']) for i in range(s, e + 1))

def zishu(s, e):
    n = chat(s, e)
    return f'约{n // 1000}千字' if n >= 1000 else f'约{n}字'

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].strip() == '【论】']
assert jing_mk == [3, 34, 75, 105], f'经标记异常: {jing_mk}'
assert lun_mk == [12, 46, 88, 110], f'论标记异常: {lun_mk}'
assert BLOCKS[121]['orig'].strip() == '大智度论卷第六十七'

SEC_BOUNDS = [(0, 11), (12, 33), (34, 45), (46, 74), (75, 87), (88, 104), (105, 109), (110, 120)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 120
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert all(a < b2 for a, b2 in SEC_BOUNDS), '章节起点须单调递增'

SECTIONS = [
    ('壹', '经一 · 具足修行般若', '经文 · 八段',
     '须菩提叹菩萨大功德成就，问云何具足修行般若。佛答：不见色增相减相、'
     '不见是法非法三世善恶、乃至不见一切种智——诸法无相，是名具足。'
     '须菩提叹「不可思议」，佛更进一层：住不可思议中，反不具足。'),
    ('贰', '论释一 · 具足相与不可思议', zishu(*SEC_BOUNDS[1]) + ' · 一番问答',
     '龙树释具足相：分别诸法皆是邪见相，如大海百川同为一味。'
     '须菩提「谁当信解」之问——佛答久行六度、久种善根、久供养诸佛、久随善知识，'
     '信心牢固能信；又辨相与性之异同，末释珍宝聚与清净聚。'),
    ('叁', '经二 · 留难与佛力护持', '经文 · 十一段',
     '说般若时多有留难——书、读、诵、说、行皆应疾疾成就。'
     '舍利弗问谁力故魔不能留难？佛答：是佛力、亦是十方现在诸佛力；'
     '诸佛皆识、皆以佛眼见之，供养功德终不堕恶道、终不远离诸佛。'),
    ('肆', '论释二 · 佛眼五问', zishu(*SEC_BOUNDS[3]) + ' · 五回合攻防',
     '珍宝多有贼出，般若即大珍宝故多有留难。然大能破小——魔事虚诳，'
     '般若气分在身则魔不能坏。随后五问连发：天眼佛眼之别、佛眼所见虚实、'
     '慧眼何以不观众生、未来云何眼见、末法罪恶人佛何以见念。'),
    ('伍', '经三 · 般若南传北传', '经文 · 十三段',
     '授记之路线图：佛涅槃后般若先至南方，从南方转至西方，从西方转至北方——'
     '如日月五星右绕须弥。北方当作佛事：我法盛时，无有灭相。'
     '佛与十方诸佛皆以佛眼见之、称誉赞叹。'),
    ('陆', '论释三 · 北方当作佛事', zishu(*SEC_BOUNDS[5]),
     '龙树释南传之由与北方之胜：北方雪山冷，药草杀毒、米谷不令三毒大发，'
     '众生柔软信根有力。心通达不惊不怖相：无量世亲近诸佛、世世咨问般若——'
     '如然一灯展转皆然；烦恼薄故魔不能沮坏。'),
    ('柒', '经四 · 立誓愿与得深经', '经文 · 四段',
     '是善男子于我前及过去诸佛前立誓愿：行菩萨道时度无数众生令发菩提心——'
     '我知其心而随喜。所为心大，所受六尘亦大；一心勤求，当得应六波罗蜜深经。'),
    ('捌', '论释四 · 大心大施与吝法之戒', zishu(*SEC_BOUNDS[7]),
     '龙树释「大心」：杂福德作福生疑，清净福德得上妙五欲能尽意用——'
     '遇善知识闻法则着欲心息，内外所有布施无所爱惜。末示得经之因：'
     '为众生说法示教利喜——转身易得深经；吝惜法，则常生边地无佛法处。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十七 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">叹信行品之余 — 具足修行 — 留难与佛力护持 — 般若南传北传 — 吝法之戒</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十七：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 67
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十七</b>（叹信行品之余）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>〈叹信行品〉之余，两件事：<b>具足修行</b>——不见增减、不住不可思议，才是圆满行般若；<b>留难与护持</b>——般若是大珍宝故多有「贼」，但佛与十方诸佛以佛眼护念书持行者。末以<b>般若南传西传北传</b>的授记收束：「北方当作佛事」。</p>
  </div>
  <div class="icard">
    <h3>读「佛眼五问」</h3>
    <p>第四节是本卷的攻防高潮：天眼还是佛眼？所见是实是妄？慧眼何以不见众生？未来未有云何眼见？末法罪恶人佛何以见念？——五个问难层层递进，答案都落在「<b>世谛与第一义</b>」的分际上。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（45–75 分钟）</h3>
    <p>① 经一「具足修行」（10 分钟）→ ② 论一：没大海之问与相性之辨（15 分钟）→ ③ 经二「疾书疾行」与佛力护持（10 分钟）→ ④ <b>佛眼五问</b>精读（20 分钟）→ ⑤ 南传北传授记与吝法之戒（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">不见增减是具足</div><div class="sub">住不可思议亦是着</div><div class="tap">点击展开</div></div>
    <div class="back">不见色增相减相、不见是法非法——诸法无相，是名具足修行般若；但若知「不可思议」而住其中，即取不可思议相，反不具足：空亦复空，能所双遣。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">珍宝多有贼</div><div class="sub">大能破小 · 佛力护持</div><div class="tap">点击展开</div></div>
    <div class="back">世间以珍宝故多有贼出，般若即大珍宝故多有留难；然般若真智慧力大、魔事虚诳，得其气分魔不能坏——书持行者是佛力、十方佛力所护，法应尔。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">北方当作佛事</div><div class="sub">般若南传西传北传的授记</div><div class="tap">点击展开</div></div>
    <div class="back">般若如日月五星右绕须弥，东→南→西→北；北方雪山冷故三毒不发、信根有力，佛灭五百岁正法渐灭时，般若在北方当作佛事——「我法盛时，无有灭相」。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="不见色增相减相、不见是法非法三世善恶三界六度——诸法无相故具足；但住「不可思议」中即是取相，反不具足：不可思议亦不可思议。"><b>问一</b>云何具足修行般若？知道了不可思议还不行吗？</div>
  <div class="qz" data-a="天眼二种：佛眼所摄者见三世众生无限无量，是实——众生于涅槃是虚妄，非世界所见虚妄；慧眼常与空无相无作相应，不中观众生：五众和合假名众生，为世谛故说。"><b>问二</b>众生虚诳，佛云何以佛眼见之？</div>
  <div class="qz" data-a="为众生说法示教利喜、令住六波罗蜜，开佛道之业果报故，转身易得深经；若吝惜法，则常生边地无佛法处——灯灯相然，吝法则灯灭。"><b>问三</b>「应六波罗蜜深经」有得有不得，何以故？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十八</b>　〈魔事品〉第四十六。书持般若时种种魔事现前：经卷卷卷无记号、人共离间、法师疲厌——留难的详细清单与自识之方，将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd67-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/67.md 双语对勘版与 split/67.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十七</div>',
              FOOT, count=1, flags=re.S)

# ---------------- 组装 ----------------
H.clear()
covered = set()
H.append(HEAD)
H.append(MAP)
H.append(INTRO)

for k, (num, title, meta, lead) in enumerate(SECTIONS):
    s, e = SEC_BOUNDS[k]
    H.append(f'''<section class="chapter" id="sec-{k}">
<div class="ch-head"><span class="num">{num}</span><h2>{title}</h2><span class="meta">{meta}</span></div>
<p class="lead">{lead}</p>''')
    emit_range(s, e, covered)
    if k == len(SECTIONS) - 1:
        H.append('<div class="caption">大智度论卷第六十七'
                 '<span class="ctrans">《大智度论》第六十七卷</span></div>')
        RENDER_LOG.append((121, 'caption'))
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split(' · ')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(121)
import collections as _c
_cnt = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(122)) - set(_cnt)) and not [i for i, n in _cnt.items() if n > 1], \
    f'段落未覆盖或重复: {sorted(set(range(122)) - set(_cnt))}'
assert sorted(i for i, _ in RENDER_LOG) == list(range(122)), '有段落未落盘'
assert covered == set(range(122)), f'段落覆盖异常: 缺 {sorted(set(range(122)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)

# div 配平自检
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
_dc = DivChecker(); _dc.feed(out_html)
assert _dc.depth == 0 and _dc.extra == 0, f'div 配平异常: 未闭合{_dc.depth} 多余{_dc.extra}'

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
