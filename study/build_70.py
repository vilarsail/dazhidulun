#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十 · 佛母品之余 · 问相品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/70.md')
NOTES = os.path.join(ROOT, 'split/70.notes.md')
OUT = os.path.join(ROOT, 'study/70.html')

sys.argv = ['build_70.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十七站 ----------------
CHAIN_TOTAL = 37
CHAIN = [
    # —— 壹 经一 · 出没屈申与六十二见 ——
    ('出没屈申·佛如实知', '“复次，须菩提！佛因深般若波罗蜜',
     '众生心数出、没、屈、申，佛因般若如实知——一切皆依五众生。'),
    ('六十二见依五众', '“须菩提！佛于是中知众生心数出',
     '神与世间常无常四句、世间边四句、神身一异、如去四句——皆「是见依色」，五蕴亦尔。'),
    ('世间边·神身·如去', '“世间有边是事实，余妄语',
     '世间有边无边四句、神即是身与身异、死后如去四句——十四难诸见一网收尽。'),
    ('佛知色相·如不坏', '“复次，须菩提！佛知色相',
     '云何知色相？如：如不坏、无分别、无相无忆无戏论无得——色相亦如是。'),
    ('一切法如·一如不二', '“何等是一切法如相',
     '六波罗蜜如即是三十七品如，次第相即乃至诸佛如——皆是一如，不二不别。'),
    # —— 贰 论释一 · 邪见与诸法如 ——
    ('清池观鱼喻', '如人立清池上见鱼',
     '常在水中、暂出还没、出观四方、欲渡近岸还没——佛眼观六道众生四种出没。'),
    ('计神常与无常', '神者，凡夫人忆想分别',
     '随我心取相计神：计常者修福求解脱，计无常者为今世名利；细微神常、现作无常。'),
    ('三种世间', '“神及世间”者',
     '五众世间、众生世间、国土世间——此中众生世间即是神，世间相中亦有四邪见。'),
    ('世间有边·世性', '“世间有边”者，有人求世间根本',
     '得禅者见八万劫，忆想世性极微细——僧佉经：世性如泥丸转变，从细至粗。'),
    ('十四事缘五众', '如是诸邪见烦恼等',
     '邪见种种道求出不得故欲出而没；外道种种分别，佛言皆缘五众、依止五众。'),
    ('五众如即一切法如', '行六波罗蜜菩萨求实道',
     '观五众无常空生三十七品是声闻道，知已直过——善法如即不善法如，皆是一如。'),
    # —— 叁 经二 · 问相品 ——
    ('天子问般若相', '尔时，三千大千世界中所有欲界天子',
     '天子散华来问：何等是深般若波罗蜜相？——佛答：空相、无相、无作乃至虚空相。'),
    ('相不能破相', '“诸天子！相不能破相',
     '相不能破相、相不能知相、相不能知无相、无相不能知相——知者知法皆不可得。'),
    ('诸法有相·佛得无相', '佛言：“如是！如是！诸天子',
     '恼坏相是色相、觉者是受相……佛得是无相——佛得一切诸法无相，故名无碍智。'),
    # —— 肆 论释二 · 相不能破相 ——
    ('空等是般若相', '佛答诸天子：“空等是般若波罗蜜相',
     '空即无男女长短相，是名无相相；不生愿着后身，是名无作相——三解脱门三乘共有。'),
    ('无能破坏·盲人践宝', '无有一法不入此相者',
     '世间天人阿修罗亦是相故——如盲人践珍宝口言非宝，竟不能令非宝。'),
    ('相不知相', '“相不能知无相”者',
     '内虽有智慧外空故无法可知——如刀虽利不能破空；无相知相如无刀可斫。'),
    ('有佛无佛·相性常住', '听者作是念',
     '若无佛则不闻是相？——佛语诸天：有佛无佛，此相常住；佛能知是相故名为佛。'),
    # —— 伍 经三 · 佛依止般若住 ——
    ('佛依止般若住', '般若波罗蜜是诸佛母',
     '般若能示世间相——佛依止是法住，供养恭敬尊重赞叹；是般若出生诸佛。'),
    ('佛知作人·知恩第一', '若人正问知作人者',
     '佛所乘来法、所从来道，还恭敬供养守护——知恩报恩中第一。'),
    ('无知者无见者之问', '须菩提言：“世尊！若一切法无知者',
     '须菩提以毕竟空难：一切法无知者无见者，云何般若能生诸佛？——一切法空虚诳故。'),
    ('不见色故示世间', '“不见色故，示世间相',
     '不缘色生识是名不见色——不生缘一切种智识，是名不见而能示。'),
    ('示世间空', '“复次，须菩提！般若波罗蜜云何能生诸佛',
     '示五众世间空乃至一切种智世间空；示知觉思惟分别世间空——能生诸佛。'),
    ('离寂灭毕竟独空', '“复次，须菩提！般若波罗蜜示佛世间离',
     '示佛世间离、寂灭、毕竟空、性空、无法空、无法有法空、独空——不可思议。'),
    # —— 陆 论释三 · 佛母之义 ——
    ('依止法·以法为师', '释曰：般若波罗蜜是诸佛母',
     '余经说诸佛依止法以法为师——佛此中告须菩提：法者即是般若波罗蜜。'),
    ('知恩报恩中第一', '一切不善法中无过邪见',
     '邪见不识恩分；知恩者世间善法中最上——佛自说知恩报恩中第一。'),
    ('毕竟空难', '尔时，须菩提以毕竟空难',
     '毕竟空无知者无作者，云何般若能生诸佛？——佛可其问：一切法空虚诳无坚固。'),
    ('不可思议·离与寂灭', '“不可思议”者，毕竟空亦不可得',
     '「离」名分散诸法无余，「寂灭」无心数法无语言——毕竟空亦不可得。'),
    ('离二边说中道', '“示世间非今世相、非后世相”者',
     '但说今世堕断灭，今世神入后世堕常——般若离二边：虽空不着空，为说罪福。'),
    # —— 柒 经四 · 般若为五事起 ——
    ('般若为五事起', '须菩提白佛言：“世尊！是般若波罗蜜',
     '为大事、不可思议、不可称、无量、无等等事起——佛印可：如是如是。'),
    ('色亦无等等', '须菩提白佛言：“世尊！但佛法',
     '须菩提恐新学着四法——佛答：色受想行识乃至一切种智亦不可思议无等等。'),
    ('如虚空四句', '“须菩提！不可思议名，是义不可思议',
     '不可思议如虚空不可思议，不可称如虚空不可称……虚空无可喻故名无等等。'),
    ('得道者众·五百比丘', '说是诸佛法不可思议',
     '五百比丘漏尽、二十比丘尼得罗汉、九万白衣法眼净、二十菩萨得无生忍。'),
    # —— 捌 论释四 · 五事逐释 ——
    ('大事·受五事', '释曰：须菩提深解般若相',
     '大事者破众生大苦恼、能与佛无上大法；佛得离欲乐，为众生甘受劳苦等五事。'),
    ('不可称·智慧轻薄', '“不可思议”，先已答',
     '「称」名智慧：般若定实相甚深极重，智慧轻薄故不能称；究竟尽知故名称。'),
    ('无等等·般若与大乘涅槃', '“无等等”者，“无等”名涅槃',
     '无等名涅槃，有为法无与等者；般若能与大乘涅槃——令众生与佛相似。'),
    ('四种法·佛觉如来自然', '“佛法”者，“佛”名为觉',
     '佛于无明睡眠中最初觉；如来如诸佛道来；自然人不从他闻；一切智人法辟支佛所无。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('世间之辩', [
        ('问曰：神从本已来无故应错',
         '世间实有，云何与神同起邪见？',
         '答：但破世间常无常相，不破世间——如无目人得蛇以为璎珞；佛破颠倒不破世间。'),
    ], '“世间有边”者，有人求世间根本'),
    ('如去之辩', [
        ('先说常、无常等',
         '常无常已摄后世有无，何以别说如去四句？',
         '答：上总说「一切世间常、非常」；后世有无之事要故，别说。'),
    ], '如是诸邪见烦恼等'),
    ('复问之辩', [
        ('问曰：上处处已说空、无相、无作',
         '般若相处处已说，天子何以复问？',
         '答：佛处处说或空或有不定故，今问定相；般若如幻化，似可得而无定相可取。'),
    ], '佛答诸天子：“空等是般若波罗蜜相'),
    ('知相之辩', [
        ('问曰：色等诸法非觉故',
         '心数法以知为相，云何言「不知」？',
         '答：此中以实相故说，非如凡夫虚妄知；智慧有为法虚妄，不能实有所知。'),
    ], '“相不能知无相”者'),
    ('色不生之辩', [
        ('问曰：识可不生，色云何不生',
         '识可不生，色何以也说不生？',
         '答：恼坏相是色，因识故分别知，无识亦无恼坏相；诸法和合生故无自性。'),
    ], '“般若波罗蜜示世间空”者'),
    ('独空之辩', [
        ('问曰：云何是“独空”',
         '十八空皆因缘相待，「独空」何义？',
         '答：独空无因无待——如虚空、如、法性、实际、涅槃。'),
    ], '“示世间非今世相、非后世相”者'),
    ('得道之辩', [
        ('问曰：说是品时',
         '说此品时何以比丘尼、菩萨得道者少？',
         '答：此中多赞叹佛法，闻者增益信根故白衣得道多；女人信多慧少故得道少。'),
    ], 151),
]

