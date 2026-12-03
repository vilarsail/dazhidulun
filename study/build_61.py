#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十一 · 随喜回向品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/61.md')
NOTES = os.path.join(ROOT, 'split/61.notes.md')
OUT = os.path.join(ROOT, 'study/61.html')

sys.argv = ['build_61.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷十一重推进 ----------------
CHAIN_TOTAL = 11
CHAIN = [
    ('随喜福德：不劳身口', '“随喜福德”者，不劳身',
     '见他修福而心生欢喜，不劳身口便得福德——全卷立宗于此。'),
    ('福德是菩萨根本', '复次，福德是菩萨摩诃萨根本',
     '人王、天王乃至佛果皆从福德生；先立福德的价值。'),
    ('无所得故，胜二乘', '“无所得故”者，义如先说。',
     '二乘为自调、自净、自度；菩萨为度一切众生，故随喜福德最上。'),
    ('毕竟空难问', '尔时，须菩提以毕竟空',
     '须菩提反将一军：过去佛久灭，随喜所念还真实吗？'),
    ('心如铁入炉', '释曰：弥勒意：以诸法甚深',
     '凡夫心刚强，闻空即着空；久修者心调柔，方能不坏法相而回向。'),
    ('新发意亦能正回向', '尔时，释提桓因',
     '帝释担心新学惊怖；须菩提答：利根加善知识，新发意也能行。'),
    ('取相即堕颠倒', '“复次，若菩萨摩诃萨随喜福德，知随喜福德自性离',
     '不取相则正，取相则想、心、见三重颠倒。'),
    ('杂毒食之喻', '“如是回向，若有得、取相回向',
     '取相回向如美食杂毒：初尝甘美，毒发受苦，终不疾至佛道。'),
    ('不系三界，法本无生', '“复次，求佛道善男子、善女人行般若波罗蜜时',
     '色不系三界故非三世摄；无生则无法，无法中无可回向。'),
    ('佛赞与校量', '尔时，佛赞须菩提',
     '三千世界众生行十善，不及无著回向一念；佛赞须菩提「为作佛事」。'),
    ('最上随喜：与解脱等', '佛言：“若善男子、善女人念过去、未来、现在诸法',
     '以诸法实相随喜：不取不舍、不生不灭，与解脱等，故名最上。'),
]

# ---------------- 语义层：辩诤回合 ----------------
# (组名, [(锚点, 回合题, 领读), ...], 组止点[anchor 或 block 索引])
ROUND_GROUPS = [
    ('经初问答', [
        ('尔时，慧命须菩提白弥勒菩萨言',
         '取相回向，能如所念得果否？',
         '弥勒直答：取相则不得如所念。'),
        ('须菩提语弥勒菩萨：“若诸缘',
         '无所有而取相，岂非颠倒？',
         '须菩提反诘：缘、事本无所有，取相回向岂不堕四倒？'),
    ], 8),
    ('度生之辩', [
        ('问曰：实不度一切众生',
         '既未实度，何以言「度一切众生故胜」？',
         '答：佛力能度，众生缺和合因缘；如大火常能烧，待薪近则烧。'),
    ], '尔时，须菩提以毕竟空'),
    ('随喜之辩', [
        ('问曰：求佛道者，何以不自作功德',
         '何必随喜他人的功德？',
         '答：菩萨以方便力，于他勤劳所作功德起随喜，福德胜自作。'),
    ], '复次，是随喜福德，即是实福德'),
    ('颠倒之辩', [
        ('问曰：见为诸颠倒本',
         '见是颠倒之本吗？',
         '答：生时想→心→见，断时先断见；学人未离欲，但余想、心二倒。'),
    ], '颠倒体皆是见相'),
    ('新发意惊怖之问', [
        ('尔时，释提桓因',
         '新发意闻此深空，能不惊怖吗？云何回向？',
         '须菩提答：不著般若、多信解诸空、随善知识，闻魔事不增不减。'),
        ('尔时，弥勒菩萨语须菩提：“若新发意菩萨摩诃萨念诸佛',
         '随喜已，云何不堕三颠倒？',
         '答：不生佛想、僧想、善根想，心亦不生想，则不倒；取相即倒。'),
    ], 79),
    ('新发意之辩', [
        ('问曰：“新发意菩萨闻是事',
         '此义前已问答，何故再问？',
         '答：前说可为不退转及久行者说；今明利根加善知识，新发意亦堪正回向。'),
    ], '须菩提欲成弥勒所说'),
    ('初心后心之辩', [
        ('问曰：初心、后心，是生灭相',
         '菩提在未来，云何也言「尽灭」？',
         '答：入无常门、到法性中；说诸法实相是尽，非说尽即无常。'),
    ], '复次，非正非邪回向'),
    ('取相之辩', [
        ('“若菩萨摩诃萨行般若波罗蜜时，取诸佛、善根相',
         '取相回向，算不算回向？',
         '经：不名为回向，堕三颠倒；不取相才是真回向。'),
        ('尔时，弥勒菩萨问须菩提',
         '云何不取相而能回向？',
         '须菩提答：应学般若方便力；福德离般若，不可回向。'),
    ], '“如是回向，若有得、取相回向'),
    ('最上随喜之辩', [
        ('尔时，须菩提白佛言：“世尊！世尊说',
         '何故名随喜「最上、无与等」？',
         '佛答：以诸法实相随喜——不取不舍、不生不灭，与解脱等。'),
    ], '“复次，须菩提！求佛道善男子'),
    ('天众来会之问', [
        ('问曰：欲界中二处天及梵天王',
         '何以此二天来者多、余四天少？',
         '答：依地近佛、五欲较薄故多来；兜率有补处菩萨说法故不来。'),
    ], '问曰：先种种因缘说正回向'),
    ('正回向重问', [
        ('问曰：先种种因缘说正回向',
         '正回向已是最上，何故再问？',
         '答：前广今略：入诸法实相、不分别不坏法性，即最上回向。'),
    ], '问曰：六波罗蜜等诸法各各相'),
    ('解脱等之辩', [
        ('问曰：六波罗蜜等诸法各各相',
         '六度各各相，云何皆与解脱等？',
         '答：慧眼观诸法虚妄，唯涅槃实；有为解脱随无为，故名为解脱。'),
    ], '佛是中分别说'),
]

PREF_LEADS = {}
STORIES = []
NANnan = set()
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 178, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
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

QCARD = {idx('问曰：实不度一切众生'), idx('问曰：求佛道者，何以不自作功德'),
         idx('问曰：见为诸颠倒本'), idx('问曰：“新发意菩萨闻是事'),
         idx('问曰：初心、后心，是生灭相'), idx('问曰：欲界中二处天及梵天王'),
         idx('问曰：先种种因缘说正回向'), idx('问曰：六波罗蜜等诸法各各相'),
         idx('尔时，弥勒菩萨问须菩提'), idx('尔时，须菩提白佛言：“世尊！世尊说')}

CAPTION = {0, 1, 2, 177}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has = ' has-trans' if t else ''
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{has}"{attrs}>{rail}'
            f'<span class="who">{VOICE[voice]}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="qcard has-trans"><span class="qk">问</span>'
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
        if o0.startswith('【经】'):
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0.startswith('【论】'):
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

s0 = 0
s1 = idx('释曰：先七品中') - 1
s2 = idx('弥勒菩萨语须菩提：“若诸菩萨摩诃萨久行') - 1
s3 = idx('释曰：弥勒意') - 1
s4 = idx('尔时，释提桓因') - 1
s5 = idx('问曰：“新发意菩萨闻是事') - 1
s6 = idx('“复次，若菩萨摩诃萨知所起福德离五众') - 1
s7 = idx('释曰：“所起福德离五众') - 1
s8 = idx('◎【经】')
s9 = idx('释曰：菩萨应作是念') - 1
assert s0 == 0 and s1 == 8 and s2 == 55 and s3 == 60 and s4 == 70
assert s5 == 79 and s6 == 103 and s7 == 116 and s8 == 135 and s9 == 157

SEC_BOUNDS = [(s0, s1 - 1), (s1, s2 - 1), (s2, s3 - 1), (s3, s4 - 1), (s4, s5 - 1),
              (s5, s6 - 1), (s6, s7 - 1), (s7, s8 - 1), (s8, s9 - 1), (s9, 176)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 176
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'

SECTIONS = [
    ('壹', '卷首 · 随喜回向品第三十九', '经一 · 四段',
     '本卷接着〈随喜回向〉。弥勒先立总纲：菩萨以心随喜一切众生与诸佛的福德，'
     '并以无所得心回向菩提；一开口便埋下全卷争点——既然诸法毕竟空，所随喜的过去佛'
     '与所回向的菩提，究竟可不可得？'),
    ('贰', '论释一 · 随喜福德为何最胜', zishu(*SEC_BOUNDS[1]) + ' · 三次问答',
     '龙树先解「随喜」：不劳身口，只以心见他修福而生欢喜。福德是菩萨根本，能满所愿；'
     '再以「自调、自净、自度」对辨二乘与菩萨，末以须菩提的毕竟空难问收束。'),
    ('叁', '经二 · 久行六度，方能无相回向', '经二 · 四段',
     '弥勒给出分水岭：久行六波罗蜜、多供养诸佛、善学自相空法者，能不取相而回向；'
     '取相则「不名回向」。这般深义，只对不退转与久行者说。'),
    ('肆', '论释二 · 心如铁入炉', zishu(*SEC_BOUNDS[3]) + ' · 二复次',
     '凡夫心刚强，闻空即着空；久修者心调柔，如铁入炉随作何器。龙树又辨「初心尽灭、'
     '后心回向」：二心不俱，一切心相毕竟空，故不可取相回向。'),
    ('伍', '经三 · 新发意菩萨与帝释之问', '经三 · 八段',
     '帝释替新学担心：闻此深空，岂不惊怖？须菩提答：不著般若、多信解诸空、随善知识、'
     '闻魔事不增不减，新发意也能入正回向。弥勒再问：随喜已，云何不堕三颠倒？'),
    ('陆', '论释三 · 新发意何以免于恐怖', zishu(*SEC_BOUNDS[5]) + ' · 四次问答',
     '先答帝释之疑，再释「不增不减」；随后以初心、后心、法性、尽灭层层推进，'
     '判「非正非邪」与「真回向」。'),
    ('柒', '经四 · 离相、不取相与杂毒食', '经四 · 十二段',
     '经文先说福德离五众、十二入、十八界，再说随喜福德自性离；取相回向不名回向、'
     '堕三颠倒。接着以「美食杂毒」喻取相回向：初尝甘美，毒发受苦；唯「如诸佛所知」'
     '而回向，才是无杂毒的正回向。'),
    ('捌', '论释四 · 谤佛与射地之喻', zishu(*SEC_BOUNDS[7]) + ' · 十九段',
     '龙树逐句解释离相与取相：有相是一边、无相是一边，离二边行中道才是诸佛实相。'
     '又以射地必中喻「如佛所知」的随喜——依佛知见则无不中，依余道则或中或不中。'),
    ('玖', '经五 · 不系三界，法本无生', '经五 · 二十一段',
     '佛陀亲自上场：色不系欲界、色界、无色界；不系法者，不名过去未来现在。'
     '既非三世所摄，即无生；无生则无法，无法中不可回向。由此判邪回向「杂毒」，'
     '并以三千世界校量无著回向之胜。'),
    ('拾', '论释五 · 无杂毒回向与最上随喜', zishu(*SEC_BOUNDS[9]) + ' · 三次问答',
     '收束全卷：无相无得即无杂毒；佛赞须菩提「如汝所为，为作佛事」。'
     '末段以「与解脱等」总收——布施、智慧、诸法、诸佛、随喜，皆与解脱等，不生不灭，'
     '故名最上随喜。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十一 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">随喜回向品第三十九 — 随喜福德 — 无相回向 — 杂毒食之辨 — 不系三界 — 最上随喜</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十一：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 61
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十一</b>（随喜回向品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>《大智度论》卷六十一释〈随喜回向品〉。核心只有两件事：<b>随喜</b>——见他人修福而心生欢喜，不劳身口便得福德；<b>回向</b>——把这份福德转向无上菩提，并与一切众生共之。全卷反复辨的是：怎样才是<b>正回向</b>，怎样沦为<b>邪回向</b>。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>页内以分隔条标出<b>经文</b>与<b>论释</b>：<span class="fu-demo">【经】</span>是《摩诃般若波罗蜜经》的原经文，用青铜色「经」声部；<span class="fu-demo">【论】</span>是龙树的解释。论中<b>问曰</b>是设问或反诘，<b>答曰</b>是作答；左侧<b>节点轨</b>标出全卷十一重推进。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／反诘</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一总纲（弥勒与须菩提，10 分钟）→ ② 论一：随喜福德何以胜二乘（20 分钟）→ ③ 毕竟空难问与「心如铁入炉」（10 分钟）→ ④ 经四「杂毒食」之喻（15 分钟）→ ⑤ 经五「不系三界」（15 分钟）→ ⑥ 佛赞与最上随喜（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">随喜是「心的福德」</div><div class="sub">不劳身口 · 见他修福而欢喜</div><div class="tap">点击展开</div></div>
    <div class="back">福德不必亲自造作：见他人布施、持戒、修定而生欢喜，即是随喜。菩萨以方便力随喜他功，福德反胜自作，因为心量普缘一切众生而非局于自身。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无相无得才是正回向</div><div class="sub">取相如杂毒食</div><div class="tap">点击展开</div></div>
    <div class="back">取相有所得的回向，福德果报虽妙，却夹杂爱见烦恼之毒：受乐时欢喜，无常坏灭时忧愁受苦。唯「如诸佛所知」而回向，不取相、无所得，才名无杂毒的正回向。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不系三界，法本无生</div><div class="sub">无生则无法 · 无可回向</div><div class="tap">点击展开</div></div>
    <div class="back">色不系三界，故非过去未来现在所摄；非三世摄者无生，无生则无实法，无实法中无可回向。能如是知，即无杂毒；末以「与解脱等」总收全卷。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="菩萨以方便力，见他人勤劳作功德而能起随喜；心缘一切众生与诸佛的善根，不局于自身，所以福德胜于自作者。且随喜即是念佛三昧等实法，不只是空欢喜。"><b>问一</b>为什么菩萨「随喜」的福德，能胜过自己亲自作功德？</div>
  <div class="qz" data-a="喻指取相有所得的回向：果报虽妙，却夹杂爱见烦恼之毒；受乐时欢喜，无常坏灭时忧愁受苦，且因有所得而不能疾至佛道。"><b>问二</b>「杂毒食」喻到底指什么？</div>
  <div class="qz" data-a="不系三界即不为三世所摄；非三世所摄者无生，无生则无实法，无实法中无可回向。能这样知见而回向，就是无杂毒的正回向。"><b>问三</b>为什么说「不系三界」就能成立「无法回向」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十二</b>　〈照明品〉第四十。般若的「照」义将正面展开：佛光遍照十方，菩萨问照明，回向与般若的余义继续推进。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd61-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/61.md 双语对勘版与 split/61.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十一</div>',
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
        H.append('<div class="caption">大智度论卷第六十一'
                 '<span class="ctrans">《大智度论》第六十一卷</span></div>')
        RENDER_LOG.append((177, 'caption'))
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
covered.add(177)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(178)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(178)), '有段落未落盘'
assert covered == set(range(178)), f'段落覆盖异常: 缺 {sorted(set(range(178)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
