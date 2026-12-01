#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十五 · 七喻品(余) + 平等品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / v-jing / jing_next（build_55/85 先例）；品题 caption（build_85 先例）。
本卷为「经七喻问答 + 论释设问」双层：经文七喻排比（梦/镜像/响/焰/城/幻/化），
论中四组我见四问四答与日出牛喻，回合密集。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/95.md')
NOTES = os.path.join(ROOT, 'split/95.notes.md')
OUT = os.path.join(ROOT, 'study/95.html')

sys.argv = ['build_95.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷四十重推进 ----------------
CHAIN = [
    # —— 壹 经一 · 七喻品：无性法中云何有业果（2–19）——
    ('无性难：云何有六道', '须菩提白佛言：“世尊！若诸法性', 2,
     '须菩提总问：诸法无性、非佛所作，凭什么说有六道、有圣果、有如来？'),
    ('无性法无业无果报', '“世尊！无性法', 3,
     '佛印可：「无性法无业无果报，无性常是无性」——凡夫不知，随业受身。'),
    ('道果皆无性', '“如须菩提所言', 4,
     '佛反问：道与须陀洹果乃至一切种智也无性吗？——无性法不能得无性法，一相无相。'),
    ('凡夫所著无毫发实', '须菩提白佛言：“世尊！凡夫', 6,
     '佛答：凡夫所著起业处，无如毛发许实事，但颠倒故——下启七喻。'),
    ('梦喻起问', '“须菩提！于汝意云何？如梦中', 7,
     '七喻之首：梦中受五欲，有实住处不？——诸法有漏无漏、有为无为，无不如梦。'),
    ('镜像·响·焰喻', '“于汝意云何？镜中像有实事', 11,
     '镜像诳小儿、深涧响无实音、阳焰诳无智人眼——皆无业因缘，不可说垢净。'),
    ('揵闼婆城·幻·化喻', '“于汝意云何？揵闼婆城', 15,
     '蜃楼无城有城想、幻师所作空无实事、佛化人无有实事——七喻收尾同归毕竟空。'),
    ('空相中无垢净者', '佛告须菩提：“于意云何？', 19,
     '七喻归结一问：空相中有垢者净者不？——住我我所者有垢净，实见者不垢不净。'),
    # —— 贰 论一 · 七喻品论释（23–48）——
    ('重问之答：所因事异', '答曰：义虽一，所因事异', 23,
     '般若甚深难解，钝根者闻空着空——须菩提经将讫，为众生处处重问。'),
    ('颠倒愚痴·五道假名', '是中佛解其所难', 27,
     '颠倒即四颠倒、愚痴即三界无明；从颠倒所生业果根本不实——五道皆空但有假名。'),
    ('贤圣果皆无所有', '又汝难诸贤圣', 28,
     '贤圣以断颠倒差别立名；颠倒不实故无所断，「果」即是「断」，修道必用三三昧。'),
    ('虚实相待·佛答不', '须菩提意：若但颠倒故', 30,
     '须菩提疑：有颠倒应有实（虚实相待）？——佛答：但颠倒故生着，无毫厘许实事。'),
    ('不实中有差别', '虽二法皆不实', 35,
     '十善十不善皆虚诳而杀堕恶道、不杀生天；慈破瞋、施破悭——不实而能相破。'),
    ('梦譬·觉者无所见', '是故佛说：“诸法无有根本', 36,
     '梦力虽无实事而有种种闻见；凡夫无明颠倒故妄有所见，圣人觉悟则无所见。'),
    ('无作者故无缚无解', '答曰：虽有是说，是事不然', 40,
     '破阿毗昙垢净分别：众生无所属、无作者——如畏火舍离，非火离火。'),
    ('我见无定缘', '答曰：若以五众中定生我见', 45,
     '若五众定生我见，于他五众何不生？——我见无定缘，但颠倒故生。'),
    ('实见者不垢不净', '又实见者无垢无净', 48,
     '见诸法实相而不着名无垢，实相无相可取名无净；八圣道中不着是名无净。'),
    # —— 叁 经二 · 平等品：诸法平等相，我说是净（51–69）——
    ('见实不实皆不垢净', '须菩提白佛言：“世尊！见实者', 51,
     '承上品问：见实者不垢不净，见不实者亦不垢不净——无所有中、所有中皆无垢净。'),
    ('平等相是净·世谛说', '佛告须菩提：“是诸法平等相', 52,
     '佛答：诸法平等相说是净——如、法性、实际，有佛无佛常住；世谛故说。'),
    ('如梦如化云何发愿', '须菩提白佛言：“世尊！若一', 53,
     '须菩提难：一切法如梦如化，云何菩萨发心具足六度神通、放大光明说法？'),
    ('助道不益果', '“须菩提！是一切法皆是忆想', 55,
     '佛答：不实法不能具足诸法；然一切法能助道、不能益果——时雨益草木不益虚空。'),
    ('无所取·为众生求', '“是菩萨摩诃萨不取般若', 56,
     '不取般若是有法故得一切种智；用不可取相法不能得不可取相法——但为众生故求。'),
    ('甘露性·不动心', '“是菩萨行般若波罗蜜时，见', 57,
     '离颠倒已置甘露性中；动心念心戏论心皆舍，自无所著亦教众生无所著。'),
    ('世谛得道·二法无果', '须菩提白佛言：“世尊！世尊得', 58,
     '佛得诸佛法，世谛故说、第一义中无得无得者；行二法无道无果，不二法亦无。'),
    ('平等无能行无能到', '须菩提白佛言：“世尊！诸法无', 60,
     '除平等更无余法；凡夫圣人不能行不能到——须菩提惊问：佛亦不能行？'),
    ('三宝现世·佛力分别', '“世尊！若无分别诸凡夫人', 64,
     '平等中无分别，云何有三宝现世间？——佛宝法宝僧宝即平等，唯佛有力分别无相。'),
    ('诸法各各相异难', '须菩提白佛言：“世尊！如佛于', 66,
     '色相异乃至佛相异，云何异相中不作分别？——空中各各相不可得，非离凡夫非离佛。'),
    ('非有为非无为', '须菩提白佛言：“世尊！是平等', 69,
     '平等非有为非无为，二法不合不散一相无相；第一义中不动而行菩萨事。'),
    # —— 肆 论二 · 平等品论释（71–115）——
    ('释曰·断常皆不成垢净', '释曰：须菩提思惟', 71,
     '「无所有」断灭见故不应有垢净、「所有」常见故亦不应有垢净——须菩提之问的义脉。'),
    ('为新发意故问', '须菩提从佛闻诸法平等相', 76,
     '须菩提解平等旨趣，为新发意菩萨问：无根本法中云何发愿具足诸法？'),
    ('助道因缘·时雨喻', '即时众中听者心生懈怠', 79,
     '佛说布施等是助道因缘：邪行谬错名不实、直行不谬即助道；如时雨益草木不益虚空。'),
    ('布施庄严·方便引导', '答曰：佛此中说：布施等不', 81,
     '布施等不具足不能成就众生；菩萨庄严身与音声，以方便力引导众生——为众生故行。'),
    ('甘露性·第一利益', '是菩萨行般若波罗蜜时，无众', 89,
     '助道法名甘露性，行是法得至涅槃；自得无所著亦令众生得——名第一利益众生。'),
    ('世谛得道·无得者', '尔时，须菩提问：“佛于道场', 92,
     '佛得法是世谛得？第一义得？——世俗语言故说得，是中无得者无得法，二法皆是世谛。'),
    ('不二法门之会通', '答曰：不二入是真实圣法', 96,
     '会通《维摩诘经》：不二法破各各别相，破已还舍不二相——非二非不二方是中道。'),
    ('平等假名·出过一切', '须菩提白佛言：“若诸法无所', 97,
     '离有性无性假名平等；一切处不取平等相、亦不言无——不妨行诸善法。'),
    ('无能行无能到', '复次，平等无能行、无能到', 100,
     '凡夫平等乃至佛平等皆一平等无二无分别；佛即是平等故不行不到，非智慧少故。'),
    ('日出照明·牛喻一异', '如牛，角、足、尾等诸分边', 108,
     '诸分多牛法一，一不作多多不作一；不一不异亦破——入平等中始如实得牛相。'),
    ('平等非有为非无为', '须菩提以平等相大利益', 113,
     '有为虚诳、无为无生住灭故无法；因有为故有无为——如离长无短，相待而立。'),
    ('牢狱穿墙喻', '答曰：“无为法”无分别故', 115,
     '破有为即是无为，更无异法——如人闭牢狱穿墙得出，破壁是空更无异空。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
# (组名, [(锚点, 回合题, 领读), ...], 组止点[anchor 或 block 索引])
ROUND_GROUPS = [
    ('重问之辩', [
        ('问曰：佛已处处答是事',
         '佛已答过，须菩提何以复问？',
         '答：义虽一、所因事异；钝根闻空着空，经将讫故为众生处处重问。'),
        ('问曰：须菩提以“有”难',
         '以「有」难「空」，佛云何可其意？',
         '答：可其说「诸法空常住」，不可其难「云何分别有六道」——其难欲破空故。'),
    ], 27),
    ('虚实之辩', [
        ('问曰：诸佛所行实义',
         '毕竟空非实耶？',
         '答：第一义空亦因分别凡夫颠倒故说；无颠倒则亦无第一义。'),
        ('问曰：若二俱不实',
         '二俱不实，云何得解脱？',
         '答：第一义实清净；如人手垢不还以垢洗——不实中有差别故。'),
    ], 36),
    ('垢净之辩', [
        ('问曰：若分别诸法',
         '阿毗昙明立垢净，岂不然耶？',
         '答：众生无所属、无作者，无作法无缚无解；畏火舍离非火离火。'),
    ], 42),
    ('我见之辩', [
        ('问曰：我虽无，我见实有',
         '我虽无，我见实有？',
         '答：无我则我见无所缘，无所缘云何得生。'),
        ('问曰：虽无我，于五众中邪行',
         '于五众中谓有我，生我见？',
         '答：若五众定生我见，于他五众何不生？——我见无定缘。'),
        ('问曰：若颠倒生，何以故但自',
         '何以只于己身生见？',
         '答：颠倒狂错不应求实；无始来自于相续五众中生着故。'),
    ], 48),
    ('助道之辩', [
        ('问曰：若菩萨知诸法实相',
         '知实相矣，何用行布施等？',
         '答：布施不具足不能成就众生；为成就众生故行檀而不取檀。'),
    ], 84),
    ('自利利他之辩', [
        ('问曰：如余处：“菩萨自利益',
         '何以但说利他，不说自利？',
         '答：入道人下中上三等；上者但为他人行善法，自供养者不得其福。'),
        ('问曰：是事不然！下者',
         '但利他不能自利，云何言「上」？',
         '答：若自为身行道是则断灭；但为众生故行，自利则为具足。'),
    ], 89),
    ('无所著之辩', [
        ('问曰：上说“但利益众生',
         '何以又说「自得无所著」？',
         '答：不得已故——自无智慧何能利人；功德不可如财物转施。'),
    ], 92),
    ('世谛得道之辩', [
        ('尔时，须菩提问：“佛于道场',
         '佛得诸佛法，依何谛而得？',
         '须菩提意：世谛得则虚妄，第一义得则无得者——两头皆难。'),
        ('须菩提复问：“世尊！若用二法',
         '不二法有道有果不？',
         '答：二法无道无果，不二法亦无——用是法得、用是法不得皆戏论。'),
        ('问曰：余处说“二法是凡夫法',
         '维摩「不二法门」岂不赞不二？',
         '答：不二入是真实圣法；但取相生着则毁赞不定，非二非不二方是中道。'),
    ], 97),
    ('平等之辩', [
        ('问曰：先处处说：诸法即是平等相',
         '既诸法即平等，何以言「出过一切法」？',
         '答：平等从凡夫邪行中出，非从色等法体中出——法体与法中行二种。'),
    ], 100),
    ('日出牛喻之辩', [
        ('问曰：诸佛如日出',
         '佛但照明如日出，何须言「分别」？',
         '答：知有二种——凡夫虚妄知与如实知；佛于寂灭相中分别而不堕戏论。'),
    ], 110),
    ('有为无为辩', [
        ('问曰：“有为法”是无常',
         '有为无常、无为是常，云何相待？',
         '答：无为无分别故无相，破有为故名无为——如牢狱穿墙，更无异空。'),
    ], 116),
]

PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：诸佛所行实义', '问曰：若二俱不实',
          '问曰：若分别诸法', '问曰：我虽无，我见实有',
          '问曰：虽无我，于五众中邪行', '问曰：若颠倒生，何以故但自',
          '问曰：是事不然！下者', '问曰：诸佛如日出',
          '问曰：“有为法”是无常'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 119, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [1, 50] and lun_mk == [21, 70], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {22, 25, 31, 33, 39, 42, 44, 46, 80, 84, 86, 90, 95, 98, 105, 114}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 49}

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
a2 = idx('◎大智度论释平等品')
a3 = lun_mk[1]
assert a1 == 21 and a2 == 49 and a3 == 70

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, a3 - 1), (a3, 117)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 117
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 七喻品：无性法中，云何有业果六道', '经 · 七喻品(余) · ' + zishu(*SEC_BOUNDS[0]),
     '须菩提最后之难：诸法无性、非佛所作，凭什么说有六道差别、有圣果、有如来？佛印可'
     '「无性法无业无果报」，再以梦、镜像、响、焰、揵闼婆城、幻、化七喻排比作答——'
     '凡夫所著无如毛发许实事，末归结于「空相中无垢净者」。'),
    ('贰', '论一 · 钝根生着与「不实中有差别」', '论释 · 四回合 · ' + zishu(*SEC_BOUNDS[1]),
     '龙树释重问之由：般若甚深，钝根闻空着空。颠倒愚痴所生业果根本不实，五道但有假名；'
     '然不实中有差别——杀堕恶道、不杀生天。继以阿毗昙垢净之难与我见四问四答，'
     '收于「实见者不垢不净」。'),
    ('叁', '经二 · 平等品：诸法平等相，我说是净', '经 · 平等品 · ' + zishu(*SEC_BOUNDS[2]),
     '换题〈平等品〉：佛答「诸法平等相是净」，世谛故说。须菩提追问：一切法如梦如化，'
     '云何发愿具足六度？——不实法助道而不益果；无所取、置甘露性；平等无能行无能到，'
     '三宝现世唯佛力分别，平等非有为非无为。'),
    ('肆', '论二 · 指月与牛喻：于平等不动而分别诸法', '论释 · 七回合 · ' + zishu(*SEC_BOUNDS[3]),
     '龙树逐段释平等：听者取相，如观指不视月；布施等是助道，为众生故行；'
     '世谛故说得道，不二法破已还舍。牛喻一异俱破，牢狱穿墙喻无为——'
     '「于平等不动而分别诸法」总收全卷。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷九十五 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">七喻品(余) — 无性法无业果 — 七喻排比 — 平等品 — 平等相是净 — 无能行无能到 — 牛喻一异</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十五：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 95
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十五</b>（七喻品余 · 平等品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷两品：〈七喻品〉之余——须菩提以「诸法无性」问六道业果，佛以<b>梦、镜像、响、焰、揵闼婆城、幻、化</b>七喻答：凡夫所著无如毛发许实事；〈平等品〉——「诸法平等相，我说是净」，平等中凡圣不别，而佛于平等不动中分别诸法。全卷眼目：<b>不实中有差别</b>。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>推进。左侧<b>节点轨</b>标出全卷四十重推进，紫签<b>回合</b>标出论中攻防；经中短问答以「经文」卡呈现。</p>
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
    <p>① 经一七喻通读（15 分钟）→ ② 论一：虚实之辩与我见四问（25 分钟）→ ③ 经二「平等相是净」（15 分钟）→ ④ 论二：指月喻、不二法门、牛喻一异（25 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">七喻归一：空相无垢净</div><div class="sub">梦·镜像·响·焰·城·幻·化</div><div class="tap">点击展开</div></div>
    <div class="back">梦中受五欲、镜像诳小儿、响无实音、焰诳无智眼、蜃楼无城想、幻化无实事——七喻同证：凡夫所著无如毛发许实事。住我我所者有垢净，实见者不垢不净。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不实中有差别</div><div class="sub">杀堕恶道 · 不杀生天</div><div class="tap">点击展开</div></div>
    <div class="back">十善十不善虽同属虚诳有为，而善不善有差别；慈破瞋、施破悭，虽二事俱不实而能相破。「不实」不废因果修行——这是般若不堕断灭的关键。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">于平等不动而分别诸法</div><div class="sub">佛宝法宝僧宝即平等</div><div class="tap">点击展开</div></div>
    <div class="back">平等中凡圣不别、无能行无能到（佛即是平等故不行不到）；然唯佛有力于空无相中分别凡圣——如日出照明万物而不转物相，分别时不着一异，即是不动。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="无性法无业无果报，凡夫不着则无业；但凡夫人不入圣法、不知无性相，颠倒愚痴故起种种业，随业得六道身——无性而业果宛然，是颠倒力，非实法力。"><b>问一</b>诸法无性，为什么还有六道业果？</div>
  <div class="qz" data-a="十善十不善皆有为虚诳，但杀生堕恶道、不杀生天；慈破瞋、施破悭——虽俱不实而能相破。世谛中因果不乱，第一义中毕竟空，二者不相妨。"><b>问二</b>既然一切不实，善恶何以还有差别？</div>
  <div class="qz" data-a="凡夫平等、须陀洹平等、佛平等皆一平等无二；佛即是平等，故不能于自性中行到——如指不自触。佛虽不行不到，却于寂灭相中分别诸法而不堕戏论，如日出照明万物。"><b>问三</b>为什么说「平等无能行无能到」，连佛也不行不到？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十六</b>　〈涅槃如化品〉第八十七与〈萨陀波仑品〉第八十八开篇：一切法皆是化，唯无诳相涅槃非如化；般若经卷末以萨陀波仑（常啼）菩萨本生示范「云何求般若」。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd95-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/95.md 双语对勘版与 split/95.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十五</div>',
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
    if k == len(SECTIONS) - 1:
        H.append('<div class="caption">大智度论卷第九十五'
                 '<span class="ctrans">《大智度论》第九十五卷</span></div>')
        RENDER_LOG.append((118, 'caption'))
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
covered.add(118)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(119)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(119)), '有段落未落盘'
assert covered == set(range(119)), f'段落覆盖异常: 缺 {sorted(set(range(119)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