PREF_LEADS = {}
STORIES = []
CUES = ()
# 真疑难：标「问难」
NANnan = {
    '问曰：神从本已来无故应错', '问曰：上处处已说空、无相、无作',
    '问曰：色等诸法非觉故', '问曰：识可不生，色云何不生',
    '问曰：云何是“独空”', '问曰：说是品时',
}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 153, f'段落数异常: {len(BLOCKS)}'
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
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块上'

CAPTION = {0, 1, 2, 55}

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
            if jing_first and no is None and len(o0) <= 60 and '造' not in o0[:6]:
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
assert jing_mk == [3, 56, 87, 122], f'经标记异常: {jing_mk}'
assert lun_mk == [19, 65, 102, 134], f'论标记异常: {lun_mk}'
assert BLOCKS[55]['orig'].startswith('大智度论释问相品第四十九')
assert BLOCKS[152]['orig'].strip() == '大智度论卷第七十'

SEC_BOUNDS = [(0, 18), (19, 54), (55, 64), (65, 86), (87, 101), (102, 121), (122, 133), (134, 151)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 151
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert all(a < b2 for a, b2 in SEC_BOUNDS), '章节起点须单调递增'

SECTIONS = [
    ('壹', '卷首 · 佛母品第四十八之余', '经一 · 十五段',
     '佛因般若如实知众生心数的出、没、屈、申：神与世间常无常、世间有边无边、'
     '神身一异、死后如去——十四难诸见句句「是见依色」。末说佛知色相「如不坏」'
     '乃至一切法如：六波罗蜜如即是诸佛如，皆是一如不二不别。'),
    ('贰', '论释一 · 邪见与诸法如', zishu(*SEC_BOUNDS[1]) + ' · 两回合攻防',
     '清池观鱼喻四种出没；计神常无常诸说皆有过——佛言四邪见皆缘五众、谬计为神。'
     '世性、微尘、自然、天主诸「世界边」说逐一检破；末归「五众如即是一切法如」，'
     '求诸法实到毕竟空，无复异。'),
    ('叁', '经二 · 问相品第四十九', '经二 · 八段',
     '换题〈问相品〉：天子问何等是深般若相——空相、无相、无作乃至虚空相。'
     '佛为众生用世间法说，非第一义；相不能破相、不能知相——诸法各各有相，'
     '佛得是无相，故名无碍智。'),
    ('肆', '论释二 · 相不能破相', zishu(*SEC_BOUNDS[3]) + ' · 两回合攻防',
     '天子何以复问？——佛处处说不定故问定相。空虽是一，根有利钝入有深浅故差别说。'
     '「相不能破相」如斧析薪竟无所失；相不知相如刀不能破空；有佛无佛，相性常住。'),
    ('伍', '经三 · 佛依止般若住', '经三 · 十四段',
     '般若是诸佛母——佛依止是法住，恭敬供养尊重赞叹。须菩提以毕竟空难：'
     '一切法无知者无见者，云何般若能生诸佛？答：不缘色生识是名不见，'
     '示世间空、离、寂灭、毕竟空、独空——能生诸佛。'),
    ('陆', '论释三 · 佛母之义', zishu(*SEC_BOUNDS[5]) + ' · 两回合攻防',
     '余经说诸佛依止法，此中法即是般若。佛自说知恩报恩中第一；供养般若非贪——'
     '如人行安稳道常念示人。「不可思议」毕竟空亦不可得；末离断常二边说中道：'
     '虽空不着空，为说罪福。'),
    ('柒', '经四 · 般若为五事起', '经四 · 十一段',
     '须菩提欢喜赞叹：般若为大事、不可思议、不可称、无量、无等等事起。'
     '佛更进一层：色受想行识乃至一切种智，亦不可思议乃至无等等——'
     '量不可得故。说此品时五百比丘漏尽，二十菩萨得无生忍。'),
    ('捌', '论释四 · 五事逐释', zishu(*SEC_BOUNDS[7]) + ' · 一回合攻防',
     '「大事」破众生大苦恼，佛为众生甘受五事；「不可称」般若实相甚深极重、'
     '智慧轻薄故不能称；「无等等」般若能与大乘涅槃；佛觉、如来、自然人、'
     '一切智人四法无人能称量。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷七十 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">佛母品之余 — 出没屈申 — 一切法如 — 问相品 — 空相是般若相 — 五事起</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 70
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十</b>（佛母品之余 · 问相品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>三件事：<b>出没屈申</b>——佛知众生心数起灭屈伸，十四难邪见句句依五众而立；<b>问相品</b>——天子问何等是般若相，答「空相乃至虚空相」，相不能破相、不能知相；<b>五事起</b>——般若为大事、不可思议、不可称、无量、无等等事起，色等万法亦复如是。</p>
  </div>
  <div class="icard">
    <h3>「如」是什么？</h3>
    <p>本卷关键词是<b>如</b>：六波罗蜜如即是三十七品如，次第相即乃至诸佛如——<b>皆是一如，不二不别</b>。佛因般若得是如相，故名为如来。读懂「一如」，全卷的「相不能破相」「佛得无相」都落在这上面。</p>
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
    <p>① 经一出没屈申通读（10 分钟）→ ② 论一：清池观鱼与「皆缘五众」（15 分钟）→ ③ 问相品「相不能破相」（15 分钟）→ ④ 「毕竟空难」与佛依止般若住（15 分钟）→ ⑤ 五事起与「无等等」（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">十四难皆依五众</div><div class="sub">破相不破世间</div><div class="tap">点击展开</div></div>
    <div class="back">常无常、边无边、神身一异、如去四句——佛言皆缘五众、谬计为神。破的是世间常颠倒相，不破世间本身：如盲人得蛇以为是璎珞，佛示是蛇非璎珞。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">相不能破相</div><div class="sub">佛得无相故名无碍智</div><div class="tap">点击展开</div></div>
    <div class="back">相不能破相、相不能知相——知者知法皆不可得。世间天人阿修罗亦是相故无能破坏，如盲人践珍宝言非宝。诸法各各有相，佛得是无相：恼坏相是色相，佛得是无相。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若为五事起</div><div class="sub">色等万法亦无等等</div><div class="tap">点击展开</div></div>
    <div class="back">般若为大事（救一切众生）、不可思议、不可称（智慧轻薄不能称实相）、无量、无等等（能与大乘涅槃）事起；色乃至一切种智亦然——量不可得故。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="六波罗蜜如即是三十七品如，次第相即乃至诸佛如——诸佛如皆是一如相，不二不别、不尽不坏，是名一切诸法如；佛因般若得是如相，故名为如来。"><b>问一</b>「六波罗蜜如即是诸佛如」是什么意思？</div>
  <div class="qz" data-a="一切世间天、人、阿修罗亦是相故——相不能破相；若异法相违则有可破，如水灭火而火不能自灭。口言如实欲破者竟不能破，如盲人践珍宝言非宝。"><b>问二</b>为什么「一切世间不能破坏」般若相？</div>
  <div class="qz" data-a="「无等」名涅槃，一切有为法无与等者；般若能与大乘涅槃故名无等等。又一切众生无与佛等故佛名无等，般若利益众生令与佛相似——故名无等等。"><b>问三</b>「无等等」何以名之？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十一</b>　般若正说至此告一段落，转入〈深行与付嘱〉：萨陀波仑求般若的故事将展开——闻空中声，东行求法，卖身供养——般若正说的余音化作求法者的脚印。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd70-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/70.md 双语对勘版与 split/70.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十</div>',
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
        H.append('<div class="caption">大智度论卷第七十'
                 '<span class="ctrans">《大智度论》第七十卷</span></div>')
        RENDER_LOG.append((152, 'caption'))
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
covered.add(152)
import collections as _c
_cnt = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(153)) - set(_cnt)) and not [i for i, n in _cnt.items() if n > 1], \
    f'段落未覆盖或重复: {sorted(set(range(153)) - set(_cnt))}'
assert sorted(i for i, _ in RENDER_LOG) == list(range(153)), '有段落未落盘'
assert covered == set(range(153)), f'段落覆盖异常: 缺 {sorted(set(range(153)) - covered)}'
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
