#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 问答体古文教学页生成模板（以《大智度论》卷一为完整工作样例）

用法：
    python3 build_template.py <原文双语md> <词语注释md> <输出html>
    例：python3 build_template.py split/1.md split/1.notes.md study/1.html

输入格式（双语对勘 markdown）：
    原文段（一段一行；偈颂为多行块）
    （允许空行）
    > 白话译文
    词语注释 md：`① 术语　释义……`（编号与正文中行内角标对应）

每处理一部新文本需要重写的四处（均已用「◆ 每卷重写」标出）：
    1. 语义标注层：CHAIN / ROUND_GROUPS / STORIES / PREF_LEADS / NANnan
    2. 页面文案层：INTRO_HTML / OUTRO_HTML / 副标题等
    3. 全书地图：VOL_TITLES / ZONES / HERE（当前卷号）
    4. main() 中的卷内锚点（章节边界、经文 lemma、小节切分）
机械解析、渲染、CSS、JS 无需改动。

粒度铁律：本模板一次只生成**一卷**的页面。多卷任务 = 逐卷复制本模板、
逐卷生成 study/N.html（语义层可外置为 study/sem_N.json，一卷一个），
最后另写 study/index.html 目录页——绝不把多卷渲染进同一个输出文件。
"""
import re, os, html, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC   = os.path.join(BASE, 'split', '2.md')
NOTES = os.path.join(BASE, 'split', '2.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '2.html')

# ---------------- 1. 解析正文块 ----------------
PUNCT_TURN = '。？！；：”'   # 问曰：/答曰： 之前出现这些字符，才算对话轮换标记

def split_qa_pairs(orig, trans):
    """只在对话轮换处切——问曰：/答曰： 须居段首，或紧邻句末标点；行文标记不切。"""
    marks = [m.start() for m in re.finditer(r'问曰：|答曰：', orig)]
    cuts = sorted({0} | {m for m in marks if m == 0 or orig[m - 1] in PUNCT_TURN})
    pieces = [orig[a:b] for a, b in zip(cuts, cuts[1:] + [len(orig)]) if orig[a:b]]
    if len(pieces) <= 1:
        return [(orig, trans)]
    tps = [t for t in re.split(r'(?=(?:问：|答：))', trans) if t] if trans else []
    if len(tps) == len(pieces):
        return list(zip(pieces, tps))
    return [(p, trans) for p in pieces]

def parse_blocks():
    lines = open(SRC, encoding='utf-8').read().split('\n')
    blocks, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line or line.startswith('#') or line.startswith('>'):
            i += 1; continue
        orig = [line]; i += 1
        while i < n and lines[i].strip() and not lines[i].startswith('>') and not lines[i].startswith('#'):
            orig.append(lines[i].rstrip()); i += 1
        trans = []
        while i < n and (not lines[i].strip() or lines[i].startswith('>')):
            if lines[i].startswith('>'):
                trans.append(lines[i].lstrip('>').strip())
            i += 1
        blocks.append({'orig': '\n'.join(orig), 'trans': '\n'.join(trans)})
    merged, j = [], 0
    while j < len(blocks):
        b = blocks[j]
        if b['orig'].strip() in ('问曰：', '答曰：') and j + 1 < len(blocks):
            nx = blocks[j + 1]
            merged.append({'orig': b['orig'].strip() + nx['orig'],
                           'trans': (b['trans'] + nx['trans']).strip()})
            j += 2
        else:
            merged.append(b); j += 1
    for k in range(len(merged) - 1):
        o, t = merged[k]['orig'], merged[k]['trans']
        for mk, tmk in (('问曰：', '问：'), ('答曰：', '答：')):
            if o.endswith(mk) and len(o) > 3 and o[-4] in PUNCT_TURN:
                moved = t.endswith(tmk)
                merged[k] = {'orig': o[:-3], 'trans': t[:-2] if moved else t}
                nxt = merged[k + 1]
                nt = nxt['trans']
                if moved and not nt.startswith(tmk):
                    nt = tmk + nt
                merged[k + 1] = {'orig': mk + nxt['orig'], 'trans': nt}
                break
    out = []
    for b in merged:
        for o, t in split_qa_pairs(b['orig'], b['trans']):
            out.append({'orig': o, 'trans': t})
    return out

def parse_notes():
    terms = {}
    for line in open(NOTES, encoding='utf-8'):
        m = re.match(r'^([①-⑳㉑-㉟㊱-㊿])\s*([^　]+)　(.+)$', line.strip())
        if m:
            terms[m.group(1)] = (m.group(2), m.group(3))
    return terms

# ---------------- 2. 语义标注层 ◆ 卷二（通读原文后手工标注） ----------------
# 章壹链：佛无师自悟，何以言「如是我闻」
CHAIN1 = [
    ('五种人说', '答曰：如汝所言',
     '佛法非但佛口所说——佛、弟子、仙人、诸天、化人五种人说，皆是佛法。'),
    ('善语皆出佛法', '复次，如《释提桓因',
     '世间真实善语、微妙好语，皆出佛法中；外道偶得好语，如虫蚀木偶成字。'),
    ('阿难所说·非佛自夸', '复次，“如是我闻”，是阿难',
     '「如是我闻」出阿难之口，非佛自称——故无「佛何须自称我闻」之难。下接阿难涅槃四问。'),
    ('令法久住·结集缘起', '复次，欲令佛法久住',
     '迦叶等问阿难「佛初何处说法」——由此引出三藏结集（下一章）。'),
]

# 章叁链：婆伽婆名号十四释
CHAIN3 = [
    ('有德·巧分别', '今当说。释曰',
     '婆伽=德、婆=有；又能巧分别诸法总相别相。'),
    ('有名声·胜转轮圣王', '复次，“婆伽”名“名声”',
     '九组对比收于一语：转轮圣王财自在，佛心自在。'),
    ('能破·习气之辩', '复次，“婆伽”名“破”',
     '罗汉破三毒而气分不尽（香器喻）；佛三毒永尽（劫火喻）——下接三则习气故事。'),
    ('如来·多陀阿伽陀', '云何名“多陀阿伽陀”',
     '如法相解、如法相说、如诸佛安隐道来——更不去后有中。'),
    ('应供·阿罗呵', '复名“阿罗呵',
     '杀贼（外破魔军、内灭烦恼贼）、不生（无明糠脱故不受后生）、应受供养。'),
    ('正遍知·三藐三佛陀', '复名“三藐三佛陀',
     '知四谛如其本相；知诸法不坏相——心行处灭、言语道断。'),
    ('明行具足', '复名“鞞侈遮罗那三般那',
     '知事为通、知因缘业报为明；罗汉知八万劫，佛一念悉知。'),
    ('善逝·修伽陀', '复名“修伽陀',
     '好去：以一切智大车入涅槃；好说：观弟子根器而为说法。'),
    ('世间解·路迦惫', '复名“路迦惫',
     '知众生、器二种世间；知世间非常非无常而不着，如虚空。'),
    ('无上·阿耨多罗', '复名“阿耨多罗',
     '涅槃法无上故佛无上；又译「无答」——外道法可答可破，佛法不可破。'),
    ('调御丈夫', '复名“富楼沙昙藐婆罗提',
     '软美语、苦切语、杂语调御令不失道；五种调御师中唯佛是师。'),
    ('天人师', '复名“舍多提婆魔㝹舍喃',
     '度天人多、余道少（白人黑黡喻）；言天言天尽摄上天，言人人尽摄地上。'),
    ('佛陀·觉者', '复名“佛陀”',
     '菩提树下了了觉知一切法；诸天自称一切智，以瞋慢故不名。'),
    ('无量名号·随德立名', '婆伽婆名有德，先已说',
     '无等、无等等、世尊、度彼岸……父母名悉达多——随德立名。'),
]

CHAIN_TOTAL = len(CHAIN1) + len(CHAIN3)

# 嵌套辩诤回合
ROUND_GROUPS = [
    ('逐阿难', [
        ('大迦叶言：“汝更有罪', '罪一：劝请女众出家',
         '阿难辩：三世诸佛皆有四部众，释迦佛云何独无。'),
        ('大迦叶复言：“佛欲涅槃时', '罪二：索水不供',
         '阿难辩：五百车截流、水浊故不取。'),
        ('大迦叶复言：“佛问汝', '罪三：三问住寿而不答',
         '阿难辩：魔蔽我心，非恶心不答。'),
        ('大迦叶复言：“汝与佛叠僧伽梨衣', '罪四：足蹈佛衣',
         '阿难辩：大风吹衣堕脚下，非不恭敬。'),
        ('大迦叶复言：“佛阴藏相', '罪五：示阴藏相于女人',
         '阿难辩：令女耻女身、求男身、种福根。'),
    ], '大迦叶言：“汝有六种突吉罗罪'),
    ('一切智之辩', [
        ('问曰：汝爱刹利种', '偏爱种族故赞佛？',
         '答：身相端严无比，小人见相亦知是一切智——引放牛十一法经为证。'),
        ('问曰：世间不应有一切智人', '无人见过故无？',
         '答：不见有二种——有而因缘覆故不见（四信心未得），非实无。'),
        ('问曰：所知处无量故', '所知无量，一人怎尽？',
         '答：法无量智慧亦无量——如函大盖亦大。'),
        ('问曰：佛自说佛法', '药方星宿何以不说？',
         '答：有用故说、有问故说；有为、无为、不可说三法已摄一切。'),
        ('问曰：十四难', '十四难不答故非一切智？',
         '答：无实故不答——如问构牛角得几升乳；置答即四种答之一。'),
        ('问曰：有一切智人', '那此人是谁？',
         '答：三界尊名曰佛——十力具足；以赞佛偈收束。'),
    ], '是名为“婆伽婆”'),
]

# 他宗问难（非论主设问）
NANnan = {
    '问曰：汝爱刹利种', '问曰：世间不应有一切智人', '问曰：所知处无量故',
    '问曰：佛自说佛法', '问曰：十四难', '问曰：余人亦知一切诸法',
    '问曰：有一切智人', '问曰：女人，佛亦化令得道', '问曰：佛能度龙',
}

# 故事/对话区间（起锚点，止锚点；止点允许段中）
STORIES = [
    ('如佛般涅槃', '是故当知是佛所教'),
    ('如《集法经》中广说', '是时，大迦叶思惟'),
    ('大迦叶语下坐比丘', '尔时，下坐比丘持衣钵还僧'),
    ('尔时，下坐比丘持衣钵还僧', '复汝本坐'),
    ('时佛从禅起经行', '不得称婆伽婆'),
    ('摩伽陀国王频婆娑罗', '实是一切智人，无复疑也'),
]
CUES = ()

# 序/导言内插领读（卷二无序，留空）
PREF_LEADS = {}

# 手工升级为问卡的节内之问
QCARD_ANCHORS = [
    '问曰：是时，有如是等无数阿罗汉',
    '问曰：八犍度',
    '问曰：云何正遍知',
    '问曰：神通、明有何等异',
    '问曰：云何不满',
    '问曰：女人，佛亦化令得道',
    '问曰：佛能度龙',
    '问曰：婆伽婆正有此一名',
]

# ---------------- 3. 定位 ----------------
def find(blocks, anchor):
    for i, b in enumerate(blocks):
        o = b['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit('锚点未找到: ' + anchor)

def find_sub(blocks, anchor):
    for i, b in enumerate(blocks):
        if anchor in b['orig']:
            return i
    raise SystemExit('止点未找到: ' + anchor)

# ---------------- 4. 渲染 ----------------
def mark_inline(t):
    t = re.sub(r'^(复次，|又如|更有人言，?)', r'<span class="fu">\1</span>', t, count=1)
    def _mk(m):
        st = m.start()
        if st == 0 or t[st - 1] in PUNCT_TURN:
            cls = 'mk-q' if m.group(0) == '问曰：' else 'mk-a'
            return f'<span class="mk {cls}">{m.group(0)}</span>'
        return m.group(0)
    t = re.sub(r'问曰：|答曰：', _mk, t)
    t = re.sub(r'(“[^”]{1,3}”者，今当说。)', r'<span class="signpost">\1</span>', t)
    t = re.sub(r'(略说“[^”]{1,6}”义?竟。?)', r'<span class="signpost">\1</span>', t)
    return t

def termify(t, terms):
    def rep(m):
        k = m.group(0)
        if k in terms:
            tm, gl = terms[k]
            return f'<sup class="term" data-t="{html.escape(tm)}" data-g="{html.escape(gl)}">{k}</sup>'
        return k
    return re.sub(r'[①-⑳㉑-㉟㊱-㊿]', rep, t)

VOICE = {'q': '问', 'a': '答', 'jing': '经', 'verse': '偈', 'story': '缘', 'cue': '对', 'lun': '论'}

def seg_html(b, voice, chain_no=None, chain_label=None, note=''):
    o_esc = html.escape(b['orig'])
    is_verse = '\n' in b['orig'] and voice != 'jing'
    inner = mark_inline(termify(o_esc, TERMS))
    if is_verse:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has_trans = ' has-trans' if t else ''
    is_nan = voice == 'q' and b['orig'].startswith(tuple(NANnan))
    kind = ' nan' if is_nan else ''
    vtag = '问难' if is_nan else VOICE[voice]
    chain_attr, rail = '', ''
    if chain_no:
        chain_attr = f' id="ch-{chain_no}"'
        rail = (f'<span class="rail" title="因缘 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has_trans}"{chain_attr}>'
            f'{rail}<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard_html(b):
    """小问卡：与大问卡同族样式的细粒度问题卡"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card_html(b):
    """经文卡：【经】分隔条后紧邻的短经文（≤60字），含白话对照"""
    inner = termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 30, f'注释解析异常: {len(TERMS)}'

    i_title1  = find(blocks, '大智度初品总说如是我闻')
    i_q1      = find(blocks, '问曰：若诸佛一切智人')
    i_c1      = find(blocks, '答曰：如汝所言')
    i_4q_end  = find(blocks, '是故当知是佛所教')
    i_coda1   = find(blocks, '复次，欲令佛法久住')
    i_coll    = find(blocks, '如《集法经》中广说')
    i_jizhi   = find(blocks, '是时，大迦叶思惟')
    i_qianru  = find(blocks, '是时，大迦叶与千人俱')
    i_liuzui_end = find(blocks, '大迦叶言：“汝有六种突吉罗罪')
    i_tuo     = find(blocks, '尔时，诸阿罗汉议言')
    i_sanj    = find(blocks, '是时，僧复议言')
    i_apdn    = find(blocks, '问曰：八犍度')
    i_coda2   = find(blocks, '略说“如是我闻一时”总义竟')
    i_lemma3  = find(blocks, '大智度初品中婆伽婆')
    i_jing3   = find(blocks, '婆伽婆。')
    i_lun3    = find(blocks, '今当说。释曰')
    i_end3    = find(blocks, '婆伽婆名有德，先已说')
    i_apomo   = find(blocks, '复名“阿婆磨”')
    assert i_apomo == i_end3 + 1, '阿婆磨段应紧随「婆伽婆名有德」块'
    i_start4  = find(blocks, '问曰：汝爱刹利种')
    i_end4    = find(blocks, '是名为“婆伽婆”')
    i_volend  = find(blocks, '大智度论卷第二')

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN1 + CHAIN3:
        n += 1
        chain_map[find(blocks, anc)] = (n, lab, lead)
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查' 

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, k + 1))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    def voice_of(i, b):
        o = b['orig']
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or chain_map
        lr = [r for r in round_spans if s <= r[0] <= e]
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False
        open_stack = []
        for i in range(s, e + 1):
            b = blocks[i]
            while open_stack and lr[open_stack[-1]][1] <= i:
                H.append('</div></div>'); open_stack.pop()
            while k < len(lr) and lr[k][0] == i:
                _, _, gname, lab, lead, rno = lr[k]
                H.append(f'<div class="round"><div class="rtag"><span class="rg">{gname}</span>'
                         f'<span class="rl">回合 {rno} · {lab}</span>'
                         + (f'<em class="rn">{lead}</em>' if lead else '')
                         + '</div><div class="rbody">')
                open_stack.append(k); k += 1
            o = b['orig']
            if o.startswith('【经】'):
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True
                continue
            if o.startswith('【论】'):
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False
                continue
            if i in (i_title1, i_lemma3):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第二':
                H.append('<div class="caption">—— 大智度论卷第二 终 ——</div>')
                continue
            if i == i_jing3:
                H.append('<div class="lemma-card"><span class="lk">经文</span>'
                         '<p class="orig">婆伽婆。</p>'
                         '<p class="trans">婆伽婆：梵语 Bhagavat 音译，旧译「世尊」。</p></div>')
                jing_next = False
                continue
            if jing_next:
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    H.append(seg_html(b, 'jing'))
                jing_next = False
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b))
                continue
            v = voice_of(i, b)
            no, lab, note = cmap.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    # —— 壹 大问 ——
    q = blocks[i_q1]
    qtxt = q['orig'].replace('问曰：', '', 1)
    qtr = q['trans'] or ''
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>大问：佛无师自悟，何以言「我闻」</h2>
    <span class="meta">四重答 · 约2千字</span></div>
    <p class="lead">一切佛经都以「如是我闻」开头——可佛法说佛是无师自悟的，为什么要说「我（从佛那里）听闻」？这个开头本身就需要辩护。答案分四重，最后一重直接引出了下一章的结集大事。</p>
    <div class="caption">{termify(html.escape(blocks[i_title1]['orig']), TERMS)}</div>
    <div class="caption">大智度论初品中总说“如是我闻”之义的释论第三（卷第二）</div>
    <div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(qtr)}</p></div>''')
    emit_range(i_c1, i_4q_end)
    H.append('</section>')

    # —— 贰 结集三藏 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>结集三藏 · 一场抢救佛法的紧急行动</h2>
    <span class="meta">本卷故事主体 · 约4千字</span></div>
    <p class="lead">佛灭之后佛法靠什么存续？本节是全书叙事性最强的一段：诸天请迦叶住持、击揵稚集千名阿罗汉、逐阿难出门逼他证果、憍梵波提闻讯在天上涅槃、阿难「头未至枕，廓然得悟」、三藏次第结集——最后附一段阿毗昙（论藏）的起源考。</p>''')
    H.append('<div class="subsec" id="sub-jizhi"><div class="sub-head">揵稚集众 · 选千人</div>')
    emit_range(i_coda1, i_qianru - 1)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-liuzui"><div class="sub-head">逐阿难 · 五罪对辩</div>'
             '<p class="lead">结集要求漏尽阿罗汉，而侍佛二十五年的阿难尚有残结。大迦叶逐条举罪、阿难逐条自辩——注意每一条罪的辩护都成立，但罪本身不因辩护而消解：这是僧团灭诤的戏剧设计。</p>')
    emit_range(i_qianru, i_liuzui_end)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-tuo"><div class="sub-head">憍梵波提 · 阿难得道</div>')
    emit_range(i_tuo, i_sanj - 1)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-sanj"><div class="sub-head">三藏结集 · 阿毗昙起源</div>')
    emit_range(i_sanj, i_apdn - 1)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-apdn"><div class="sub-head">阿毗昙起源</div>'
             '<p class="lead">论藏从哪里来？佛在世时法无违错，佛灭百年部派分裂，迦旃延作《八犍度》——最后给出阿毗昙三种与「阿毗昙」的定义（对法相的层层简别）。</p>')
    emit_range(i_apdn, i_coda2)
    H.append('</div>')
    H.append('</section>')

    # —— 叁 婆伽婆名号 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>释「婆伽婆」· 佛的十四个名号</h2>
    <span class="meta">名号即功德 · 约4千字</span></div>
    <p class="lead">经文正文只有一个词「婆伽婆」（世尊）。龙树借它展开一张名号表：每释一号，即显一德。中段穿插三则习气故事（舍利弗、必陵伽婆蹉、栴阇女谤佛）——罗汉断烦恼而不断习气，佛则如真金烧锻打磨都无增损。</p>''')
    emit_range(i_lemma3, i_lun3 - 1)
    H.append('<div class="lemma-card"><span class="lk">经文</span>'
             '<p class="orig">婆伽婆。</p>'
             '<p class="trans">婆伽婆：梵语 Bhagavat 音译，旧译「世尊」，具「有德、巧分别、有名声、能破」诸义。</p></div>')
    emit_range(i_lun3, i_apomo)
    H.append('</section>')

    # —— 肆 一切智之辩 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>大辩：世间果真有一切智人吗</h2>
    <span class="meta">六轮问答 · 约4千字</span></div>
    <p class="lead">名号释完，龙树替怀疑者把最尖锐的质疑一次问尽：你们偏爱释迦族才赞佛；没人见过一切智人；所知无量一人怎尽；药方星宿为何不说；十四难为何不答——六轮攻防，以「放牛十一法」故事与赞佛偈收束。这一节是全卷义理高潮。</p>''')
    emit_range(i_start4, i_end4)
    H.append('</section>')

    # —— 卷尾 ——
    emit_range(i_volend, len(blocks) - 1)

    H.append(OUTRO_HTML)
    g1 = ''.join(f'<a class="ol-ch" href="#ch-{i+1}">{i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN1))
    g3 = ''.join(f'<a class="ol-ch" href="#ch-{len(CHAIN1)+i+1}">{len(CHAIN1)+i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN3))
    H.append(FOOT_HTML.replace('OL_CHAIN1', g1).replace('OL_CHAIN3', g3))
    html_out = ''.join(H)
    open(OUT_PATH, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT_PATH}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

# ---------------- 5. 页面模板（文案 ◆ 每卷重写；CSS/JS 保持不动） ----------------
VOL_TITLES = ['序·缘起义','如是我闻总说','住王舍城','菩萨义','摩诃萨埵','十喻','佛土愿','放光','放光(余)','十方菩萨来',
 '舍利弗因缘','檀·法施(余)','尸罗波罗蜜','尸罗(余)','羼提·忍辱','毗梨耶·精进','禅波罗蜜','般若波罗蜜','三十七品','三十七品(余)',
 '八背舍','八念(余)','十想','十力','四无所畏','十八不共法','大慈大悲','六神通','布施随喜','善根供养',
 '十八空','四缘','到彼岸','见一切佛世界','报应品','习相应品','习相应品(余)','往生品(上)','往生品(中)','往生品(下)',
 '三假品','集散品(上)','集散品(下)','幻人无作品','摩诃萨品','乘乘品','摩诃衍品(余)','四念处品','发趣品','发趣品(余)',
 '胜出品','会宗品','无生品','天主品','幻人听法品','顾视品','宝塔校量品','劝受持品','校量舍利品','挍量法施品',
 '随喜回向品','照明品','信谤品(余)','叹净品(余)','无作实相品(余)','叹信行品','叹信行品(余)','魔事品','两不和合品(余)','佛母品(余)',
 '大事起品','大如品','阿毗跋致品','转不转品(余)','灯喻品(余)','学空不证品','梦中不证品(余)','愿乐品','称扬品(余)','无尽方便品',
 '六度品(余)','大方便品','大方便品(余)','三慧品(余)','道树品','遍学品','次第学品(余)','六喻品','四摄品(余)','实际品',
 '照明品(余)','净佛土品','净佛土品(余)','毕定品(余)','七喻品','涅槃如化品','萨陀波仑品','萨陀波仑品(余)','昙无竭品','昙无竭品(终)']

def zone_of(v):
    if v == 1: return 'z0'
    return 'z1' if v <= 34 else ('z2' if v <= 70 else 'z3')

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 2  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二</b>（如是我闻·结集·婆伽婆）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷是两部书里的哪部分？</h3>
    <p>卷一辩完「佛为何说般若经」，卷二做两件事：<b>总说「如是我闻」</b>——经首五字的来历辩护与结集故事；<b>释「婆伽婆」</b>——经文第一个佛号，借它铺开一张「名号即功德」的表。仍是双语对照、问答体。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题；少数是代外道、怀疑者发出的<b>问难</b>（虚线边标注）。<b>答曰</b>是论主的回答。<span class="fu-demo">复次</span>表示「再补充一条理由」。本卷两大辩区：<b>五罪对辩</b>与<b>一切智之辩</b>，各回合有题名与领读。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷叙事多，绿色「缘」段可当故事读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹 大问（15 分钟）→ ② 贰 结集三藏（20 分钟，先读故事再回看六罪对辩）→ ③ 叁 名号：选读「习气之辩」「明行具足」（15 分钟）→ ④ 肆 一切智之辩（15 分钟，全卷高潮）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">佛法有五种人说</div><div class="sub">佛 · 弟子 · 仙人 · 诸天 · 化人</div><div class="tap">点击展开</div></div>
    <div class="back">「如是我闻」是阿难说的——佛法的所有权不在佛一人：一切世间真实善语皆出佛法中，而佛不自夸一切智，故无「自称我闻」之难。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">断烦恼易，断习气难</div><div class="sub">香器喻 · 劫火喻 · 真金喻</div><div class="tap">点击展开</div></div>
    <div class="back">罗汉破三毒而气分不尽，如香出器中余气犹在；佛三毒永尽如劫火烧须弥无烟无炭，如真金烧锻打磨无增损——这是佛与阿罗汉的根本分界。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无实之问，不答即答</div><div class="sub">十四难 · 置答 · 构牛角喻</div><div class="tap">点击展开</div></div>
    <div class="back">世界常与无常等十四难无实理可答，答则堕邪见——如问「挤牛角能得几升乳」。佛有四种答法，置答正是其中之一：不答本身就是回答。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="因为「如是我闻」是阿难所说而非佛自称——佛无师自悟，不自夸一切智；且佛法五种人说，佛口所说不必尽经。"><b>问一</b>佛无师自悟，为什么经首还说「如是我闻」？</div>
  <div class="qz" data-a="罗汉破三毒而「气分不尽」（香器喻，如舍利弗瞋残、难陀淫残）；佛三毒永尽无余（劫火喻、真金喻）——差别不在断惑而在习气。"><b>问二</b>阿罗汉与佛都破三毒，差异在哪？</div>
  <div class="qz" data-a="十四难无实理、答之有过（堕邪见），如问「构牛角得几升乳」——佛以「置答」处之，置答即四种回答之一。"><b>问三</b>佛为何不答「十四难」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三</b>　「如是我闻」之后，经文说「佛住王舍城耆阇崛山中」——释「住王舍城」：为什么是这里？迦兰陀竹园如何布施？一场关于「住」的义理展开。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 大问：何以言「我闻」</a>
  OL_CHAIN1
  <a class="ol-sec" href="#sec-2">贰 结集三藏</a>
  <a class="ol-sub" href="#sub-jizhi">· 揵稚集众 · 选千人</a>
  <a class="ol-sub" href="#sub-liuzui">· 逐阿难 · 五罪对辩</a>
  <a class="ol-sub" href="#sub-tuo">· 憍梵波提 · 阿难得道</a>
  <a class="ol-sub" href="#sub-sanj">· 三藏结集</a>
  <a class="ol-sub" href="#sub-apdn">· 阿毗昙起源</a>
  <a class="ol-sec" href="#sec-3">叁 婆伽婆 · 十四名号</a>
  OL_CHAIN3
  <a class="ol-sec" href="#sec-4">肆 大辩：一切智之辩</a>
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/2.md 双语对勘版与 split/2.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d2-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d2-trans')}catch(e){}
  setTrans(saved==='1');
  bt.addEventListener('click',function(){setTrans(!document.body.classList.contains('show-trans'))});
  document.addEventListener('click',function(e){
    if(e.target.closest('.term'))return;  // 术语角标只弹注释，不切换段落译文
    var seg=e.target.closest('.seg,.qcard');
    if(seg&&seg.classList.contains('has-trans')&&(e.target.closest('.orig')||e.target.closest('.who')))
      seg.classList.toggle('open');
  });
  var pop=document.getElementById('tpop');
  document.addEventListener('click',function(e){
    var t=e.target.closest('.term');
    if(t){e.stopPropagation();
      pop.innerHTML='<b>'+t.dataset.t+'</b>'+t.dataset.g;
      pop.style.display='block';
      var r=t.getBoundingClientRect();
      pop.style.left=Math.min(Math.max(10,r.left+window.scrollX-120),window.scrollX+document.documentElement.clientWidth-280)+'px';
      pop.style.top=(r.bottom+window.scrollY+8)+'px';return;}
    pop.style.display='none';
  });
  document.querySelectorAll('.fn-card').forEach(function(c){c.addEventListener('click',function(){c.classList.toggle('open')})});
  document.querySelectorAll('.qz').forEach(function(q){q.addEventListener('click',function(){
    if(q.classList.contains('shown')){q.classList.remove('shown');q.querySelector('.ans')&&q.querySelector('.ans').remove();return;}
    q.classList.add('shown');var a=document.createElement('div');a.className='ans';a.textContent=q.dataset.a;q.appendChild(a);})});
  var olBtn=document.getElementById('ol-btn');
  if(olBtn)olBtn.addEventListener('click',function(){document.getElementById('outline').classList.toggle('show')});
  var secs=[].slice.call(document.querySelectorAll('.chapter,.subsec'));
  var links=[].slice.call(document.querySelectorAll('.outline a'));
  var chainLinks={};document.querySelectorAll('.outline a.ol-ch').forEach(function(a){chainLinks[a.getAttribute('href').slice(1)]=a});
  var segs=[].slice.call(document.querySelectorAll('.seg[id^="ch-"]'));
  function spy(){
    var y=window.scrollY+140,cur=null;
    secs.forEach(function(s){if(s.offsetTop<=y)cur=s.id});
    links.forEach(function(a){a.classList.toggle('act',a.getAttribute('href')==='#'+cur)});
    var curCh=null;
    segs.forEach(function(s){if(s.offsetTop<=y)curCh=s.id});
    for(var k in chainLinks)chainLinks[k].classList.toggle('act',k===curCh);
    var rail=document.querySelector('.rail.on');rail&&rail.classList.remove('on');
    var el=curCh&&document.getElementById(curCh);if(el){var r=el.querySelector('.rail');r&&r.classList.add('on')}
  }
  window.addEventListener('scroll',spy);spy();
  var pb=document.getElementById('pbar');
  window.addEventListener('scroll',function(){
    var h=document.documentElement,p=h.scrollTop/(h.scrollHeight-h.clientHeight);
    pb.style.width=(p*100).toFixed(2)+'%';
  });
})();
</script>
</body>
</html>'''

HTML_HEAD = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>大智度论 · 卷二 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷一：纸面排印风 ============
   底色近纸，正文以字排为主；声部以左侧章型小签区分，
   大色块仅保留给「问」（极浅水痕），其余尽量素纸。 */
:root{
  --paper:#f8f4ea; --paper2:#f1ebdc; --card:#fdfaf2;
  --ink:#26221c; --ink2:#7d7362; --line:#ded4bf; --line2:#ece4d2;
  --cinnabar:#a63a28;            /* 朱：路标与答签 */
  --indigo:#3d5062;              /* 靛：问 */
  --plum:#5a4c68;                /* 紫：偈与回合 */
  --moss:#57683f;                /* 苔：缘（故事） */
  --bronze:#7d6428;              /* 铜：经文 */
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font-family:"Songti SC","Noto Serif SC","Source Han Serif SC",serif;
  background:var(--paper);color:var(--ink);line-height:1.95;font-size:16.5px}
::selection{background:#ead9ac}
a{color:var(--cinnabar)}
#pbar{position:fixed;top:0;left:0;height:2px;width:0;background:var(--cinnabar);z-index:99}

/* ---- 扉页 ---- */
header.mast{max-width:1080px;margin:0 auto;padding:56px 20px 26px;text-align:center}
.mast .m-kick{font-size:.82rem;letter-spacing:.45em;color:var(--ink2);margin-bottom:18px}
.mast h1{font-size:1.95rem;font-weight:600;letter-spacing:.22em;display:inline-block;position:relative}
.mast h1 .vol{font-size:1rem;letter-spacing:.2em;color:var(--cinnabar);margin-left:16px;vertical-align:4px}
.mast .seal{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;
  background:var(--cinnabar);color:#f8f4ea;border-radius:6px;font-size:.82rem;line-height:1.25;
  letter-spacing:.1em;vertical-align:middle;margin-left:22px;transform:rotate(3deg);
  box-shadow:1px 2px 0 rgba(90,40,20,.25)}
.mast .m-sub{margin-top:14px;font-size:.92rem;color:var(--ink2);letter-spacing:.06em}
.mast .m-rule{max-width:520px;margin:26px auto 0;border-top:1px solid var(--ink);position:relative}
.mast .m-rule::after{content:"";position:absolute;left:0;right:0;top:3px;border-top:1px solid var(--line)}

/* ---- 工具栏 ---- */
.hbar{position:sticky;top:0;z-index:60;background:rgba(248,244,234,.94);backdrop-filter:blur(5px);
  border-bottom:1px solid var(--line2);display:flex;align-items:center;gap:10px;
  padding:7px 16px;font-size:.82rem;color:var(--ink2)}
.hbar .sp{flex:1}
.hbtn{border:1px solid var(--line);background:transparent;border-radius:999px;padding:3px 15px;
  font-size:.82rem;color:var(--ink2);cursor:pointer;font-family:inherit;letter-spacing:.05em}
.hbtn.on{background:var(--cinnabar);border-color:var(--cinnabar);color:#fff}
#ol-btn{display:none}

/* ---- 百卷地图：细签条 ---- */
.mapwrap{max-width:1080px;margin:22px auto 0;padding:0 20px}
.map-head{font-size:.85rem;color:var(--ink2);letter-spacing:.08em;margin-bottom:8px}
.map-head b{color:var(--cinnabar)}
.ticks{display:flex;flex-wrap:wrap;gap:2px;align-items:flex-end}
.tk{width:8px;height:20px;border-radius:2px;display:block;cursor:default}
.tk.z0{background:#a63a28}.tk.z1{background:#3d5062}.tk.z2{background:#57683f}.tk.z3{background:#7d6428
  ;opacity:.85}
.tk.z1,.tk.z2{opacity:.55}
.tk.here{background:var(--cinnabar);height:30px;width:12px;box-shadow:0 1px 0 rgba(0,0,0,.2)}
.tk.on{background:var(--cinnabar);height:30px;width:12px;box-shadow:0 1px 0 rgba(0,0,0,.2)}
.tk.on{background:var(--cinnabar);height:30px;width:12px;box-shadow:0 1px 0 rgba(0,0,0,.2)}
.map-legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.8rem;color:var(--ink2);margin-top:8px}
.map-legend .lg{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.lg.z0{background:#a63a28}.lg.z1{background:#3d5062}.lg.z2{background:#57683f}.lg.z3{background:#7d6428}

/* ---- 布局 ---- */
.layout{max-width:1080px;margin:0 auto;padding:0 20px 60px;display:flex;gap:34px;align-items:flex-start}
main{flex:1;min-width:0;max-width:660px}

/* ---- 入门层 ---- */
details.intro{border-top:1px solid var(--ink);border-bottom:1px solid var(--line);
  margin:26px 0 6px;background:transparent}
details.intro summary{cursor:pointer;padding:13px 2px;font-size:.95rem;letter-spacing:.12em;color:var(--ink)}
details.intro summary span{float:right;font-size:.74rem;color:var(--ink2);letter-spacing:.05em}
.intro-bd{padding:2px 2px 20px;display:grid;grid-template-columns:1fr 1fr;gap:18px 26px}
.icard{font-size:.94rem;line-height:1.95;color:#4b4437}
.icard h3{font-size:.98rem;color:var(--cinnabar);margin-bottom:5px;letter-spacing:.1em}
.icard p{margin:0}
.fu-demo{color:var(--cinnabar);font-weight:700}
.vlegend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.84rem;margin-bottom:4px}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:0}
.sw-q{background:var(--indigo)}.sw-a{background:var(--cinnabar)}.sw-lun{background:#9a8f7c}
.sw-verse{background:var(--plum)}.sw-story{background:var(--moss)}.sw-cue{background:#b3a6c4}
.term-demo{color:var(--cinnabar);border:1px solid var(--cinnabar);border-radius:50%;padding:0 3px;font-size:.7rem}

/* ---- 章节 ---- */
section.chapter{margin-top:58px}
.ch-head{display:flex;align-items:baseline;gap:14px;padding-bottom:9px;margin-bottom:16px;
  border-bottom:1px solid var(--ink);position:relative}
.ch-head::after{content:"";position:absolute;left:0;right:0;bottom:2px;border-bottom:1px solid var(--line)}
.ch-head .num{font-size:.92rem;color:var(--cinnabar);letter-spacing:.1em}
.ch-head h2{font-size:1.16rem;font-weight:600;letter-spacing:.08em}
.ch-head .meta{margin-left:auto;font-size:.8rem;color:var(--ink2);white-space:nowrap;letter-spacing:.05em}
.lead{color:var(--ink2);font-size:.95rem;margin-bottom:20px}
.caption{text-align:center;color:var(--ink2);font-size:.92rem;margin:12px 0;letter-spacing:.12em}
.chain-note{text-align:center;color:var(--ink2);font-size:.85rem;letter-spacing:.25em;margin:20px 0 14px}
.lemma-card{border:1px solid var(--bronze);outline:1px solid var(--bronze);outline-offset:3px;
  background:var(--card);padding:20px 24px;margin:22px 8px;text-align:center}
.lemma-card .lk{display:inline-block;color:var(--bronze);font-size:.74rem;letter-spacing:.4em;
  border:1px solid var(--bronze);padding:1px 8px 1px 12px;margin-bottom:10px}
.lemma-card .orig{font-size:1.2rem;font-weight:700;letter-spacing:.2em}
.lemma-card .trans{font-size:.92rem;color:var(--ink2);margin-top:6px}
.divider{display:flex;align-items:center;gap:12px;margin:26px 0 12px;font-size:.76rem;letter-spacing:.28em}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--line)}
.divider span{padding:1px 10px 1px 14px;border-radius:999px;border:1px solid}
.divider.d-jing span{color:var(--bronze);border-color:var(--bronze)}
.divider.d-lun span{color:var(--cinnabar);border-color:var(--cinnabar)}
.v-jing .who{background:var(--bronze);color:#fdfaf2}
.v-jing{background:#f6f1df;border-left:2px solid var(--bronze);padding-left:13px}
.qcard.nan{border-top-style:dashed}
.qcard.nan .qk{letter-spacing:.12em}
.bigq{border:1px solid var(--indigo);border-top:3px solid var(--indigo);background:var(--card);
  padding:22px 24px 18px;margin:4px 0 20px;position:relative}
.bigq .bq-tag{position:absolute;top:-13px;left:16px;background:var(--indigo);color:#f8f4ea;
  border-radius:3px;padding:1px 13px;font-size:.8rem;letter-spacing:.3em}
.bigq p{font-size:1.02rem;font-weight:600;color:var(--indigo)}
.bigq .trans{font-size:.92rem;font-weight:400;color:var(--ink2);margin-top:8px}
/* ---- 小问卡：与大问卡同族的细粒度问题卡 ---- */
.qcard{border:1px solid var(--indigo);border-top:2.5px solid var(--indigo);background:var(--card);
  padding:13px 18px 12px;margin:10px 0 12px;position:relative}
.qcard .qk{position:absolute;top:-11px;left:14px;background:var(--indigo);color:#f8f4ea;
  border-radius:3px;padding:0 11px;font-size:.78rem;letter-spacing:.25em}
.qcard .orig{color:var(--indigo)}
.qcard.has-trans .orig{cursor:pointer}
.qcard.has-trans .orig::after{content:"译";display:inline-block;margin-left:9px;font-size:.66rem;
  color:#b6ab96;border:1px solid var(--line);border-radius:50%;width:16px;height:16px;
  line-height:15px;text-align:center;vertical-align:3px}
.qcard .trans{display:none;margin-top:7px;padding:8px 14px;background:var(--paper2);
  border-left:2px solid #c4b48c;font-size:.93rem;color:#554c40;line-height:1.85;white-space:pre-line}
body.show-trans .qcard .trans,.qcard.open .trans{display:block}

.subsec{margin-top:38px}
.sub-head{display:inline-block;font-size:1.05rem;letter-spacing:.15em;color:var(--ink);
  border-bottom:2px solid var(--cinnabar);padding-bottom:2px;margin-bottom:10px}
.subsec .lead{margin-top:6px}

/* ---- 领读注 ---- */
.leadnote{font-size:.93rem;line-height:1.75;color:#6a6152;margin:0 0 4px;padding-left:10px;
  border-left:2px solid var(--cinnabar)}
.leadnote::before{content:"领读 · ";color:var(--cinnabar);letter-spacing:.08em}

/* ---- 段落（声部）：章型边签 + 素纸 ---- */
.seg{position:relative;display:flex;gap:11px;padding:11px 4px 11px 0;margin:6px 0;border-radius:2px}
.seg .who{flex-shrink:0;width:22px;height:22px;margin-top:7px;border-radius:3px;font-size:.74rem;
  display:flex;align-items:center;justify-content:center;letter-spacing:0}
.seg .bd{flex:1;min-width:0}
.seg .orig{white-space:pre-wrap}
.seg.has-trans .orig{cursor:pointer}
.seg.has-trans .orig::after{content:"译";display:inline-block;margin-left:9px;font-size:.66rem;
  color:#b6ab96;border:1px solid var(--line);border-radius:50%;width:16px;height:16px;
  line-height:15px;text-align:center;vertical-align:3px}
.seg .trans{display:none;margin-top:7px;padding:8px 14px;background:var(--paper2);
  border-left:2px solid #c4b48c;font-size:.93rem;color:#554c40;line-height:1.85;white-space:pre-line}
body.show-trans .seg .trans{display:block}
.seg.open .trans{display:block}

.v-a .who{background:var(--cinnabar);color:#f8f4ea}
.v-a{border-left:2px solid #d9a79b;padding-left:13px}
.v-lun .who{background:#9a8f7c;color:#fdfaf2}
.v-lun{padding-left:32px}
.v-q{background:#eef1f4;border-left:2px solid var(--indigo);padding-left:13px}
.v-q .who{background:var(--indigo);color:#f8f4ea}
.v-q.nan .who{width:auto;padding:0 4px;font-size:.66rem;letter-spacing:.02em}
.v-q .orig{color:#2e3c49}
.v-q.nan{border-left-style:dashed}
.v-story{background:#f2f0e2;border-left:2px solid var(--moss);padding-left:13px}
.v-story .who{background:var(--moss);color:#f8f4ea}
.v-cue{padding:2px 0 2px 34px;display:block}
.v-cue .who{display:none}
.v-cue .orig{color:#8b7ca0;font-size:.95rem;letter-spacing:.12em;text-align:center}
.v-verse{display:block;padding:18px 8px;text-align:center}
.v-verse .who{display:none}
.v-verse .orig{color:var(--plum);font-size:1em;line-height:2.05;letter-spacing:.12em;font-weight:600;white-space:normal}
.v-verse .trans{text-align:center}

.mk{font-weight:700}
.v-q .mk-q{color:#26333f}
.v-a .mk-a,.v-lun .mk-a{color:var(--cinnabar)}
.fu{color:var(--cinnabar);font-weight:700}
.signpost{display:inline-block;background:#efe8d3;border:1px solid var(--line);color:var(--bronze);
  border-radius:3px;padding:0 7px;margin:0 2px;font-size:.92em;letter-spacing:.06em}

/* 因缘轨 */
.rail{position:absolute;left:-13px;top:13px;z-index:2}
.rail i{display:flex;align-items:center;justify-content:center;width:24px;height:24px;font-style:normal;
  border-radius:50%;border:1.5px solid var(--cinnabar);color:var(--cinnabar);font-size:.78rem;font-weight:700;
  background:var(--paper)}
.rail.on i{background:var(--cinnabar);color:#f8f4ea}
.rail.on::after{content:"";position:absolute;left:11px;bottom:-8px;width:2px;height:8px;background:var(--cinnabar)}

/* ---- 回合 ---- */
.round{margin:18px 0 18px 6px;border-left:2px solid #cfc3d6;padding-left:18px}
.rtag{font-size:.92rem;line-height:1.75;margin-bottom:4px}
.rtag .rg{color:#f8f4ea;background:var(--plum);border-radius:3px;padding:1px 9px;margin-right:8px;letter-spacing:.1em;font-size:.85rem}
.rtag .rl{color:var(--plum);letter-spacing:.04em}
.rtag .rn{display:block;font-style:normal;color:#6a6152;font-size:.93rem}
.rtag .rn::before{content:"— ";color:var(--plum)}

/* ---- 读毕 ---- */
.fn-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin:18px 0}
.fn-card{border:1px solid var(--line);background:var(--card);padding:16px 18px;cursor:pointer;position:relative}
.fn-card:hover{border-color:var(--cinnabar)}
.fn-card .cn{font-size:1rem;font-weight:700;color:var(--cinnabar);letter-spacing:.04em}
.fn-card .sub{font-size:.8rem;color:var(--ink2);margin-top:3px}
.fn-card .tap{position:absolute;right:12px;bottom:9px;font-size:.68rem;color:#b6ab96}
.fn-card .back{display:none;margin-top:10px;border-top:1px dashed var(--line);padding-top:10px;
  font-size:.93rem;color:#4b4437;line-height:1.9}
.fn-card.open .back{display:block}
.quiz{border:1px solid var(--line);background:var(--card);padding:20px 22px;margin:20px 0}
.quiz h3{font-size:.98rem;color:var(--ink);letter-spacing:.12em;margin-bottom:10px}
.qz{padding:11px 14px;border-bottom:1px dashed var(--line);cursor:pointer;font-size:.94rem}
.qz:last-child{border-bottom:none}
.qz b{color:var(--cinnabar);margin-right:10px;letter-spacing:.1em}
.qz .ans{margin-top:8px;font-size:.93rem;color:var(--moss);border-top:1px dashed var(--line);padding-top:8px;line-height:1.9}
.nextv{border:1px solid var(--line);border-left:3px solid var(--indigo);padding:15px 20px;font-size:.93rem;background:var(--card)}

/* ---- 侧栏 ---- */
.outline{position:sticky;top:46px;width:252px;flex-shrink:0;font-size:.87rem;
  max-height:calc(100vh - 64px);overflow:auto;padding:4px 0}
.ol-head{font-weight:700;letter-spacing:.3em;padding:0 8px 8px;margin-bottom:6px;
  border-bottom:1px solid var(--ink)}
.outline a{display:block;color:var(--ink2);text-decoration:none;padding:3.5px 8px;line-height:1.55}
.outline a:hover{color:var(--cinnabar)}
.outline a.ol-sub{padding-left:22px;font-size:.85rem}
.outline a.ol-ch{padding-left:22px;font-size:.85rem;color:#9a8f7c}
.outline a.act{color:var(--cinnabar)}
.outline a.act::before{content:"▪ ";color:var(--cinnabar)}

/* 术语弹卡 */
#tpop{display:none;position:absolute;z-index:80;max-width:270px;background:var(--card);
  border:1px solid var(--ink);border-top:2px solid var(--cinnabar);color:#3c352a;
  padding:10px 14px;font-size:.9rem;line-height:1.75;box-shadow:3px 4px 0 rgba(60,50,30,.12)}
#tpop b{color:var(--cinnabar);display:block;margin-bottom:3px;letter-spacing:.05em}
.term{color:var(--cinnabar);cursor:pointer;font-weight:700;margin-left:1px}
.credits{text-align:center;color:#b6ab96;font-size:.8rem;padding:34px 10px;letter-spacing:.05em}

/* ---- 响应式 ---- */
@media (max-width:880px){
  .layout{display:block}
  #ol-btn{display:inline-block}
  .outline{display:none;position:fixed;left:12px;right:12px;top:54px;bottom:12px;z-index:70;
    max-height:none;width:auto;background:var(--paper);border:1px solid var(--line);padding:12px}
  .outline.show{display:block}
  .intro-bd{grid-template-columns:1fr}
  .ch-head .meta{display:none}
  .rail{left:-4px}
  body{font-size:16px}
  .mast h1{font-size:1.8rem;letter-spacing:.18em}
}
</style>
</head>
<body>
<div id="pbar"></div>
<header class="mast">
  <div class="m-kick">龙树菩萨造 · 后秦鸠摩罗什奉诏译</div>
  <h1>大智度论<span class="vol">卷第二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">佛无师自悟，何以言「我闻」— 阿难四问 — 结集三藏 — 婆伽婆十四号 — 一切智之辩</div>
  <div class="m-rule"></div>
</header>
<div class="hbar">
  <button class="hbtn" id="btn-trans">白话对照</button>
  <button class="hbtn" id="ol-btn">本卷骨架</button>
  <span class="sp"></span>
  <span style="letter-spacing:.03em">术语角标可点击 · 段末「译」可展开</span>
</div>
<div class="layout">
<main>
'''

if __name__ == '__main__':
    main()
