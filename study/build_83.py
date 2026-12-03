#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十三 · 大方便品之余 + 三惠品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / lemma-card / v-jing / jing_next 持久到下一个【论】（build_55 先例）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/83.md')
NOTES = os.path.join(ROOT, 'split/83.notes.md')
OUT = os.path.join(ROOT, 'study/83.html')

sys.argv = ['build_83.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十五重推进 ----------------
CHAIN = [
    ('四门无碍·钝根皆入', '“世尊！是门，利根菩萨', 2,
     '须菩提以为唯利根能入；佛答：钝根、中根、散心菩萨一心学者皆入——入不入在精进摄心，不在利钝。'),
    ('弹指之福·诸佛所念', '“若菩萨摩诃萨如是行', 4,
     '行般若则魔事欲起即灭、十方诸佛所念；乃至弹指顷之福，胜教三千世界众生得四果。'),
    ('清凉池喻·八圣道能入', '释曰：须菩提意以四种门', 12,
     '热时清凉池，有目有足皆可入——八圣道（精进念定见戒）和合，中根钝根皆得入。'),
    ('五度和合·得一切智', '若菩萨能如般若所说六', 15,
     '如声闻八正道合行得道：大乘不但学般若，与五波罗蜜合故得萨婆若。'),
    ('赞行般若人力势', '此中说菩萨得萨婆若', 18,
     '得萨婆若则般若功报已足；此段从诸佛所念到善知三乘，都在赞行般若之人的威力。'),
    ('善知字门·非字', '“善知字门”者，如文字', 19,
     '善知字（陀罗尼）与非字（如法性实际）；善知世间与涅槃二法——厌苦念涅槃，没涅槃还念世间。'),
    ('三惠品起·行生修三问', '须菩提白佛言：“世尊！', 38,
     '云何行、生、修般若？佛答：观色寂灭虚诳故行、如虚空生故生、观诸法破坏故修。'),
    ('应几时·乃至道场', '须菩提言：“世尊！行般', 39,
     '从初发意乃至坐道场，应行应生应修——般若之行贯彻全程。'),
    ('常念萨婆若·心不行', '“世尊！次第心应行般若', 40,
     '常不舍萨婆若心、不令余念得入；更进一层：心、心数法不行，方是般若行相。'),
    ('四句遮破·佛皆答不', '“世尊！菩萨摩诃萨修般', 41,
     '修得萨婆若不？不。不修？不。修不修？非修非不修？皆不——四句尽破。'),
    ('得萨婆若·如如相', '“世尊！若不尔，云何当', 44,
     '既四句皆不，云何得？——如如相：如实际、如法性、如我性众生性寿命性。'),
    ('一切法不可说', '须菩提言：“世尊！但般若', 46,
     '般若不可说，檀乃至一切法有为无为皆不可说；众生但有假名字，五道圣道皆是假名。'),
    ('不增不减·学不生灭', '须菩提言：“世尊！菩萨摩', 48,
     '应学色乃至一切种智不增不减；不生不灭故学，不起不作诸行业。'),
    ('不行是名行般若', '“世尊！若色、色相空', 51,
     '一切法自相空，云何行般若？佛答：不行，是名行般若波罗蜜——一切戏论不可得故。'),
    ('有所得·无所得', '“世尊！云何名有所得', 54,
     '二相是有所得，无二相是无所得；不从二边得无所得，平等观即是毕竟空。'),
    ('从一地至一地', '“世尊！若菩萨行般若波', 58,
     '不住有所得中从一地至一地——无所得是般若相、菩提相、行者相。'),
    ('无所为·无所作', '“世尊！菩萨为何事故', 61,
     '菩萨为何行般若？无所为故行——一切法无所为无所作，般若与菩提亦然。'),
    ('释行生修·三师异说', '释曰：听者闻种种赞般若', 63,
     '干慧地行、无生忍生、禅定熏修；破五众通达令空，即是涅槃寂灭相。'),
    ('应几时·听者之疑', '听者作是念：“一切法皆', 70,
     '听者疑：一切法皆有时节，般若应几时行？佛答：从初发心乃至坐道场。'),
    ('心不行·般若行相', '“常念”者，心无余向', 80,
     '常念者死至不忘；般若行相即心、心数法不行——下起四回合大论难。'),
    ('涅槃相即般若', '此“涅槃相”，即是“般若', 92,
     '涅槃无相即是般若，不应有心心数法；因虚诳故果亦虚诳，般若真故心不行。'),
    ('心惑故复问·如如相', '须菩提四种问，佛皆不听', 98,
     '四问皆不听，须菩提心惑复问云何当得——佛答如如相，引出三回合「如」之辩。'),
    ('反问·我相不可得', '须菩提更无所问，佛欲', 108,
     '佛反问：我法相实有不？须陀洹尚不见我，何况阿罗汉——我不可得，一切法不可说。'),
    ('平等观·毕竟空', '须菩提作是念：“有所得', 120,
     '有所得是世间颠倒，无所得是涅槃；二俱是过，平等观即是毕竟空。'),
    ('不得色相·无所得行', '须菩提问：“世尊！若般若', 129,
     '不以得色等相故行般若；为一切法实相故行——无作般若中行无作无起。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('会通之辩', [
        ('问曰：上说“但般若能至',
         '前后相违？',
         '答：常说与六波罗蜜合故得至；清净佛国但闻实相亦得至——会通无碍。'),
    ], 18),
    ('善知次第之辩', [
        ('问曰：何以故先说“善知色',
         '经列次第何据？',
         '答：先广后略；复有人言：五众有无记，戒众亦名五众——缘则先略后广。'),
    ], 36),
    ('但般若之辩', [
        ('问曰：菩萨从初发心',
         '十地六度一切善法，何以但说行般若？',
         '答：须菩提但问般若；一切法与般若和合，以般若大故不说余法。'),
        ('问曰：般若波罗蜜无量无限',
         '般若无量，何以以道场为限？',
         '答：般若到佛心转名萨婆若——理一而名变，故言至道场应行。'),
    ], 75),
    ('一心之辩', [
        ('问曰：弹指顷六十念',
         '念念生灭，云何「一心」常念萨婆若？',
         '答：心有二种：念念生灭心与相续次第心——相续总名一心。'),
    ], 80),
    ('心不行之辩', [
        ('问曰：凡夫人入无想定',
         '与无想定、灭尽定、无余涅槃何异？',
         '答：《阿毗昙》义非大乘义——不应以阿毗昙难摩诃衍。'),
        ('问曰：“无相”义，佛种种说',
         '无相岂止一种？缘涅槃亦有心行！',
         '答：见谛道、无色定可尔；涅槃是无相无缘法——汝云何言缘？'),
        ('问曰：灭男、女色等相',
         '取涅槃相生心心数法，即是缘！',
         '答：缘涅槃若实则失虚诳相，若不实则不能见涅槃——是事不尔。'),
        ('问曰：佛自说“涅槃法有三相”',
         '佛语自相违？',
         '答：三相假名无实——为破有为三相，说无生无灭无住异；无为更无别相。'),
    ], 92),
    ('第四句之辩', [
        ('问曰：若第三中有过',
         '第四句「非修非不修」有何过？',
         '答：取相着心问故言不；以受「修不修」故有「非修非不修」——不取相则无过。'),
    ], 98),
    ('如如之辩', [
        ('问曰：〈如品〉中',
         '须菩提自善说如，今何有疑？',
         '答：如无定相、甚深无量——有处解有处不解，如入水有浅深。'),
        ('问曰：何以不以“如”喻',
         '何以以「实际」喻「如」？',
         '答：如、实际一体而观时异；实际是行者心取证，故以为喻。'),
        ('问曰：常说“法性”次“如”',
         '法性何以转在最后？',
         '答：今欲以我性、众生性说毕竟空，故转次在后。'),
    ], 108),
    ('眼色之辩', [
        ('问曰：若不见色时亦有眼',
         '不见色时眼仍在，云何眼不离色？',
         '答：以曾见色故名为眼——一切有为法属因缘，无定自在者。'),
    ], 124),
]
PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：弹指顷六十念', '问曰：凡夫人入无想定',
          '问曰：“无相”义，佛种种说', '问曰：灭男、女色等相',
          '问曰：佛自说“涅槃法有三相”', '问曰：若不见色时亦有眼'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 132, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [1, 37] and lun_mk == [11, 62], f'经论标记异常: {jing_mk}/{lun_mk}'

