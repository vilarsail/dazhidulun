#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十二 · 净佛国土品第八十二（上）· 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
结构先例：build_85（品题 caption、SEC_JING 跨节持久经声部）、build_61（回合组）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/92.md')
NOTES = os.path.join(ROOT, 'split/92.notes.md')
OUT = os.path.join(ROOT, 'study/92.html')

sys.argv = ['build_92.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十五重推进 ----------------
CHAIN = [
    ('经·何等是菩萨道', '尔时，须菩提作是念',
     '须菩提心念问道，佛答：六波罗蜜乃至一切法皆是菩萨道——无有一法菩萨不应学。'),
    ('经·无戏论中作戏论？', '须菩提白佛言：“世尊！若一切法空',
     '一切法空，何以分别此彼世间出世间？——正因实空，菩萨方能得菩提。'),
    ('经·定性不可得', '“须菩提！若世间众生知一切法空',
     '众生实不知空，故佛得菩提后分别诸法为说；菩萨思惟诸法但从和合因缘起假名。'),
    ('经·教化无所著', '“须菩提！菩萨摩诃萨如是思惟',
     '观众生在虚妄中行——着不实法者易度；教化布施持戒而不令着。'),
    ('经·行道无所住', '“须菩提！是菩萨摩诃萨如是行菩萨道',
     '六度、四禅、诸果皆行而不住——初禅相空，行者空，所用法亦空。'),
    ('经·二因缘不住', '须菩提白佛言：“世尊！何因',
     '一者诸道果性空无住处，二者不以少事为足——一心向菩提，能生菩提道。'),
    ('经·无生云何生道', '须菩提白佛言：“世尊！若一切诸',
     '一切法无生，云何菩萨能生菩提道？——无生者无所作无所起。'),
    ('经·法相常住', '须菩提白佛言：“世尊！有佛无佛',
     '有佛无佛法相常住；众生不知法住，故菩萨为众生生菩提道拔出生死。'),
    ('经·四句问菩提', '须菩提白佛言：“世尊！用生道',
     '用生道得不？不生道得不？非生非不生道得不？——三问三否。'),
    ('经·菩提即是道', '佛言：“不也！”须菩提言',
     '非道非非道得菩提——菩提即是道，道即是菩提。'),
    ('经·佛即是菩提', '须菩提白佛言：“世尊！若菩提即是',
     '菩提即道，菩萨未作佛应已成佛？佛反问：佛得菩提不？——具足功德住金刚三昧，一念相应慧故名佛。'),
    ('经·云何净佛国土', '须菩提白佛言：“世尊！云何菩萨摩',
     '换题净佛国土：从初发意自除身口意粗业，亦净他人三业。'),
    ('经·粗业之相', '“复次，须菩提！悭贪心',
     '悭贪六心、戒不净、离三十七品三解脱门、贪二乘果证——皆名菩萨粗业。'),
    ('论·不问而心念', '释曰：上来须菩提常种种',
     '会众疑须菩提已体寂灭犹多问，故不问而心念；亦有深定者不好语言欲得法利。'),
    ('论·佛何以言答', '答曰：佛身色视无厌足',
     '佛身色视无厌足，声亦如是——虽语而不妨细禅定行；随问随念而答。'),
    ('论·须菩提问意', '须菩提闻是六波罗蜜等诸法',
     '闻六波罗蜜等甚深不能得其边，故问何等是道；佛知其意，为增益诸菩萨故答。'),
    ('论·菩萨道三阶', '六波罗蜜是菩萨初发心道',
     '六度多为众生、三十七品但求涅槃、十八空出过二乘——三种皆生身菩萨所行。'),
    ('论·法性生身菩萨', '今又“一切法皆是菩萨道”',
     '一切法皆是道，法性生身菩萨所行——不见诸法好恶，安立平等相；一法不学不得一切种智。'),
    ('论·法定有则坏三宝', '若法实定有、不空者',
     '若法定有则无四谛三宝；今实空而众生愚痴着——菩萨起悲心求佛力分别说。'),
    ('论·毕竟空亦不着', '菩萨行菩萨道时，从初发意',
     '因缘各各和合乃至毕竟空；般若是母，佛子不应随逐虚诳法——毕竟空中亦不着。'),
    ('论·聚土为谷喻', '观众生心行所趣',
     '儿戏聚土为谷、草木为鸟兽——所著非真，长大自休；得慧眼时大自惭愧，如狂病醒悟。'),
    ('论·热金丸喻', '菩萨知众生易度已',
     '教化布施可得饶财而莫自高——诸法从因缘生无自性，着则生恼，如热金丸捉则烧手。'),
    ('论·无生为谁说', '须菩提白佛：“若一切法无生',
     '佛可其意：诸法无生处处说，非为凡夫，但为得无作解脱、不起三业者说。'),
    ('论·道与非道平等', '复问：“世尊！佛自说',
     '法相常住而凡夫不知；但为除颠倒故名道——若决定有道可著，即复是颠倒。'),
    ('论·生道如热金丸', '须菩提复问：“云何可得菩提',
     '观有为生灭相谓实名生道——佛言不也，如先热金丸喻。'),
    ('论·四句不得菩提', '须菩提问：“若不以四句',
     '不以道不以非道则得菩提——菩提是诸法实相，无有变异。'),
    ('论·水入大海一味', '一切法入“菩提”中',
     '一切法入菩提皆寂灭相，如水入海同为一味——菩提性即道性；因果不一不异。'),
    ('论·得菩提故名佛', '答曰：先有三十二相庄严身',
     '三十二相庄严身、功德庄严心而不名佛，得菩提故名佛——菩提即五众实相。'),
    ('论·金刚三昧一念相应', '复次，今佛更答须菩提',
     '菩提虽寂灭相，菩萨具足诸功德住金刚三昧，一念相应慧得菩提，于一切法中自在名佛。'),
    ('论·何等是一佛土', '答曰：“佛土”者，百亿日月',
     '百亿须弥山为三千大千世界，无量无边世界名一佛土。'),
    ('论·庄严为令易度', '佛于此中施作佛事',
     '佛昼三时夜三时以佛眼观众生；国土无乏少、树出法音——庄严佛土为令众生易度。'),
    ('论·内净则外净', '自身净亦净他人',
     '内法与外法互为因缘：多恶口故地生荆棘，悭贪多故水旱不调——弥勒出时人皆十善，地多珍宝。'),
    ('论·三业摄一切法', '答曰：虽知善恶诸法',
     '作业时思为大，如缝衣以针为导——说三业则摄一切善法；面净故镜像亦净。'),
    ('论·粗细不定', '答曰：粗、细不定故',
     '布施于道人为粗、于白衣为细；大乘取善法相乃至涅槃皆名为粗——故须菩提问。'),
    ('论·悭贪不入十恶道', '答曰：是六法不入十不善道',
     '十不善道皆恼众生，悭心但自惜财不恼众生；贪盛求不得欲毁害方成业道——故别说六法。'),
    ('论·破戒与戒不净', '答曰：“破戒法”是杀生等粗罪',
     '破戒是粗罪，戒不净是微细罪——三毒覆心、回向天福、邪见持戒，皆名戒不净。'),
    ('论·蛇行竹筒喻', '复次，若菩萨心远离四念处',
     '心观实法随涅槃，出四念处则散乱——如蛇本性曲，入竹筒则直，出筒还曲。'),
    ('论·贪二乘是粗', '复次，若菩萨贪须陀洹果证',
     '初发心愿度一切众生，今为自身取证——是欺佛负众生，如请客而不与食。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('无言以答之辩', [
        ('问曰：须菩提虽无言',
         '须菩提不问而心念，佛何以言答？',
         '答：佛身色视无厌足，声亦如是——语而不妨细禅定；随问随念而答。'),
    ], '须菩提闻是六波罗蜜'),
    ('无生之辩', [
        ('须菩提白佛：“若一切法无生',
         '一切法无生，云何能生菩提道？',
         '佛可其意：无生法但为得无作解脱、不起三业者说，非为凡夫。'),
        ('须菩提复问：“云何可得菩提',
         '无生法中，用生道得菩提吗？',
         '答：观有为生灭相谓实名生道，故言不——如热金丸喻。'),
    ], '问曰：若“生不生'),
    ('四句得道之辩', [
        ('问曰：若“生不生',
         '非生非不生既无过，何以言不得？',
         '答：分别好丑取相生着故有过；能不着即是菩提道。'),
        ('须菩提问：“若不以四句',
         '四句俱不得，云何得道？',
         '答：不以道不以非道则得菩提——菩提是诸法实相，无有变异。'),
    ], '须菩提复问：若尔者'),
    ('菩萨应是佛之辩', [
        ('须菩提复问：若尔者',
         '道即菩提，行道应便是佛？',
         '答：佛反问：佛得菩提不？——二法和合，是佛是菩提，总相答。'),
        ('问曰：“佛”是众生',
         '佛是众生、菩提是法，云何佛即菩提？',
         '答：得菩提故名佛；五众和合假名，菩提即五众实相，凡夫心分别有异。'),
    ], '问曰：汝先论议'),
    ('一异之辩', [
        ('问曰：汝先论议中说言',
         '先说不一不异，今何以言即？',
         '答：一异俱不实而多用一——着异多生着心，观一相烦恼不生；着一亦患，故说无咎。'),
    ], '复次，今佛更答须菩提'),
    ('净佛土之辩', [
        ('问曰：何等是净佛土',
         '何等是净佛土？',
         '答：百亿须弥山为一佛土；佛昼夜以佛眼观众生，国土庄严为令易度。'),
        ('问曰：若菩萨净佛土',
         '净佛土须无生忍神通，何以从初发意？',
         '答：三业清净非但为净佛土，一切菩萨道皆净；内净则外净，地平出宝。'),
        ('问曰：若布施等诸善法',
         '布施等善法皆得净土果报，何以但说净三业？',
         '答：作业时思为大，如缝衣针导——三业摄一切善法；面净镜像亦净。'),
    ], '问曰：身、口、意粗业'),
    ('粗业细辨之辩', [
        ('问曰：身、口、意粗业',
         '粗业易知，须菩提何以问？',
         '答：粗细不定——道人为粗、白衣为细；大乘取善法相乃至涅槃皆粗。'),
        ('问曰：先说十不善道',
         '十不善道已摄悭贪等，何以别说？',
         '答：六法不入十恶道——悭心自惜财不恼众生；贪盛欲毁害方成业道。'),
        ('问曰：六波罗蜜中已说戒',
         '六度已说戒，何以复说戒不净？',
         '答：破戒是粗罪，戒不净是细罪——三毒覆心、回向天福、邪见持戒。'),
    ], 67),
]

