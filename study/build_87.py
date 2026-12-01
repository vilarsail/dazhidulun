#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十七 · 次第学品之余 + 一心具万行品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / lemma-card / v-jing，SEC_JING 跨节持久（build_85 先例）；
block 76 为独立换题段「◎大智度论释一心具万行品第七十六」，按品题 caption 渲染。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/87.md')
NOTES = os.path.join(ROOT, 'split/87.notes.md')
OUT = os.path.join(ROOT, 'study/87.html')

sys.argv = ['build_87.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十六重推进 ----------------
# (标签, 锚点, 期望块号, 领读)
CHAIN = [
    ('新学·云何次第学', '知诸法无所有性', 2,
     '新学菩萨问：既一切法无所有性，云何次第行、次第学、次第道而得菩提？'),
    ('贤圣皆以无所有得名', '菩萨摩诃萨若初从诸佛闻', 3,
     '佛答：得无所有故是佛乃至须陀洹——一切贤圣皆因无所有而有名。'),
    ('何以不发心', '菩萨摩诃萨如是思惟已', 5,
     '得不得虽同一空，我何以不发心？——为令著有相众生住无所有中。'),
    ('新发意学六波罗蜜', '“是新发意菩萨', 6,
     '新发意菩萨应学六波罗蜜：自行、教人、赞叹、欢喜赞——四种行檀，末归不可得。'),
    ('信解无所有·修六念', '以一切种智相应心', 13,
     '以一切种智相应心信解无所有性，修六念——念佛、法、僧、戒、舍、天。'),
    ('念佛·无所念是念佛', '菩萨摩诃萨念佛，不以色念', 14,
     '不以色受想行识念，不以三十二相念，乃至不以十二因缘念——无所念，是为念佛。'),
    ('无所有则无道无果之难', '所谓念色乃至识', 22,
     '须菩提难：若一切法无所有性，是则无道、无智、无果！'),
    ('为当来世诸比丘问', '我于是法不敢有疑', 24,
     '须菩提自陈不疑：为当来世执空者——「谁垢谁净」将破戒破见堕三恶道。'),
    ('释曰·新学云何行深空', '释曰：须菩提伏受佛语', 26,
     '释经：四禅神通是大菩萨近成佛者所行；新发意未得实相，皆名新学。'),
    ('比智筹量·发心作佛', '尔时，次第学菩萨闻是法', 34,
     '闻是法以比智筹量决定：得不得作佛一等无异——我何以不发心？'),
    ('怨亲平等·具足忍辱', '是菩萨复闻大乘深义', 40,
     '住众生等、法等中，怨亲无定——忍怨故具足忍波罗蜜，是故视怨如亲。'),
    ('四种行檀·施摄众生', '次第行者，四种行六波罗蜜', 46,
     '自行、教人、赞叹、欢喜赞四种行檀；不能具足者的种种欠缺与菩萨大悲。'),
    ('布施成五众·入菩萨位', '是人因是布施，得成戒众', 62,
     '从布施成戒、定、慧、解脱、解脱知见五众，过二乘地入菩萨位。'),
    ('回向净佛国·随世谛行', '菩萨自得禅定等众', 69,
     '持自他功德回向净佛国；先粗后细、先易后难——诸法虽无所有，随世谛行破颠倒。'),
    ('一心具万行·无所得是道', '菩萨见何等利益故', 78,
     '换题〈一心具万行品〉：正以一切法性无所有故，菩萨为众生求菩提。'),
    ('无所得即是道果菩提', '无得相者，有道、有果', 79,
     '佛答：无所得即是道、即是果、即是阿耨多罗三藐三菩提——法性不坏故。'),
    ('云何有十地与无生忍', '若无所得法即是道即是果', 80,
     '须菩提追问：无所得云何有初地十地、无生忍、报得神通？——佛答正以无所得故有。'),
    ('一念具万行之问', '一念中具足行六波罗蜜', 85,
     '云何一念中具足六波罗蜜乃至八十随形好？——皆不远离般若波罗蜜故。'),
    ('施已共之·正回向', '若有人来语菩萨言', 94,
     '人诃布施终不悔；施已与一切众生共之回向菩提——回向者谁？是名正回向。'),
    ('二忍·无生法忍', '尔时，菩萨应修二种忍', 104,
     '众生恶口加害瞋心不起，及一切法无生——知诸法相常不生，是名无生法忍。'),
    ('身精进·心精进', '能具足毗梨耶波罗蜜', 109,
     '身精进飞到东方供养诸佛；心精进不取诸法相，广利益众生而不得众生。'),
    ('住禅过八地不取证', '能具足禅波罗蜜', 117,
     '住禅波罗蜜逆顺入八背舍九次第定，过八地入菩萨位，不中道取道果。'),
    ('无所有般若·不受一切法', '修具足般若波罗蜜', 122,
     '于诸法不见定实相，信解无所有相；得菩提时国土资生之物皆无有主。'),
    ('问答俱无所有·着心之别', '须菩提意谓：无所有中不应发心', 131,
     '释曰：法一而心异——问者以着心问，答者以无著心答；毕竟空何妨发心。'),
    ('无所得布施无差别', '云何无所得布施', 140,
     '不得施者受者财物而行布施——无所得法中，布施乃至神通无有差别。'),
    ('寂灭舍乐·入众生中', '得无生法忍菩萨，行是六波罗蜜为难', 149,
     '无生忍菩萨应受涅槃乐而舍之，入众生中受种种身——是则为难，有大恩分。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
# 本卷十六处问答皆龙树自设（自问自答），无他宗问难，NANnan 为空。
ROUND_GROUPS = [
    ('新学行空之辩', [
        ('问曰：若如是人是新学',
         '新学何以教观深空？',
         '答：无所有毕竟空和合布施持戒——如小儿服药，须蜜乃下。'),
    ], 30),
    ('发心之辩', [
        ('问曰：若知诸法毕竟空无所有者',
         '既知毕竟空，何以复言发心？',
         '答：毕竟空无所障碍，何妨发心？'),
        ('问曰：若不障发心，亦应不障不发心',
         '何不安住而受诸勤苦？',
         '答：亲里受苦如得良药，云何不与；心未深入故发心集功德。'),
    ], 41),
    ('三事之辩', [
        ('问曰：次第行、次第学、次第道，有何差别',
         '行、学、道有何差别？',
         '答：或言义一语异；或言布施名行、持戒名学、智慧名道——正见为道体。'),
        ('问曰：何以名“次第”',
         '何以名「次第」？',
         '答：空法难解，次第行得力故能成就——如缘梯从一初桄渐上。'),
    ], 46),
    ('先施之辩', [
        ('问曰：是菩萨布施时，先施何等人',
         '布施先施何等人？',
         '答：先供养诸佛圣人，次持戒人，次中人，乃至五逆畜生——以施摄一切众生。'),
        ('问曰：如是种种，应先施何者',
         '种种说法，究竟先施谁？',
         '答：一切众生皆是福田；悲心多者先施贫者，分别心多者先供诸佛。'),
    ], 56),
    ('施物之辩', [
        ('问曰：经何以不言“与衣食等”',
         '何以言「须食与食」？',
         '答：须食与饮、须饮与衣，不称受者意故福德少。'),
        ('问曰：有人若羞、若怖',
         '羞怖不能言，云何知所须？',
         '答：观其相貌随时所须，或知他心，随意而与。'),
    ], 62),
    ('五众之辩', [
        ('问曰：菩萨应行六波罗蜜、入菩萨位，此中何以说“五众”',
         '何以说「五众」？',
         '答：法虽一，种种异名说故无咎。'),
        ('问曰：若尔者，何以不但说诸波罗蜜名',
         '何以不说诸波罗蜜名？',
         '答：和合众戒摄一切戒——如一人不名为军，和合多人乃成为军。'),
    ], 69),
    ('六念易行之辩', [
        ('问曰：六念中亦言“不以色念佛”',
         '念佛无相，云何言「易」？',
         '答：有法共行故名易——如服苦药以蜜下之；柔软易行不生邪见。'),
    ], 73),
    ('问答俱空之辩', [
        ('问曰：问者、答者俱言“无所有”',
         '问答俱言无所有，云何分别？',
         '答：法一而心异——问者以着心问，答者以无著心答。'),
    ], 131),
    ('更问之辩', [
        ('问曰：此事佛已先答',
         '佛已先答，何以更问？',
         '答：新发意闻空生着、破着又着所破法——为是人故更问。'),
    ], 139),
    ('一念之辩', [
        ('问曰：须菩提何以故问',
         '何以问「一念中行六度」？',
         '答：初发心著有无重故渐次行；今有无悉舍，无所不能。'),
    ], 146),
    ('割截之辩', [
        ('问曰：生身菩萨贪惜未除故',
         '无生忍菩萨割截无痛，何恩之有？',
         '答：得无生忍舍寂灭乐入众生中受种种身——是则为难；悕望施不如清净施。'),
    ], 151),
]

PREF_LEADS = {}
STORIES = []
NANnan = set()
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 152, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
pin_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('大智度论释一心具万行品')]
assert jing_mk == [1, 77] and lun_mk == [25, 128] and pin_mk == [76], \
    f'经论标记异常: {jing_mk}/{lun_mk}/{pin_mk}'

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

# 小问卡：以「问曰」起头的回合首块（block 141 以引文起头，作论声部不升卡）
QCARD = {s for s, _, _, _, _, _ in ROUND_SPANS if BLOCKS[s]['orig'].startswith('问曰：')}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}异常'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk + pin_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条/品题上'

CAPTION = {0, 76, 151}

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
    return ('<div class="qcard has-trans"><span class="qk">问</span>'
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

a1 = idx('从初发意，自行持戒')
a2 = idx('所谓念色乃至识')
a3 = idx('次第行者，四种行六波罗蜜')
a4 = idx('是人因是布施，得成戒众')
a5 = idx('大智度论释一心具万行品第七十六')
a6 = idx('云何菩萨摩诃萨不远离般若波罗蜜故')
assert a1 == 7 and a2 == 22 and a3 == 46 and a4 == 62 and a5 == 76 and a6 == 87

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, lun_mk[0] - 1),
              (lun_mk[0], a3 - 1), (a3, a4 - 1), (a4, pin_mk[0] - 1),
              (pin_mk[0], a6 - 1), (a6, lun_mk[1] - 1), (lun_mk[1], 151)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 151
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, True, True, False, False, False, False, True, False]

