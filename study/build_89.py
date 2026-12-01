#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十九 · 四摄品之余 + 善达品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / v-jing / jing_next 持久到下一个【论】（build_55/85 先例）；
卷首品题块自带 ◎【经】 尾标 → caption + SEC_JING[0]=True（build_85 先例）。
论中问曰多为龙树自问自答，升级为问卡（build_58/71 先例），三处真疑难标问难。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/89.md')
NOTES = os.path.join(ROOT, 'split/89.notes.md')
OUT = os.path.join(ROOT, 'study/89.html')

sys.argv = ['build_89.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十九重推进 ----------------
CHAIN = [
    # —— 壹 经 · 四摄品之余（1–23）——
    ('八十随形好·佛身庄严', '“云何为八十随形好', 1,
     '经文逐条列举佛身八十种细相——从无见顶到手足德相；下文即以「识满足」起论。'),
    ('财法二施摄取', '“如是，须菩提！菩萨摩诃萨', 2,
     '四摄之首「布施」开出二种：财施摄贫，法施摄愚——是为菩萨希有难及事。'),
    ('爱语·利行·同事', '“云何为菩萨摩诃萨爱语摄取', 3,
     '爱语为说六度，利行长夜教行，同事以五神通入五道——四摄具足。'),
    ('四十二字门', '“复次，须菩提！菩萨摩诃萨行', 4,
     '教众生善学四十二字门：一字入四十二字，四十二字入一字；为无字法故说字法。'),
    ('毕竟空·云何说法大问', '须菩提白佛言：“世尊！若众生', 5,
     '全卷大问：众生、法、法性俱不可得，云何住报得五神通为众生说法？'),
    ('佛印十八空', '佛告须菩提：“如是！如是', 8,
     '佛印「如是」：众生不可得故，从十八空到佛果皆空——正以空故能说法。'),
    ('化人喻·说法不失空', '“譬如佛所化人', 10,
     '佛化人复化无量人教布施持戒——化人无心心数，云何分别破坏诸法？'),
    ('不缚不脱·毕竟清净', '“以是故，须菩提！当知菩萨摩诃萨', 11,
     '菩萨如应说法，拔众生于颠倒；色受想行识不缚不脱，毕竟清净。'),
    ('色与法性不异', '须菩提白佛言：“世尊！若法性', 14,
     '须菩提追问：法性如实际不可转，色与法性异不？——佛答：不异。'),
    ('黑白业报之问', '须菩提白佛言：“世尊！若色不异', 15,
     '再难：既不异，云何分别黑法黑报、白法白报、不黑不白法感圣果？'),
    ('世谛故有果报', '佛告须菩提：“世谛', 16,
     '佛答：世谛故分别说有果报，非第一义；第一义中无相无分别无言说。'),
    ('凡夫应有圣果难', '须菩提白佛言：“世尊！若以世谛', 17,
     '须菩提推论：若只世谛说果，一切凡夫人应有须陀洹等圣果。'),
    ('修道得果不', '须菩提白佛言：“世尊！修道', 18,
     '须菩提自知有失，更问：修道得果不？——佛言：修道不得，不修道亦不得。'),
    ('无为法中无分别', '佛告须菩提：“汝以', 20,
     '佛反问：诸果是有为无为？——无为。无为法中有分别不？——无分别。'),
    ('无所著·教人无所著', '“如是，须菩提！菩萨摩诃萨为众生说法，不分别诸法', 22,
     '菩萨自得无所著法，亦教人得无所著——从六度到一切种智，无所著故无所碍。'),
    # —— 贰 论一 · 释字门与二空（24–53）——
    ('一字尽入诸字', '“一字尽入诸字”者', 30,
     '譬如两一合为二、千万由一成；「阿」字为本，四十二字尽有阿分。'),
    ('佛可·不失空而说法', '佛可须菩提言：“如是', 33,
     '佛可须菩提：以众生空但从颠倒有，故菩萨不失于空而为说法。'),
    ('清净说法·于佛无过', '若能如是清净说法', 37,
     '诸佛贤圣不着一切法，说法者亦不着——随毕竟空寂灭相说法，无咎。'),
    ('二空破二事', '答曰：一切所有：若法、若众生', 42,
     '毕竟空破诸法、无始空破众生——二空并举，一切破尽；余空如火烧木犹有灰烬。'),
    ('修与不修俱不到', '听者生念：若“修”不得', 48,
     '听者生念：修不得，不修应当得？——修尚不得，何况不修；如住者与失道者俱不到。'),
    ('善通达法性', '譬如佛所化人行布施等', 53,
     '化人行施不分别不受报，菩萨心亦如是；善通达者不取法性相、不住法性中。'),
    # —— 叁·肆 经 · 善达品（54–93）——
    ('善达诸法相·化人喻', '须菩提白佛言：“世尊！云何菩萨', 56,
     '换题〈善达品〉：佛以化人喻答——化人不行淫怒痴，菩萨亦如是，不分别是法。'),
    ('菩萨有何功用', '“世尊！若一切色如化', 59,
     '一切法如化，化人无垢净无生死——菩萨有何功用？佛反问：本行道时颇见众生得解脱不？'),
    ('众生住名相中', '须菩提白佛言：“世尊！若一切法', 61,
     '众生但住名相虚妄忆想分别中——菩萨行般若，于名相虚妄中拔出众生。'),
    ('何等为相·色与无色', '“何等为相？“须菩提', 65,
     '相有二种：色相与无色相——皆于空中忆想分别、着心取相而生。'),
    ('但有名相·云何自利', '须菩提白佛言：“世尊！若一切法但有名相', 68,
     '若一切法但有名相，云何自饶益、教他人、从一地至一地？'),
    ('一切法皆是无相', '须菩提白佛言：“世尊！若一切法无相', 71,
     '无相法与三乘法异不？——不异；无相法即是四果乃至佛法。'),
    ('学五受阴相', '须菩提白佛言：“世尊！云何菩萨摩诃萨行般若', 74,
     '学三解脱门则能学五受阴：色如水沫、受如水泡、想如焰、行如芭蕉、识如幻事。'),
    ('学法性则学一切法', '须菩提白佛言：“世尊！若一切法即是法性', 86,
     '若一切法即是法性，何以更学六度诸法？——法性外无法，学法性即学一切法。'),
    ('幻师喻', '“须菩提！譬如工幻师若幻师弟子', 89,
     '幻师幻作男女象马乃至须陀洹等示众人——无智者叹未曾有，智者知无实事。'),
    ('不见离法性有法', '“如是，须菩提！菩萨摩诃萨不见离法性', 92,
     '菩萨不见离法性有法，以方便力虽不得众生而自行六度亦教人行。'),
    # —— 伍 论二 · 释善达（94–133）——
    ('犊子饮乳·数闻不足', '答曰：是般若波罗蜜无一定相', 96,
     '般若无定相无言说，虽数闻犹未足——如犊子饮美乳不止，故须菩提更问。'),
    ('盲子饮毒喻', '复次，若诸法决定空相', 102,
     '诸法非实非空，众生不知故起罪受苦——如长者盲子饮毒，起种种方便遮令不饮。'),
    ('恶狗临井喻', '佛意：一切法中无决定实者', 104,
     '众生住名相虚诳：如暗中见似人而生怖、恶狗临井自吠其影投井而死。'),
    ('假名和合·身为积聚', '复次，一切法但从名字和合', 106,
     '头足腹脊和合假名为身，发眼耳鼻和合假名为头——一切法但从名字和合。'),
    ('相为本·名为末', '答曰：汝不解我所说耶', 114,
     '先见男女貌然后立名——相为本、名为末；偏取所好相生着心，是名为相。'),
    ('三解脱门·正通达', '答曰：菩萨学是三解脱门', 124,
     '学三解脱门则出三界尽三漏，于诸法得实智慧无所不通——得正通达。'),
    ('以无名相法·以名相说', '复次，法性中无分别是六波罗蜜', 129,
     '出法性有法是常颠倒；菩萨知一切法毕竟空寂灭无名字，怜愍众生以名相说。'),
    ('法性从本已来常空', '此中佛自说因缘：若法性先无后有', 132,
     '法性先无后有则与凡夫共法无异，先有后无则堕断灭——诸法性从本已来常空。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('法性不异之辩', [
        ('须菩提问：“色等诸法', '不异何以分别善恶',
         '难：色等法与法性不异，云何分别善恶白黑与诸果？——佛答：世谛故有分别，第一义中无分别。'),
        ('须菩提言：“若以世谛故', '凡夫应是圣人之难',
         '推到极致：第一义一相，凡夫应即是圣人；佛答：凡夫实不知二谛、不知道，圣人能知能修，故差别有诸果。'),
        ('问曰：佛上说分别修道', '修道何以言「不得果」',
         '答：着心问「从道出果」，如求麻中出油；修尚不得，何况不修——不取相而修道，乃有道果差别。'),
    ], 54),
    ('微尘之辩', [
        ('问曰：微尘第一微细故', '微尘无分，焉言一切空',
         '外人难：微尘不可再分，即是定法。答：若微尘是色则应有十方分；无分则非色——微尘但有虚名。'),
        ('问曰：微尘细故，五情所不能得', '得天眼则见微尘？',
         '难：凡夫不见，圣人天眼则见。答：天眼所见仍是色相，应当有分；无分则非色不见——天眼亦虚诳妄见。'),
    ], 111),
    ('名相之辩', [
        ('问曰：名、相有何差别', '名与相何别',
         '答：名如热物字「火」，相如见烟知火；五众和合中男、女是名，身貌可别是相——见相故立名。'),
        ('问曰：若尔者，名、相无异', '见相得名，何须辨异',
         '难：见相得名、知名得相，名相无异。答：先见男女貌然后立名——相为本、名为末。'),
    ], 115),
]

