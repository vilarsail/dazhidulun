#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十一 · 照明品(余) · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷（照明品第八十一）：divider / v-jing / jing_next 持久（build_55/85 先例）；
卷末「二僧斗鬼」寓言为真实叙事区，以缘声部呈现（build_71 STORIES 先例）。
论中问曰多为龙树自问自答，升级为问卡（build_58/71 先例）；三处真疑难标问难。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/91.md')
NOTES = os.path.join(ROOT, 'split/91.notes.md')
OUT = os.path.join(ROOT, 'study/91.html')

sys.argv = ['build_91.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十六重推进 ----------------
CHAIN = [
    # —— 壹 经一 · 照明菩萨道（2–11）——
    ('照明菩萨道', '须菩提白佛言：“世尊！若菩萨摩诃萨行', 2,
     '不具足菩萨道不得菩提；以方便力行檀，不得施、施者、受者亦不远离——照明菩萨道即具足。'),
    ('云何习般若·不坏不随', '舍利弗白佛言：“世尊！云何菩萨', 3,
     '以方便力不坏色、不随色——色性无故；六度乃至十八不共法亦如是。'),
    ('无性云何习般若·无取', '舍利弗白佛言：“世尊！若诸法无自性', 4,
     '诸法无自性可坏可随，云何习般若？——若有一法可得应当取；不可得，何所取？是名无取般若。'),
    ('无性云何知凡夫与佛', '舍利弗白佛言：“世尊！若诸法无性', 6,
     '诸法无性无实无根无本，云何知是凡夫乃至是佛？——但以颠倒心故着；见无根本故发心。'),
    ('自立如幻师说法', '舍利弗白佛言：“云何菩萨摩诃萨', 7,
     '不见诸法根本、不生懈怠——自立如幻师：悭者教施，破戒教戒，瞋者教忍，然后为说圣法出苦。'),
    ('住二谛为众生说法', '舍利弗白佛言：“世尊！菩萨', 8,
     '不得众生，但空法相续假名为众生；菩萨住二谛中说法——世谛、第一义谛，方便力故。'),
    ('旷大心·大誓庄严', '舍利弗白佛言：“世尊！是菩萨', 9,
     '无有法可得而能大誓庄严；众生不缚不解故无垢无净、无五道分别、无业无烦恼。'),
    ('有佛无佛法相常住', '佛告舍利弗：“如是！如是', 10,
     '若先有后无则佛菩萨有过罪；今有佛无佛诸法相常住不异——从过去佛闻法相发大誓庄严。'),
    ('幻师喻·无众生可度', '“舍利弗！譬如幻师', 11,
     '幻师幻作百千万亿人与食令饱，实无人食；菩萨具足菩萨道成就众生，无众生法可度。'),
    # —— 贰 经二 · 行檀成就众生（12–24）——
    ('行檀成就众生·三法皆空', '须菩提白佛言：“世尊！云何菩萨', 13,
     '自布施亦教人布施而莫着布施；不得布施、施者、受者——无所得檀波罗蜜，是名为檀波罗蜜。'),
    ('四摄法·教令发心', '“是菩萨如是布施已', 14,
     '感生刹利大姓或转轮圣王，以四事摄取众生；教言：菩提易得——无有定法，但颠倒故着。'),
    ('转轮圣王·不惜身肉', '“是行檀波罗蜜因缘故', 15,
     '随其所种得大果报，见乞者言「此是汝物，汝自取之」；怜愍故具足大悲，众生但有假名。'),
    ('因布施生戒·住檀行忍', '“复次，须菩提！菩萨摩诃萨住檀', 17,
     '汝等乏少故破戒，我当给汝所须；见众生瞋恼，与所须而教忍辱——莫以虚妄法堕三恶道。'),
    ('令众生精进', '“须菩提！云何菩萨摩诃萨住檀', 19,
     '众生言因缘少故懈怠——菩萨令因缘具足：身口心精进，一切善法具足，修圣无漏法。'),
    ('断觉观入禅', '“须菩提！云何菩萨摩诃萨行檀波罗蜜时', 20,
     '乱心众生言因缘不具足，菩萨与之作因缘：心不随觉观、不驰散，断觉观入四禅。'),
    ('般若摄取·无法可得', '“须菩提！云何菩萨摩诃萨行檀波罗蜜，', 21,
     '众生愚痴无智，与般若资具；思惟般若时无法可得可着——不见生灭垢净，不分别三途十界。'),
    ('尸罗为首·总收', '“复次，须菩提！菩萨摩诃萨住尸罗', 24,
     '汝等少何因缘故破戒？我当作具足因缘；持诸戒渐以三乘尽苦——尸罗为首，余度亦尔。'),
    # —— 叁 论一 · 照明即具足（25–39）——
    ('方便力·照明即具足', '答曰：须菩提不疑', 27,
     '不决定得施等三事亦不离三事而行檀——是时照明菩萨道；「照明」「具足」是一义。'),
    ('离二边·名为具足', '若菩萨决定得布施等三事', 28,
     '决定得三事堕常颠倒，不得则堕断灭边；离二边观布施如菩提相——如是布施名为具足。'),
    ('不坏色·不随色', '舍利弗在会中', 29,
     '般若甚深无决定性，云何可习？——不坏色、不随色：不言常无常苦乐，不取相生着。'),
    ('破诸邪因', '“色不坏”者，不言', 31,
     '不说色从世性、微尘、大自在天、时、自然、无因生——如是等名不随不坏。'),
    ('无取般若波罗蜜', '复问：“世尊！若诸法无自性', 33,
     '方便力行六度，虽知诸法空而能起般若；求一切法不得定实——是名无取般若，菩萨应学。'),
    ('深行性空·自立幻师', '舍利弗复问：“若一切法无性', 35,
     '不见有根本故不懈不退；思惟甚深寂灭相而众生深着虚诳——自立如幻师，等心说法。'),
    ('初六法与胜法', '答曰：此中不说“波罗蜜”', 37,
     '初法布施持戒生天福乐；胜法是四谛圣法、出法——随众生根令得须陀洹乃至一切种智。'),
    # —— 肆 论二 · 无所得之辩与幻师配释（40–47）——
    ('无所得是有所得难', '舍利弗白佛言：“世尊！先说', 40,
     '先说菩萨毕竟不可得，今为无所有众生说法令得无所有法——无所得是有所得？佛答：无有所得过。'),
    ('旷大心·虚空种树', '舍利弗欢喜白佛言', 41,
     '无所依止而发大庄严；于诸法毕竟空中作大庄严——如人虚空中种树，叶华果多所利益。'),
    ('过罪之辨', '佛可舍利弗意。舍利弗难是空故', 43,
     '若众生先有今无，佛菩萨有过罪——令众生入无余涅槃永灭一切法，断灭故有罪；今先来无，常住不异。'),
    ('幻师配释', '欲明了是事故，经中说幻师譬喻', 45,
     '幻师即菩萨，园林庐观即六度法，象马男女即所度众生；以幻事为实求恩惠，即是狂人颠倒。'),
    ('取少相似为喻', '答曰：诸法实相中，法尚无', 47,
     '圣人观幻师及所幻物不异；如师子喻王，取其少许相似处为喻——何以尽取为难？'),
    # —— 伍 论三 · 成就众生（48–63）——
    ('莫着布施·回向涅槃', '须菩提复问：“云何行是法成就众生', 49,
     '汝曹来布施莫着布施——着施生贵乐生我慢堕三恶道；回善法向涅槃，令得须陀洹乃至佛道。'),
    ('四摄渐度', '布施因缘生于四姓及作转轮王', 52,
     '以四摄法摄取众生，渐渐以三乘法令得涅槃；见同行故欢喜赞叹，如慈父见子行善。'),
    ('常作转轮圣王之由', '“若菩萨能如是行般若波罗蜜者', 56,
     '菩萨多生欲界人趣：无色界无形不可化、色界味着禅定、欲天着五欲——世世四事摄众生故作转轮王。'),
    ('破戒有二种', '复有菩萨行檀波罗蜜时', 57,
     '一者持戒因缘不具足如贫人饥寒作贼，二者习恶心好行恶事——因布施生戒。'),
    ('如意珠喻·息瞋', '答曰：以如意珠', 61,
     '以如意珠施之使人皆称意，如入慈三昧人无瞋者；汝所瞋因缘虚诳无定，莫以虚诳事受大罪。'),
    ('二僧斗鬼喻', '如山中有一佛图', 62,
     '山寺鬼房二僧各恃能伏鬼，夜半相斗至明乃知同学——空取相致诤，支解在地但有骨肉。'),
    ('人身难得·佛世难值', '是故菩萨语众生言', 63,
     '莫于根本空中斗诤作罪；人身难得佛世难值好时易过——地狱畜生饿鬼长寿天边地邪见皆不可化。'),
    # —— 陆 论四 · 六度总说（64–70）——
    ('复说六度之由', '答曰：上一度中次第具足五', 66,
     '上一度中次第具足五，今一时总说；先但说六度，今通说三十七品及诸道果。'),
    ('三十七品因缘', '答曰：菩萨供给坐禅者衣服', 68,
     '供给衣服饮食禅鞠禅镇、令得好师好弟子、与骨人令观、与禅经说法——如是等三十七品因缘。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('无所得之辩', [
        ('舍利弗白佛言：“世尊！先说', '无所得是有所得难',
         '难：为无所有众生说法令得无所有法——无所得是有所得？佛答：但诸因缘和合假名众生，住二谛说法，有无二处不染。'),
    ], 45),
    ('幻师喻之辩', [
        ('问曰：幻法咒术实有', '幻师实有而所幻无？',
         '难：众生空菩萨亦空，菩萨不化作众生，何得为喻？答：实相中法尚无何况众生；如师子喻王，取少相似为喻，何以尽取为难？'),
    ], 48),
    ('如意珠之辩', [
        ('问曰：若贫乏者给施令不瞋', '称意之瞋复云何',
         '难：贫乏给施令不瞋可尔，人不得称意恼之令瞋，复云何？答：如意珠施之皆称意，如入慈三昧人无瞋者。'),
    ], 62),
    ('重说六度之辩', [
        ('问曰：住檀波罗蜜行五波罗蜜讫', '何以复更说六度',
         '答：上一度次第具足五，今一时总说；先但说六度，今通说三十七品及诸道果。'),
        ('问曰：三十七品自从心出', '从心出云何可与',
         '答：供给衣服饮食禅鞠禅镇、令得好师好弟子、与骨人令观、与禅经说法——如是等三十七品因缘。'),
    ], 69),
]