CHAIN_MAP = {}
for n, (lab, anchor, exp, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i == exp, f'链{n}锚点错位: {anchor} -> {i} (期望 {exp})'
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    assert isinstance(gend, int)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else gend
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {16, 34, 71, 73, 76, 81, 84, 86, 88, 96, 100, 102, 104, 122}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 36, 131}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS))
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

def emit_range(s, e, covered, jing=False):
    lr = [r for r in ROUND_SPANS if s <= r[0] <= e]
    assert all(b2[0] >= a[1] for a, b2 in zip(lr, lr[1:])), '回合区间重叠'
    k = 0
    jing_mode = jing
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
        if o0 == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0 == '【论】':
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o0), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if no:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            elif len(o0) <= 60:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            covered.add(i); continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note)); RENDER_LOG.append((i, 'seg'))
        covered.add(i)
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

a1 = lun_mk[0]
a2 = idx('大智度论释三惠品')
a3 = idx('须菩提言：“世尊！菩萨摩')
a4 = lun_mk[1]
a5 = idx('问曰：凡夫人入无想定')
a6 = idx('须菩提闻是“心、心数法')
a7 = idx('佛言：“汝以小乘钝智尚不')
assert a1 == 11 and a2 == 36 and a3 == 48 and a4 == 62 and a5 == 81 and a6 == 94 and a7 == 109

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, a3 - 1), (a3, a4 - 1),
              (a4, a5 - 1), (a5, a6 - 1), (a6, a7 - 1), (a7, 131)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 131
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, False, False, True, False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 四门无碍，钝根皆入', '经 · 大方便品之余 · ' + zishu(*SEC_BOUNDS[0]),
     '承前卷「如、法性、实际、不合不散」四门之问：须菩提以为此门甚深、唯利根能入，佛则明言钝根、'
     '中根、散心菩萨「一心学」皆得入；继而广赞行般若之功德——魔事欲起即灭、诸佛所念、弹指之福——'
     '末以「善知」长列收束前卷。'),
    ('贰', '论一 · 门无碍之释与善知列', '论释 · ' + zishu(*SEC_BOUNDS[1]),
     '龙树以热时清凉池喻「门无碍」，配八圣道和合能入；再逐条疏解「善知」长列——字门与非字、'
     '世间与涅槃、一语多语、诸根、十种慧、方便待众生、深心与义语。'),
    ('叁', '经二 · 三惠品：行·生·修三问', '经 · 三惠品 · ' + zishu(*SEC_BOUNDS[2]),
     '换题〈三惠品〉：须菩提三问——云何行、生、修般若？佛答观色寂灭虚诳故行、如虚空生故生、'
     '观诸法破坏故修。继而四句遮破「修得萨婆若不」，佛皆答「不」，引出如如相与一切法不可说。'),
    ('肆', '经二 · 无所得平等', '经 · 三惠品 · ' + zishu(*SEC_BOUNDS[3]),
     '经文后半步步收窄：学一切法不增不减、不生不灭，观诸法自相空；「不行，是名行般若波罗蜜」；'
     '终归有所得与无所得平等、不住有所得从一地至一地、无所为无所作。'),
    ('伍', '论一 · 行生修之释与一心之辩', '论释 · ' + zishu(*SEC_BOUNDS[4]),
     '龙树释行生修三义——干慧地行、无生忍生、禅定熏修；破五众通达令空即是涅槃寂灭相。'
     '再释「应几时」与「常念萨婆若」，一心之辩辨念念生灭与相续次第。'),
    ('陆', '论二 · 心不行大论难', '论释 · 四回合 · ' + zishu(*SEC_BOUNDS[5]),
     '本卷核心论难：般若「心、心数法不行」，与无想定、灭尽定、无余涅槃何异？四个回合连环攻防，'
     '收在「涅槃无相无缘」——不应以《阿毗昙》小乘义难《摩诃衍》。'),
    ('柒', '论三 · 四句与如如之辩', '论释 · 四回合 · ' + zishu(*SEC_BOUNDS[6]),
     '四句为何皆答「不」？——须菩提以取相着心问故。随后三回合辩「如如相」：〈如品〉已善说如今'
     '何疑、何以以实际喻如、法性何以转在最后。'),
    ('捌', '论四 · 无所得即是得', '论释 · ' + zishu(*SEC_BOUNDS[7]),
     '收束全卷：我不可得故一切法不可说；有所得与无所得二俱是过，平等观即是毕竟空；'
     '「因无所得破有所得，事办之后无所得亦舍」——终以无所为、无所作结经。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷八十三 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">四门无碍 — 弹指之福 — 善知长列 — 行·生·修三问 — 心不行之辩 — 四句遮破 — 无所得即是得</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十三：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 83
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十三</b>（大方便品之余 · 三惠品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷含两品：前半〈大方便品〉之余，收束前卷「如、法性、实际、不合不散」四门之问——门无碍，钝根亦能入；后半〈三惠品〉以「云何行、生、修般若」三问展开，层层逼向「不行是名行般若」「一切法不可说」「无所得平等」的甚深行相。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>页内以分隔条标出<b>经文</b>与<b>论释</b>：<span class="fu-demo">【经】</span>是《摩诃般若波罗蜜经》的原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>是龙树的义疏，以<b>问曰／答曰</b>推进。左侧<b>节点轨</b>标出全卷二十五重推进，紫签<b>回合</b>标出论中攻防。</p>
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
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一「四门无碍」（10 分钟）→ ② 论一「善知列」扫读（15 分钟）→ ③ 经二「行生修三问 + 四句遮破」精读（20 分钟）→ ④ 论二「心不行大论难」四回合（20 分钟）→ ⑤ 捌「无所得即是得」收束（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">门无碍，在精进不在利钝</div><div class="sub">钝根、中根、散心皆可入</div><div class="tap">点击展开</div></div>
    <div class="back">如热时清凉池，有目有足皆可入——不欲入者则不入。懈怠乱心不能入，精进摄心者能入；八圣道和合，钝根亦得入般若之门。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">行般若的相貌：心不行</div><div class="sub">非灭心之定 · 离戏论无相可取</div><div class="tap">点击展开</div></div>
    <div class="back">般若「心、心数法不行」不是无想定灭心、灭尽定取证，而是离一切戏论、无相可取——涅槃无相无缘，故不应有心心数法。不应以《阿毗昙》小乘义难《摩诃衍》。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无所得即是得</div><div class="sub">平等观即是毕竟空</div><div class="tap">点击展开</div></div>
    <div class="back">有所得是世间颠倒，无所得是涅槃；从有所得中不得无所得，从无所得中亦不得——二俱平等观，即是毕竟空。因无所得破有所得，事办之后无所得亦舍。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="门无碍故：如热时清凉池，有目有足皆可入；唯懈怠、乱心者不能入。精进、正忆念、摄心者能入；佛以大悲故说中根钝根皆可得入。"><b>问一</b>为什么钝根菩萨也能入般若之门？</div>
  <div class="qz" data-a="无想定灭想、灭尽定取证、无余涅槃灭心，是《阿毗昙》小乘义；般若「心不行」是慧离一切戏论、无相可取——涅槃无相无缘，非「所缘」。"><b>问二</b>般若的「心不行」与无想定、灭尽定有何不同？</div>
  <div class="qz" data-a="修是心心数法力，尚不得；何况不修。「修不修」二俱有过；第四句是取相着心问故亦不听——若以不取相心说「非修非不修」则无有过。"><b>问三</b>「修、不修、修不修、非修非不修」为何佛都答「不」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十四</b>　〈三慧品〉之余。诸法如化无实，云何有三乘三聚？——化人喻、真佛化佛无异、三智分齐、断习有异，归于「无所得即是得」。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd83-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/83.md 双语对勘版与 split/83.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十三</div>',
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
    emit_range(s, e, covered, jing=SEC_JING[k])
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split(' · ')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(132)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(132)), '有段落未落盘'
assert covered == set(range(132)), f'段落覆盖异常: 缺 {sorted(set(range(132)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