# 论中问难（代他宗/声闻人发难者）
NANnan = {
    '问曰：微尘第一微细故', '问曰：微尘细故，五情所不能得',
    '问曰：若尔者，名、相无异', '问曰：四谛中三谛皆有相',
}

STORIES = []
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 135, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert jing_mk == [55] and lun_mk == [24, 94], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {25, 27, 41, 46, 95, 107, 109, 111, 113, 118, 123}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'
assert all(i not in QCARD | set(CHAIN_MAP) for i in [0, 54, 134]), '锚落在品题上'

CAPTION = {0, 54, 134}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def cap_text(o):
    return o.replace('◎', '').replace('【经】', '').replace('【论】', '').strip()

def seg_block(b, voice, no=None, label=None, note=''):
    o = b['orig'].replace('◎', '')
    inner = bt.mark_inline(bt.termify(html.escape(o), TERMS))
    if '\n' in o:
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
    o = b['orig'].replace('◎', '')
    inner = bt.termify(html.escape(o), TERMS)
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
        o0 = b['orig'].lstrip('◎')
        while open_stack and lr[open_stack[-1]][1] <= i:
            H.append('</div></div>'); open_stack.pop()
        while k < len(lr) and lr[k][0] == i:
            _, _, gname, lab, lead, rno = lr[k]
            H.append(f'<div class="round"><div class="rtag"><span class="rg">{gname}</span>'
                     f'<span class="rl">回合 {rno} · {lab}</span>'
                     + (f'<em class="rn">{lead}</em>' if lead else '')
                     + '</div><div class="rbody">')
            open_stack.append(k); k += 1
        if o0 == '【经】' or o0 == '【论】':
            dj = o0 == '【经】'
            H.append(f'<div class="divider {"d-jing" if dj else "d-lun"}"><span>{"经文" if dj else "论释"}</span></div>')
            jing_mode = dj; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(cap_text(o0)), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if no or len(o0) > 60:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            else:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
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