# 论中问难（他人发难者）
NANnan = {
    '问曰：幻法咒术实有', '问曰：若贫乏者给施令不瞋', '问曰：三十七品自从心出',
}

# 故事区间：卷末山寺鬼房寓言（真实叙事，含结语）
STORIES = [('如山中有一佛图', '如山中有一佛图')]
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 71, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert jing_mk == [1] and lun_mk == [25], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {26, 36, 46, 60, 65, 67}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'
assert all(i not in QCARD | set(CHAIN_MAP) for i in [0, 70]), '锚落在品题上'

STORY_SET = set()
for sa, ea in STORIES:
    s, e = idx(sa), bt.find_sub(BLOCKS, ea)
    for x in range(s, e + 1):
        STORY_SET.add(x)
assert STORY_SET == {62}, f'故事区间异常: {STORY_SET}'
assert not (STORY_SET & QCARD), '故事块落在问卡上'
CAPTION = {0, 70}
assert not any(i in jing_mk + lun_mk or i in CAPTION for i in STORY_SET), '故事块落在分隔条/品题上'

# 卷首品题 + 卷尾

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论', 'story': '缘'}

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
        if i in STORY_SET:
            H.append(seg_block(b, 'story', no, lab, note)); RENDER_LOG.append((i, 'story'))
            covered.add(i); continue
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