SECTIONS = [
    ('壹', '经一 · 次第学品之余：新学云何次第学', '经 · 次第学品 · ' + zishu(*SEC_BOUNDS[0]),
     '须菩提问：新学菩萨于诸法无所有性中，云何次第行、次第学、次第道？佛答：贤圣皆以得'
     '无所有得名；新发意应学六波罗蜜，四种行檀——自行、教人、赞叹、欢喜赞，末归自性'
     '无所有、皆不可得。'),
    ('贰', '经二 · 六度四行与六念', '经 · 次第学品 · ' + zishu(*SEC_BOUNDS[1]),
     '从初发意自行持戒、羼提、毗梨耶、禅、般若，一一四种行而皆不可得；'
     '次修六念：不以色念佛、无所念是念佛，念法僧戒舍天亦如是——是名次第行学道。'),
    ('叁', '经三 · 无所有则无道无果之难', '经 · 次第学品 · 三段',
     '须菩提难：若一切法无所有性，是则无道、无智、无果！佛反问：汝见色性实有不？'
     '末以「为当来诸比丘」陈问——恐执空者言谁垢谁净，破戒破见堕三恶道。'),
    ('肆', '论一 · 新学行深空与发心之辩', '论释 · 四回合 · ' + zishu(*SEC_BOUNDS[3]),
     '释曰：新发意虽无量劫发意未得实相皆名新学；无所有毕竟空和合布施持戒，如小儿服药'
     '须蜜乃下。发心之辩两回合：毕竟空何妨发心；怨亲平等、忍怨具足忍波罗蜜。'
     '末释行、学、道三事差别与「次第」名义——如缘梯从一初桄渐上。'),
    ('伍', '论二 · 四种行檀与施摄众生', '论释 · 四回合 · ' + zishu(*SEC_BOUNDS[4]),
     '释四种行檀：自行、教人、赞叹、欢喜赞各各不能具足的因缘；先施何等人两回合——'
     '圣人、持戒者、中人乃至五逆畜生皆是福田；须食与食、观相貌知所须两回合。'),
    ('陆', '论三 · 布施成五众与六念易行', '论释 · 三回合 · ' + zishu(*SEC_BOUNDS[5]),
     '布施成戒定慧解脱解脱知见五众，过二乘地入菩萨位；五众之辩两回合——法一异名、'
     '和合众戒如多人为军。末释六念何以言「易」：有法共行，如服苦药以蜜下之。'),
    ('柒', '经四 · 一心具万行：无所得是道', '经 · 一心具万行品 · ' + zishu(*SEC_BOUNDS[6]),
     '换题〈一心具万行品〉第七十六。正以一切法性无所有故，菩萨为众生求菩提；'
     '无所得即是道、即是果、即是阿耨多罗三藐三菩提；云何一念中具足万行——'
     '皆不远离般若波罗蜜故。'),
    ('捌', '经五 · 一念具万行·无相六度', '经 · 一心具万行品 · ' + zishu(*SEC_BOUNDS[7]),
     '无相心无漏心布施、持戒、忍辱、精进、禅、般若——不见是法乃至不见一切佛法。'
     '施已共之回向是名正回向；二忍与无生法忍；身精进心精进；住禅过八地不取证；'
     '无所有般若不受一切法。'),
    ('玖', '论四 · 着心问与无所得之答', '论释 · 三回合 · ' + zishu(*SEC_BOUNDS[8]),
     '问者以着心问、答者以无著心答；毕竟空于诸法无所障碍，何妨发心。无所得布施乃至'
     '神通无差别；一念者得无生法忍安住无漏心。末辨割截之难：舍寂灭乐入众生中，'
     '是则为难，有大恩分。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷八十七 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">次第学品之余 — 新学次第行 — 六念 — 无所有发心之辩 — 一心具万行 — 无所得是道</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十七：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 87
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十七</b>（次第学品之余 · 一心具万行品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷含两品：〈次第学品〉之余——新学菩萨如何在「无所有」中<b>次第行、次第学、次第道</b>（六度四行、六念）；〈一心具万行品〉——<b>无所得即是道、即是果、即是阿耨多罗三藐三菩提</b>，不远离般若故一念中具足万行。全卷眼目：<b>毕竟空无所障碍，何妨发心</b>。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>本卷两度换题，经论交替四段：分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>推进。左侧<b>节点轨</b>标出全卷二十六重推进，紫签<b>回合</b>标出论中十六场攻防。</p>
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
    <p>① 经一「新学次第学」与论一「发心之辩」（25 分钟）→ ② 论二「先施之辩」（15 分钟）→ ③ 论三「五众之辩·六念易行」（10 分钟）→ ④ 经四「无所得是道」（15 分钟）→ ⑤ 经五「二忍·身精进心精进」与论四「割截之辩」（25 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">次第学如缘梯上</div><div class="sub">空法难解 · 次第行得力</div><div class="tap">点击展开</div></div>
    <div class="back">一切法无所有性，新学菩萨云何修？——四种行六波罗蜜、修六念，先粗后细、先易后难；如小儿服药须蜜乃下，如缘梯从一初桄渐上，虽高难亦能至。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">毕竟空何妨发心</div><div class="sub">无所得即是道果菩提</div><div class="tap">点击展开</div></div>
    <div class="back">问答俱言无所有，法一而心异：问者以着心问，答者以无著心答。正以无所有空故能发心；无所得即是道、即是果、即是阿耨多罗三藐三菩提，法性不坏故。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">舍寂灭乐，入众生中</div><div class="sub">无生忍菩萨行六度为难</div><div class="tap">点击展开</div></div>
    <div class="back">得无生法忍菩萨本应受涅槃乐，却舍此寂灭乐，入众生中受种种身——或为贱人、或为畜生等，是则为难，有大恩分；悕望身施不如清净施。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="佛答：贤圣皆以得无所有得名；新学应四种行六波罗蜜、修六念——无所有毕竟空和合布施持戒，如小儿服药须蜜乃下；先易后难，如缘梯渐上。"><b>问一</b>新学菩萨于「无所有」中云何次第学？佛怎么教？</div>
  <div class="qz" data-a="得无所有故是佛乃至须陀洹——若执着空相而言「谁垢谁净」，将破戒破见堕三恶道；须菩提不疑，为当来执空之比丘问，我常修无诤三昧怜愍众生故问。"><b>问二</b>须菩提自言不疑，何以还问「无所有则无道无果」？</div>
  <div class="qz" data-a="不得施者、受者、财物而行布施；住无漏心中不见谁施谁受谁物，乃至不见阿耨多罗三藐三菩提——离一切相心布施，是名不二相，故布施乃至神通无差别。"><b>问三</b>云何「无所得布施乃至神通无差别」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十八</b>　〈六喻品〉第七十七。六个譬喻将一一展开——下一卷见。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd87-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/87.md 双语对勘版与 split/87.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十七</div>',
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
assert not (set(range(152)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(152)), '有段落未落盘'
assert covered == set(range(152)), f'段落覆盖异常: 缺 {sorted(set(range(152)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