assert idx('“云何为八十随形好') == 1 and idx('佛告须菩提：“世谛') == 16
assert idx('须菩提白佛言：“世尊！云何菩萨') == 56
assert idx('答曰：是般若波罗蜜无一定相') == 96
s1 = lun_mk[0]            # 24
s2 = 54                   # 善达品题
s3 = 68                   # 但有名相起
s4 = lun_mk[1]            # 94
assert s1 == 24 and s2 == 54 and s3 == 68 and s4 == 94

SEC_BOUNDS = [(0, s1 - 1), (s1, s2 - 1), (s2, s3 - 1), (s3, s4 - 1), (s4, 134)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 134
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [True, False, False, True, False]

SECTIONS = [
    ('壹', '经一 · 四摄品之余：从八十好到四十二字', '经 · 四摄品 · ' + zishu(*SEC_BOUNDS[0]),
     '佛先答云何八十随形好，再以财施、法施二施摄取众生，以爱语、利行、同事广摄；'
     '进而教众生善学四十二字门，「为无字法故说字法」。须菩提随即发难：众生、法、'
     '法性毕竟不可得，菩萨云何住报得五神通为众生说法？'),
    ('贰', '论一 · 二空说法与圣果之辩', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[1]),
     '龙树先释「识满足」与「住处安」，再解四十二字门「一字尽入诸字」；判定菩萨说法'
     '不失空相，如化人说法无分别；末以「毕竟空破诸法、无始空破众生」二空收摄，'
     '并展开「不异何以分别」「凡夫应有圣果」「修道不得果」的三番攻防。'),
    ('叁', '经二 · 善达诸法相：诸法如化', '经 · 善达品 · ' + zishu(*SEC_BOUNDS[2]),
     '换题〈善达品〉。佛以化人喻善达：化人不行淫怒痴、无垢无净，菩萨亦如是。'
     '一切色受想行识皆如化——那么菩萨有何功用？佛答：众生不自知诸法如化，'
     '故菩萨于阿僧祇劫行道；众生但住「名相」虚妄分别中，菩萨于名相中拔出众生。'),
    ('肆', '经三 · 但有名相与学法性', '经 · 善达品 · ' + zishu(*SEC_BOUNDS[3]),
     '若一切法但有名相，云何自饶益、教他人？佛答：正因诸法无根本实事、无相，'
     '菩萨才能具足六度乃至十八不共法；学三解脱门则能学五受阴、四圣谛——'
     '末以幻师喻结：法性前后中无异，菩萨以名相说法而无著。'),
    ('伍', '论二 · 释善达：从犊子喻到幻师喻', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[4]),
     '龙树释「何以更问」：般若无定相无言说，虽数闻犹未足——如犊子饮美乳不止。'
     '继以盲子饮毒、恶狗临井二喻明众生住名相虚诳；破「微尘定有」，辨「相本名末」；'
     '判摩诃衍说一切无漏法无相无忆念；末以幻师配释菩萨行道而无著，法性从本常空。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第八十九 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">四摄摄取 — 四十二字门 — 二空说法 — 圣果世谛之辩 — 善达如化 — 名相虚妄 — 法性常空</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十九：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 89
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十九</b>（四摄品之余 · 善达品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷含两块：〈四摄品〉之余与〈善达品〉。前半答云何八十随形好、以四摄取众生、
    善学四十二字门；核心难题是——众生与法毕竟不可得，菩萨凭什么为众生说法？
    后半〈善达品〉给出答案：知一切法如化而不坏法相，「以无名相之法，以名相说」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>铜色分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），
    <span class="fu-demo">【论】</span>后是龙树义疏。论中<b>问曰</b>多为龙树自问自答，已升级为问卡；
    微尘、名相、四谛三处是真疑难，标为「问难」。左侧<b>节点轨</b>标出全卷三十九重推进。</p>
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
    <p>① 经一「毕竟空云何说法」大问（15 分钟）→ ② 论一「法性不异之辩」三回合（20 分钟）→
    ③ 经二〈善达品〉化人喻与名相（15 分钟）→ ④ 经三「学五受阴相」五喻（10 分钟）→
    ⑤ 论二微尘之辩与幻师喻（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">不失于空而为说法</div><div class="sub">毕竟空破诸法 · 无始空破众生</div><div class="tap">点击展开</div></div>
    <div class="back">众生空但从颠倒有，故菩萨不失于空而为说法：不作「诸法皆空而所说不空」，口说空而心不著有。余空如火烧木犹有灰烬，毕竟空无灰无烬——二空并举，一切破尽。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">世谛故有圣果差别</div><div class="sub">第一义中无分别无言说</div><div class="tap">点击展开</div></div>
    <div class="back">黑白业报、四沙门果的差别，皆世谛故分别说有，非第一义。凡夫实不知二谛、不知道，云何当有诸果？圣人知世谛、知第一义，有道有修道，故差别有诸果；不取相而修道，乃有道果。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">以无名相之法，以名相说</div><div class="sub">众生但住名相虚妄中</div><div class="tap">点击展开</div></div>
    <div class="back">众生但住名相虚妄忆想分别中——如恶狗临井自吠其影。菩萨知一切法即是法性、从本已来常空，怜愍众生故以名相说：如幻师幻作种种形色，知其无实而不着。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="因为众生空、但从颠倒有——若众生实有而为说空则不可；以众生空故，菩萨不失于空而为说法：不作「所说不空」，口说空而心不有。"><b>问一</b>诸法毕竟不可得，菩萨凭什么为众生说法？</div>
  <div class="qz" data-a="不异说的是实相层面：色等法实相即是法性；黑白业报与圣果差别是世谛分别——第一义中无相、无分别、无言说。凡夫不知二谛故无果，圣人能知能修故差别有诸果。"><b>问二</b>色与法性不异，为什么还说有黑白业报与四沙门果？</div>
  <div class="qz" data-a="若微尘是色则应有十方分，有分即非极微；无分则出色相、非五情所得——故微尘但有虚名。天眼所见仍是色相亦应有分，故天眼亦虚诳妄见，圣人以慧眼观世间得道。"><b>问三</b>论中如何破「微尘定有」？天眼能见微尘吗？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十</b>　〈实际品〉。善达诸法相之后，「实际」——诸法实相的究竟边际——将正面登场：菩萨云何观实际而不证实际？
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd89-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/89.md 双语对勘版与 split/89.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十九</div>',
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
SEC_SHORT = ['壹 经 · 四摄与八十好', '贰 论 · 二空与圣果之辩', '叁 经 · 善达如化',
             '肆 经 · 名相与法性', '伍 论 · 释善达']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(135)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(135)), '有段落未落盘'
assert covered == set(range(135)), f'段落覆盖异常: 缺 {sorted(set(range(135)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, qcards={len(QCARD)}, '
      f'chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