assert idx('须菩提白佛言：“世尊！若菩萨摩诃萨行') == 2
assert idx('答曰：须菩提不疑') == 27
assert idx('答曰：菩萨供给坐禅者衣服') == 68
s1 = 12
s2 = lun_mk[0]   # 25
s3 = 40
s4 = 48
s5 = 64
assert s1 == 12 and s2 == 25 and s3 == 40 and s4 == 48 and s5 == 64

SEC_BOUNDS = [(0, s1 - 1), (s1, s2 - 1), (s2, s3 - 1), (s3, s4 - 1), (s4, s5 - 1), (s5, 70)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 70
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, True, False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 照明菩萨道：无所得而行六度', '经 · 照明品 · ' + zishu(*SEC_BOUNDS[0]),
     '须菩提问云何具足菩萨道，佛答：以方便力行檀，不得施、不得施者、不得受者，亦不远离是法'
     '——是则「照明菩萨道」。舍利弗继问云何习般若：不坏色、不随色；诸法无性，何所取？'
     '——无取般若。菩萨自立如幻师说法度人，住二谛中为众生说法，旷大心大誓庄严，如幻师度众生而实无人可度。'),
    ('贰', '经二 · 行檀成就众生：从布施到尸罗', '经 · 照明品 · ' + zishu(*SEC_BOUNDS[1]),
     '云何行檀成就众生？自布施亦教人布施而莫着布施——不得施者受者，无所得檀是名为檀。'
     '感生刹利大姓、常作转轮圣王，以四摄摄取众生；住檀中令众生持戒、忍辱、精进、入禅、修智慧，'
     '以无漏圣法摄取众生，尸罗为首，余度亦尔。'),
    ('叁', '论一 · 照明即具足：不坏不随', '论释 · ' + zishu(*SEC_BOUNDS[2]),
     '龙树判：须菩提不疑得菩提，但问云何具足——方便力和合六度，照明与具足是一义。'
     '决定得三事堕常颠倒，不得堕断灭边；离二边观布施如菩提相，名为具足。'
     '释「不坏色不随色」：不言常无常苦乐、不立世性微尘自在天诸邪因；菩萨深行性空，初法与胜法次第教化。'),
    ('肆', '论二 · 无所得之辩与幻师配释', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[3]),
     '舍利弗难：先说菩萨毕竟不可得，今为无所有众生说法令得无所有法——无所得是有所得？'
     '佛答无有所得过；旷大心如虚空中种树。若众生先有今无，佛菩萨则有断灭之罪；'
     '幻师配释：以幻事为实求恩惠即是狂人；圣人观幻师与所幻物不异，取少相似为喻。'),
    ('伍', '论三 · 成就众生：自施与如意珠', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[4]),
     '云何行是法成就众生——莫着布施，回善法向涅槃；先自布施令心濡可引导，以四摄摄取众生，'
     '勉大心者发菩提心。破戒有二种，因布施生戒；瞋有二因，如意珠施之皆称意。'
     '卷末出著名寓言：山寺鬼房二僧夜斗——空取相致诤，人身难得、佛世难值。'),
    ('陆', '论四 · 六度总说与三十七品因缘', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[5]),
     '余波罗蜜经中广说故不复解。何以复更说六度？上一次第具足五，今一时总说。'
     '三十七品自从心出，云何是因缘可与？——供给禅具、令得好师、与骨人禅经，'
     '如是等因缘；说摩诃衍法，自行六度亦教他行。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第九十一 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">照明菩萨道 — 不坏不随 — 无取般若 — 自立如幻师 — 住二谛说法 — 四摄取众生 — 二僧斗鬼喻</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十一：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 91
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十一</b>（照明品之余）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷释〈照明品〉第八十一。眼目是「<b>照明菩萨道</b>」：以方便力行六度，不得施者受者
    亦不远离——无所得而行，即照明、即具足。经文前半与舍利弗问答「云何习般若」（不坏不随），
    后半与须菩提问答「云何行檀成就众生」；论中广释，末以山寺鬼房寓言警策「人身难得、佛世难值」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>铜色分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），
    <span class="fu-demo">【论】</span>后是龙树义疏。论中<b>问曰</b>多为龙树自问自答，已升级为问卡；
    「幻师喻难」「称意之瞋」「三十七品从心出」三处是真疑难，标为「问难」。
    左侧<b>节点轨</b>标出全卷三十六重推进。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
      <span><i class="sw sw-verse"></i>缘 · 叙事寓言</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一「照明菩萨道」与无取般若（20 分钟）→ ② 经二「无所得檀是名为檀」（15 分钟）→
    ③ 论一「离二边名为具足」与破邪因（15 分钟）→ ④ 论二无所得之辩与幻师配释（15 分钟）→
    ⑤ 论三如意珠喻与<b>二僧斗鬼</b>寓言（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">照明即具足</div><div class="sub">不决定得亦不远离</div><div class="tap">点击展开</div></div>
    <div class="back">方便力者：不决定得布施等三事，亦不离是三事而行檀波罗蜜——是时照明菩萨道。决定得三事堕常颠倒，不得堕断灭边；离二边观布施如菩提相，如是布施名为具足。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">自立如幻师</div><div class="sub">等心说法 · 不求恩报</div><div class="tap">点击展开</div></div>
    <div class="back">菩萨思惟诸法甚深寂灭相，而众生深着虚诳颠倒——自立如幻师，种种神通变化，说法度人如幻所作，无憎无爱；幻师喻：以幻事为实求恩惠，即是狂人。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">空取相致诤</div><div class="sub">二僧斗鬼 · 人身难得</div><div class="tap">点击展开</div></div>
    <div class="back">山寺鬼房二僧夜半相斗，至明乃知故旧同学——五众无我无人，空取相致斗诤；支解在地但有骨肉。人身难得、佛世难值、好时易过，一堕诸难永不可治。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="以方便力行檀波罗蜜：不得施、不得施者、不得受者，亦不远离是法——「照明」与「具足」是一义；决定得三事堕常颠倒，不得堕断灭边，离二边名为具足。"><b>问一</b>何谓「照明菩萨道」？</div>
  <div class="qz" data-a="诸法无自性可坏可随，但众生颠倒故着——菩萨见诸法无性无根本，见故不懈不退；思惟甚深寂灭相而众生深着虚诳，故自立如幻师，等心说法：悭者教施，瞋者教忍。"><b>问二</b>诸法无性，菩萨凭什么说法度生？</div>
  <div class="qz" data-a="五众无我无人，二僧各空取「鬼」相致斗诤，支解在地但有骨肉——众生亦如是，于根本空中斗诤作罪；故当知人身难得、佛世难值、好时易过，莫失教化之机。"><b>问三</b>「二僧斗鬼」寓言警策什么？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十二</b>　〈净佛国土品〉。照明菩萨道、成就众生之后，菩萨如何庄严清净自己未来成佛的国土——「净佛国土」的深义将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd91-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/91.md 双语对勘版与 split/91.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十一</div>',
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
SEC_SHORT = ['壹 经 · 照明菩萨道', '贰 经 · 行檀成就众生', '叁 论 · 照明即具足',
             '肆 论 · 无所得之辩', '伍 论 · 成就众生', '陆 论 · 六度总说']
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
assert not (set(range(71)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(71)), '有段落未落盘'
assert covered == set(range(71)), f'段落覆盖异常: 缺 {sorted(set(range(71)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, qcards={len(QCARD)}, '
      f'chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