NANnan = {'问曰：须菩提虽无言', '问曰：汝先论议中说言', '问曰：若布施等诸善法',
          '问曰：身、口、意粗业', '问曰：先说十不善道', '问曰：六波罗蜜中已说戒'}

STORIES = []
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 69, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [1] and lun_mk == [15], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {idx('问曰：须菩提虽无言'), idx('问曰：若“生不生'), idx('问曰：“佛”是众生'),
         idx('问曰：汝先论议中说言'), idx('问曰：何等是净佛土'), idx('问曰：若菩萨净佛土'),
         idx('问曰：若布施等诸善法'), idx('问曰：身、口、意粗业'), idx('问曰：先说十不善道'),
         idx('问曰：六波罗蜜中已说戒')}
for i in QCARD:
    assert BLOCKS[i]['orig'].lstrip('◎').startswith('问曰：'), f'问卡块{i}不以问曰起头'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 68}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has = ' has-trans' if t else ''
    nan = ' nan' if (voice == 'q' and b['orig'].lstrip('◎').startswith(tuple(NANnan))) else ''
    vtag = '问难' if nan else VOICE[voice]
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{nan}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].lstrip('◎').startswith(tuple(NANnan)) else ''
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
        if o0 == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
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

s1 = idx('“须菩提！若世间众生知一切法空')
s2 = idx('须菩提白佛言：“世尊！若一切诸')
s3 = idx('须菩提白佛言：“世尊！云何菩萨摩')
s4 = lun_mk[0]
s5 = idx('菩萨行菩萨道时，从初发意')
s6 = idx('须菩提白佛：“若一切法无生')
s7 = idx('须菩提从佛闻菩提相、道相')
s8 = idx('问曰：若布施等诸善法')
assert s1 == 4 and s2 == 8 and s3 == 13 and s4 == 15 and s5 == 24
assert s6 == 30 and s7 == 46 and s8 == 56

SEC_BOUNDS = [(0, s1 - 1), (s1, s2 - 1), (s2, s3 - 1), (s3, s4 - 1),
              (s4, s5 - 1), (s5, s6 - 1), (s6, s7 - 1), (s7, s8 - 1), (s8, 68)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 68
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
# 回合跨节检查：回合区间不得跨越节边界（分节渲染会提前闭合回合）
for (s, e) in SEC_BOUNDS:
    for (rs, re_, *_rest) in ROUND_SPANS:
        assert not (rs < s <= re_ - 1 or rs <= e < re_ - 1), f'回合跨节: ({rs},{re_}) in ({s},{e})'

SEC_JING = [True, True, True, True, False, False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 何等是菩萨道', '经 · 净佛国土品 · ' + zishu(*SEC_BOUNDS[0]),
     '须菩提心念：何等是菩萨道？佛答：六波罗蜜乃至一切法皆是菩萨道——无有一法菩萨不应学。'
     '须菩提难：一切法空，岂非无戏论中作戏论？佛答：正因一切法实空，菩萨方能得一切种智。'),
    ('贰', '经二 · 不住一切法', '经 · ' + zishu(*SEC_BOUNDS[1]),
     '菩萨知定性不可得、教化众生而无所著；行六度四禅乃至诸果皆不住中——一者道果性空，'
     '二者不以少事为足，一心向阿耨多罗三藐三菩提，能生菩提道。'),
    ('叁', '经三 · 无生、法住与四句', '经 · ' + zishu(*SEC_BOUNDS[2]),
     '一切法无生，云何能生菩提道？有佛无佛法相常住，菩萨为众生故生道。用生道、不生道、'
     '非生非不生道得菩提？三问三否——菩提即是道，道即是菩提。'),
    ('肆', '经四 · 净佛国土：三粗业', '经 · ' + zishu(*SEC_BOUNDS[3]),
     '换题〈净佛国土品〉：菩萨从初发意自除身口意粗业，亦净他人。悭贪六心、戒不净、'
     '远离三十七品三解脱门、贪求二乘果证——皆是粗业。'),
    ('伍', '论一 · 菩萨道三阶', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[4]),
     '龙树释须菩提不问而心念之由；佛虽无言而以言答，语不妨禅定。六度多为众生、'
     '三十七品但求涅槃、十八空出过二乘——生身菩萨所行；一切法是道，法性生身菩萨所行。'),
    ('陆', '论二 · 众生易度', '论释 · ' + zishu(*SEC_BOUNDS[5]),
     '毕竟空亦不着——般若是母，佛子不随逐虚诳法。聚土为谷之喻：所著非真，长大自休；'
     '得慧眼时大自惭愧。热金丸喻：教化布施而莫自高，着则有恼。'),
    ('柒', '论三 · 无生、四句与佛即菩提', '论释 · 五回合 · ' + zishu(*SEC_BOUNDS[6]),
     '无生法但为无作解脱者说；道与非道平等即是道。四句俱不得菩提——水入大海同为一味。'
     '佛是众生、菩提是法，云何佛即菩提？得菩提故名佛；一异俱不实而多用一。'),
    ('捌', '论四 · 何等是佛土', '论释 · 三回合 · ' + zishu(*SEC_BOUNDS[7]),
     '百亿须弥山为一佛土；佛昼夜以佛眼观众生，树出法音——庄严佛土为令众生易度。'
     '三业清净非但为净佛土：内法净故外法亦净，弥勒出时人皆十善，地多珍宝。'),
    ('玖', '论五 · 三业净与粗业细辨', '论释 · 三回合 · ' + zishu(*SEC_BOUNDS[8]),
     '作业时思为大，如缝衣针导——说三业则摄一切善法。粗细不定、悭贪不入十恶道、'
     '破戒与戒不净之别；蛇行竹筒喻远离四念处则散乱；贪二乘果证是欺佛负众生。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷九十二 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">净佛国土品 — 一切法是道 — 行道不住 — 菩提即道 — 众生易度 — 三业净国土</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十二：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 92
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十二</b>（净佛国土品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷释〈净佛国土品〉（上）。前半经文立三大问：<b>何等是菩萨道</b>——一切法皆是道，但行而不住；<b>云何得菩提</b>——四句俱不得，菩提即是道；<b>云何净佛国土</b>——从初发意净三业粗业。后半龙树释文，以「众生易度」「三业摄一切法」层层收拢。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>推进。虚线「问难」签标出他宗疑难；左侧<b>节点轨</b>标出全卷三十五重推进。</p>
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
    <p>① 经一「一切法是道」与「无戏论中作戏论」难（20 分钟）→ ② 经三「四句不得菩提」与论三「一异之辩」（20 分钟）→ ③ 经四「三粗业」对照论五细辨（20 分钟）→ ④ 精读三喻：聚土为谷、热金丸、蛇行竹筒。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">一切法皆是菩萨道</div><div class="sub">无有一法不应学 · 行而不住</div><div class="tap">点击展开</div></div>
    <div class="back">六度多为众生、三十七品但求涅槃、十八空出过二乘——生身菩萨所行；一切法是道，法性生身菩萨所行。一法不学，不得一切种智；行者皆不住中——道果性空，又不以少事为足。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">四句俱不得，菩提即是道</div><div class="sub">如水入海 · 同为一味</div><div class="tap">点击展开</div></div>
    <div class="back">用生道、不生道、非生非不生道得菩提？三问三否——取相生着皆有过。不以道不以非道则得菩提；一切法入菩提皆寂灭相，如水入海同为一味。佛即是菩提，得菩提故名佛。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">净佛国土，从净三业始</div><div class="sub">内法净故外法亦净</div><div class="tap">点击展开</div></div>
    <div class="back">悭贪六心、戒不净、远离三十七品、贪二乘果证——皆名粗业。作业时思为大，如缝衣针导，说三业则摄一切善法；内净则外净——多恶口故地生荆棘，人皆十善则地多珍宝。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="若法定有则无四谛三宝；今诸法实空而众生愚痴着，故菩萨起悲心、求佛身力分别说。若众生自知诸法空，菩萨但自住空相中，不须学分别一切法。"><b>问一</b>一切法空，佛何以还分别说世间出世间诸法？</div>
  <div class="qz" data-a="众生所著皆是虚诳无实——如儿聚土为谷、草木为鸟兽，所著非真，长大自休；得信等五根成就时即能舍离。若所著定实有，则着之转深，永不可离。"><b>问二</b>菩萨观众生行，何以说「众生易度」？</div>
  <div class="qz" data-a="三业清净非但为净佛土，一切菩萨道皆净；作业时思为大，说三业则摄一切善法——意业摄心心数法，身口摄色法；内法净故外法亦净，如面净故镜像净。"><b>问三</b>布施等诸善法皆得净土果报，何以佛但说「净三业」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十三</b>　〈净佛国土品〉之余接〈毕定品〉：香华伎乐种种供养庄严佛土，无三恶道之名；菩萨毕定不退，虽受畜生身实是变化度生。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd92-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/92.md 双语对勘版与 split/92.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十二</div>',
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
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(69)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(69)), '有段落未落盘'
assert covered == set(range(69)), f'段落覆盖异常: 缺 {sorted(set(range(69)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
