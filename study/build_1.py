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

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
SRC   = os.path.join(BASE, 'split', '1.md')
NOTES = os.path.join(BASE, 'split', '1.notes.md')
OUT   = os.path.join(BASE, 'study', '1.html')

# ---------------- 1. 解析正文块 ----------------
PUNCT_TURN = '。？！；：”'   # 问曰：/答曰： 之前出现这些字符，才算对话轮换标记

def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段。
    只在对话轮换处切——问曰：/答曰： 须居段首，或紧邻句末标点；
    「尔时，世尊以偈答曰：」「摩犍提问曰：」式的行文标记不切（否则碎块+译文重复）。"""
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
    # —— 段尾悬「问曰：/答曰：」（前邻句末标点）是对话轮换标记，并入下一段段首，
    #    否则切分后会产生孤立的标记块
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

# ---------------- 2. 语义标注层 ◆ 每卷重写（通读原文后手工标注） ----------------
# 锚点规则：取原文段首 6–15 字，必须截在该段首个术语角标（①等）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 22 重因缘链：（标签, 锚点, 领读）
CHAIN = [
    ('为弥勒广说菩萨行', '答曰：佛于三藏中',
     '三藏中佛只为声闻说法；般若经是第一部为菩萨广说菩萨道的经。'),
    ('为修念佛三昧者增益', '复次，有菩萨修念佛三昧',
     '佛现神足、放金色光——令念佛三昧者倍复增益。'),
    ('佛传：降魔成道·梵天请法', '复次，菩萨初生时',
     '一段浓缩佛传：出生偈→逾城→苦行→降魔成道→梵天请转法轮；收束于「诸法甚深者，般若波罗蜜是」。'),
    ('断「不得一切智」之疑', '复次，有人疑佛不得一切智',
     '万法无量，一人何以尽知？佛住般若实相，自誓「我是一切智人」。'),
    ('为恶师所惑者现神力', '复次，有众生应得度者',
     '为被邪师所误者入三昧王三昧，举身放光，示佛功德。'),
    ('破「幻术惑世」之谤', '复次，有恶邪人',
     '回应嫉妒者的诽谤：佛智岂是幻术。'),
    ('令人信受（十力·四无畏）', '复次，欲令人信受法故',
     '自陈十力、四无所畏，安立圣主之位。'),
    ('令众生欢喜', '复次，佛世尊欲令众生欢喜故',
     '已出邪见之网，当生大喜，恣取法藏。'),
    ('大医王治结使病', '复次，一切众生为结使',
     '结使是病，佛是医王，法是药——佛教的医疗隐喻。'),
    ('示佛身不可思议', '复次，有人念言',
     '两则「量佛身」的故事：菩萨上飞无量佛土，佛身如故。'),
    ('现凡人法的深意', '复次，佛初生时，堕地行七步',
     '既生能语、后反不能？——为令众生自信「此法我亦能学」，示现同凡人法。'),
    ('拔二边、入中道', '复次，有人应可度者，或堕二边',
     '离纵欲与苦行二边，直入中道。'),
    ('分别生身与法身', '复次，分别生身',
     '肉身与法身，供养果报各异。'),
    ('阿鞞跋致相与魔事', '复次，欲说阿鞞跋致',
     '说不退转之相与魔事，为行人辨路。'),
    ('当来供养·三乘记别', '复次，为当来世人',
     '授记般若将南传→西传→北传，及三乘果报。'),
    ('四悉檀：义理总钥匙 ★', '复次，佛欲说第一义悉檀',
     '本卷义理核心：四种「真实」的层次，是全书矛盾说法的解码器；下接六回合攻防。'),
    ('长爪梵志：论议师归佛 ★', '复次，欲令长爪梵志',
     '全卷最精彩的故事：「一切法不受」被一问击破；舍利弗同席证阿罗汉。'),
    ('说诸法实相（二种说法）', '复次，诸佛有二种说法',
     '佛说法的两条线索：观人心而说、观诸法相而说。'),
    ('明无诤处', '复次，有二种说法：一者、诤处',
     '余经明诤处，般若明无诤处——有无皆寂灭。'),
    ('异门说三法门', '复次，余经中多以三种门',
     '余经以善/不善/无记三门说法；般若说「非三门」。'),
    ('异门说四念处', '复次，余经中说四念处',
     '声闻观身不净以除贪；菩萨观身「不得身」——异门说般若。'),
    ('异门说五众', '复次，余经中佛说五众',
     '观五众常与无常，皆非行般若——空亦复空。'),
]
CHAIN_CODA = '如摩诃般若波罗蜜无量无边'
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('悉檀之辩', [
        ('问曰：第一悉檀是真实', '余三悉檀不实？',
         '答：四悉檀各各有实——如、法性、实际，世界门无而第一义门有。'),
        ('问曰：此二经云何通', '两经矛盾怎会通？',
         '答：为断见人说「有受」，为我见人说「无受」——对机不同。'),
        ('问曰：如佛法中说十二因缘', '愚人何能观甚深因缘？',
         '答：此「愚痴」指邪观起见之人，恰是因缘观的对境。'),
        ('问曰：一切有为法，皆无常相应', '无常难道非第一义？',
         '答：若「生」中复有三相则无穷——三相不实，无常是药非实。'),
        ('问曰：云何通', '第一义云何通？',
         '答：离一切过、不可变易、不可胜——余悉檀皆可破，独此不可破。'),
        ('问曰：若诸见皆有过失', '第一义悉檀是何者？',
         '答：过一切语言道，心行处灭——「说诸行处名世界法，说不行处名第一义」。'),
    ], '复次，欲令长爪梵志'),
    ('无诤之辩', [
        ('问曰：佛大慈悲心', '何故还说诤法？',
         '答：布施、无常等皆导入寂灭而说；毕竟空处无可诤。'),
    ], '复次，余经中多以三种门'),
    ('「我」之辩', [
        ('问曰：若佛法中言一切法空', '无我为何说我？',
         '答：随世俗假名说我，如以金钱买铜钱，无人见笑。'),
        ('复次，世界语言有三根本', '三种语根：邪·慢·名',
         '凡夫三语具足，圣人唯存「名字」一语——随俗无咎。'),
        ('复次，若人着无吾我相', '执「无我」亦是执',
         '不空尚不得，何况于空——引《中论》偈为证。'),
    ], '“闻”者，今当说'),
    ('「闻」之辩', [
        ('问曰：“闻”者，云何闻', '耳根？耳识？还是意识？',
         '答：根、尘、意和合方闻——无一法独能闻，故不可问「谁闻」。'),
    ], '“一”者，今当说'),
    ('「一」之辩', [
        ('问曰：佛法中，数、时等法实无', '数时既无，何言一时？',
         '答：随俗假名，如泥木作天像而礼拜，无咎。'),
        ('问曰：不应无一时', '佛处处说「一」！',
         '难者引佛语「一人出世，多人得乐」证「一」实有。'),
        ('答曰：若一与物一', '「一」与瓶：同之过',
         '答：若一即瓶——处处是瓶，衣亦是瓶，名字错乱。'),
        ('问曰：一中过如是', '「一」与瓶：异之过',
         '答：若一异瓶——瓶不名一，一亦非瓶。'),
        ('问曰：虽一数合故', '一数合故瓶为一',
         '答：二门求「一」皆不可得——随俗说一，心实不着。'),
    ], '“时”者，今当说'),
    ('「时」之辩', [
        ('问曰：天竺说“时”名有二种', '说迦罗还是三摩耶？',
         '梵语两「时」：迦罗（实时）与三摩耶（假名时）；佛避「以时为因」的邪见。'),
        ('答曰：如泥丸是现在时', '泥丸·土尘·瓶：破三世',
         '泥丸（现在）—土尘（过去）—瓶（未来）：若时体常一，过去不能作未来。'),
        ('问曰：汝受过去土尘时', '有过去必有未来？',
         '答：未来自住未来相中，云何名过去时。'),
        ('问曰：何以无时', '三世各有自相？',
         '答：若现在已有未来相，即应名现在——三世不成。'),
        ('问曰：过去时、未来时非现在相中行', '三世各行其相',
         '答：过去若复过去则破过去相，若不过去则无过去相——时法无实。'),
        ('答曰：若过去复过去', '过去复过去？',
         '见阴、界、入生灭，假名为时，无别时法。'),
        ('问曰：若无时，云何听', '戒律的时食·非时食？',
         '答：毗尼结戒是世界悉檀实，非第一义实——不应于戒求实法。'),
        ('问曰：若“非时食”', '毗尼何以仍用迦罗？',
         '答：毗尼白衣不闻、不生邪见，故用迦罗无妨。'),
    ], '“如是”、“我”'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：第一悉檀是真实', '问曰：如佛法中说十二因缘',
    '问曰：一切有为法，皆无常相应', '问曰：佛大慈悲心',
    '问曰：不应无一时', '问曰：汝受过去土尘时', '问曰：何以无时',
    '问曰：过去时、未来时非现在相中行', '问曰：若无时，云何听',
    '问曰：若“非时食”', '问曰：虽一数合故', '问曰：一中过如是',
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('作是誓已', '作是誓已'),
    ('是时三千大千世界', '是时三千大千世界'),
    ('又如佛初转法轮时', '又如佛初转法轮时'),
    ('如《舍利弗本末经》中说', '佛欲导引如是等大论议师'),
    ('梵天王白佛：“大德！世界中智', '梵天王白佛：“大德！世界中智'),
]
CUES = ('佛答言：', '佛以偈答：', '摩犍提问曰：', '梵天王白佛')

# 僧睿序的段落领读
PREF_LEADS = {
    '夫万有本于生生': '序的立论：万法本性无生无始，众生因邪思起惑，故需要般若之「照」。',
    '是以马鸣': '龙树出场：像法之末、邪见繁多，故寄迹凡夫、作此释论，为大乘开夷路。',
    '有鸠摩罗耆婆法师者': '译场始末：罗什弘始三年至长安，秦王集五百余人于逍遥园译论。',
    '梵文委曲': '体例交底：「秦人好简」故三分除二；译不备饰——读百卷本须知此背景。',
}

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
        # 只标注「对话轮换」的 问曰：/答曰：（段首或紧邻句末标点），行文答曰不加标记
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
    kind = ' nan' if is_nan else ''          # 独立 class，勿拼成 v-qnan（CSS 永不命中）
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

    i_author   = find(blocks, '长安释僧睿')
    i_preface  = find(blocks, '夫万有本于生生')
    i_verse    = find(blocks, '智度大道佛从来')
    i_q1       = find(blocks, '问曰：佛以何因缘')
    i_coda     = find(blocks, CHAIN_CODA)
    i_lemma    = find(blocks, '摩诃般若波罗蜜初品如是我闻一时释论第二')
    i_jing_mk  = find(blocks, '【经】')
    i_jing_tx  = find(blocks, '如是我闻：一时')
    i_rushi    = find(blocks, '问曰：诸佛经何以故初称')
    i_wo       = find(blocks, '“我”者，今当说')
    i_wen      = find(blocks, '“闻”者，今当说')
    i_yi       = find(blocks, '“一”者，今当说')
    i_shi      = find(blocks, '“时”者，今当说')
    i_end5     = find(blocks, '“如是”、“我”')

    chain_idx  = [find(blocks, a) for _, a, _ in CHAIN]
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

    # 小问卡：非回合的节开篇之问 + 每个以「问曰」起头的回合首块
    qcard_set = {find(blocks, '问曰：诸佛经何以故初称')}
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

    def emit_range(s, e, chain_map=None):
        chain_map = chain_map or {}
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 上一块是否为【经】标记（其后的短经文渲染为经文卡）
        open_stack = []  # 已开启回合的 lr 索引（关闭检查必须针对已开回合本身，
        # 而非队头下一个回合——否则已开回合永不关闭，后续回合嵌套其中）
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
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    H.append(seg_html(b, 'jing'))
                jing_next = False
                continue
            for pa, lead in PREF_LEADS.items():
                if o.startswith(pa):
                    H.append(f'<div class="leadnote">{lead}</div>')
                    break
            if i == i_author or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_lemma or o.strip() == '大智度论卷第一':
                H.append('<div class="caption">—— 卷第一 终 ——</div>' if '终' in o
                         else f'<div class="caption">{o}</div>')
                continue
            if i == i_jing_tx:
                continue
            if i in qcard_set and b['orig'].startswith('问曰：'):
                H.append(qcard_html(b))
                continue
            v = voice_of(i, b)
            no, lab, note = chain_map.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    chain_map = {idx: (n + 1, lab, lead) for n, ((lab, _, lead), idx) in enumerate(zip(CHAIN, chain_idx))}
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    # —— 僧睿序 ——
    H.append('''<section class="chapter" id="sec-0">
    <div class="ch-head"><span class="num">壹</span><h2>僧睿序 · 这部论的使用说明</h2>
    <span class="meta">约一千七百字 · 一刻钟</span></div>
    <p class="lead">这篇序是古代读者拿到的「使用说明」：这部论从何而来、为什么只有一百卷、翻译省掉了什么。义理细节读不懂没关系，抓住三个时间点——龙树造论（约三世纪）→ 罗什东来（401 年）→ 逍遥园译场。</p>''')
    emit_range(i_preface, i_preface + 8)
    H.append('</section>')

    # —— 归敬偈 ——
    H.append('''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">贰</span><h2>归敬偈 · 开讲前的顶礼</h2></div>
    <p class="lead">印度论典的标准开场：龙树先以一偈顶礼佛、法、僧三宝，点名般若经的两位主角——舍利弗与须菩提，然后宣誓开讲。</p>''')
    for j in range(i_verse - 2, i_verse):
        if blocks[j]['orig'].startswith('龙树') or blocks[j]['orig'].startswith('后秦'):
            H.append(f'<div class="caption">{termify(html.escape(blocks[j]["orig"]), TERMS)}</div>')
    emit_range(i_verse, i_verse)
    H.append('</section>')

    # —— 大问一 ——
    n_chars = sum(len(blocks[k]['orig']) for k in range(chain_idx[0], chain_idx[-1] + 1))
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">叁</span><h2>全书第一大问</h2>
    <span class="meta">二十二重因缘 · 约{n_chars // 1000}千字</span></div>
    <p class="lead">龙树自问全书第一个问题：佛为什么要讲《摩诃般若波罗蜜经》？答案不是一条，而是二十二重「复次」——每一重都是一把进入般若的门。读到后面忘了前面时，看左侧进度轨或侧栏。</p>
    <div class="bigq"><span class="bq-tag">问</span><p>佛以何因缘故，说《摩诃般若波罗蜜经》？诸佛法不以无事及小因缘而自发言，譬如须弥山王，不以无事及小因缘而动。今有何等大因缘故，佛说《摩诃般若波罗蜜经》？</p>
    <p class="trans">问：佛是因为什么因缘，演说《摩诃般若波罗蜜经》？诸佛之法，不会因为无事或微小的因缘而亲自发言；就像须弥山王不会因为无事或微小的因缘而动。……</p></div>''')
    emit_range(chain_idx[0], chain_idx[0], chain_map)
    H.append('<div class="chain-note">以下二十一个「复次」，即二十二重因缘的展开</div>')
    emit_range(chain_idx[1], i_coda, chain_map)
    H.append('</section>')

    # —— 五字释 ——
    H.append('''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">肆</span><h2>释「如是我闻一时」· 逐字五门</h2></div>
    <p class="lead">经文正文到此只有五个字：「如是我闻一时」。龙树用近一整卷逐字拆解，每个字都牵出至少一场辩论——这是释论的看家本领：不放过经首任何一个字。</p>''')
    emit_range(i_lemma, i_jing_mk - 1)
    H.append('<div class="lemma-card"><span class="lk">经文</span>'
             '<p class="orig">如是我闻：一时。</p>'
             '<p class="trans">如是我闻（我是这样亲耳听闻的）：有一个时候。</p></div>')

    SUBS = [
        ('sub-rushi', '如是 · 信为能入', i_rushi, i_wo - 1,
         '佛经为何以「如是」开头？答案是「信」——佛法大海，信为能入，智为能度。中间穿插梵天请法与外道摩犍提的两场偈颂对话。'),
        ('sub-wo', '我 · 随俗说我', i_wo, i_wen - 1,
         '佛法讲无我，经首却说我——佛弟子随顺世俗假名说我，如以金钱买铜钱，无人笑话。'),
        ('sub-wen', '闻 · 谁在闻', i_wen, i_yi - 1,
         '耳根无知、耳识刹那、意识不触现在声——到底谁在「闻」？答案是因缘和合，无一法能闻。'),
        ('sub-yi', '一 · 一异之辩', i_yi, i_shi - 1,
         '「一」这个数实有吗？一场围绕「一与瓶是一是异」的经典攻防：说是同一个，处处皆瓶；说是异体，瓶即非一。'),
        ('sub-shi', '时 · 迦罗与三摩耶', i_shi, i_end5,
         '梵语两个「时」：迦罗（实时）与三摩耶（假名时）。佛避「以时为因」的邪见而多说三摩耶——「时」实无，随俗假名。'),
    ]
    for sid, stitle, s, e, lead in SUBS:
        H.append(f'<div class="subsec" id="{sid}"><div class="sub-head">{stitle}</div>'
                 f'<p class="lead">{lead}</p>')
        emit_range(s, e)
        H.append('</div>')
    emit_range(i_end5, len(blocks) - 1)  # 补渲染卷尾「大智度论卷第一」题行（原漏块 166）
    H.append('</section>')

    H.append(OUTRO_HTML)
    chain_links = ''.join(
        f'<a class="ol-ch" href="#ch-{n+1}">{n+1}　{lab}</a>'
        for n, (lab, _, _) in enumerate(CHAIN))
    H.append(FOOT_HTML.replace('OL_CHAIN', chain_links))
    html_out = ''.join(H)
    open(OUT, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 1  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷一</b>（纲领卷）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这是一部什么书？</h3>
    <p>《大智度论》是<b>龙树</b>（约二三世纪）为《摩诃般若波罗蜜经》（大品般若经，90 品）所写的<b>注释</b>，后秦时由<b>鸠摩罗什</b>在长安逍遥园译出。<b>读它等于同时读两部书</b>：被注释的经文片段（页内标为「经」），与龙树的论释（标为「答」「论」）。梵本十万偈，罗什「三分除二」译为一百卷——本页为卷一。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题，标注为「问」；少数是代外道、声闻发出的<b>问难</b>，标注为「问·难」。<b>答曰</b>是论主的回答。<span class="fu-demo">复次</span>表示「再补充一条理由」——一个问题的答案常由十几重「复次」铺成，左侧的<b>因缘进度轨</b>为你防迷路。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 僧睿序速读（10 分钟）→ ② 归敬偈（2 分钟）→ ③ 大问一：先扫二十二重因缘的领读，再精读 <b>16 四悉檀</b> 与 <b>17 长爪梵志</b> → ④ 五字释选读「闻」「一」「时」三场辩论。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">四悉檀是全书钥匙</div><div class="sub">世界 · 为人 · 对治 · 第一义</div><div class="tap">点击展开</div></div>
    <div class="back">佛有时说有我、有时说无我，表面矛盾，实各依不同悉檀而「各各有实」；第一义悉檀「过一切语言道，心行处灭」。读完全书遇到矛盾说法时，回到这里。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">信为能入，智为能度</div><div class="sub">「如是」二字为何居经首</div><div class="tap">点击展开</div></div>
    <div class="back">佛法大海，先以信入，后以智渡；无信如无手入宝山，有手方能自在取宝。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">破立双行，随俗无诤</div><div class="sub">「我」「一时」皆假名</div><div class="tap">点击展开</div></div>
    <div class="back">说我、说时，是世界悉檀故有；第一义中无我无时。佛弟子随俗无诤，不执一边——这也是本卷所有辩论的共同收尾方式。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="解读佛说中表面矛盾的钥匙：佛说有我说无我各依不同悉檀（世界/为人/对治/第一义），四悉檀各各有实而不相违。"><b>问一</b>「四悉檀」是干什么用的？</div>
  <div class="qz" data-a="「是见受不？」——连『一切法不受』这个见解本身，你受不受？以子之矛攻子之盾。长爪因此得法眼净，舍利弗在同席证阿罗汉。"><b>问二</b>长爪梵志立「一切法不受」，佛如何一语破之？</div>
  <div class="qz" data-a="避「以时为因」的邪见——时是假名非实法；戒律（毗尼）中白衣不闻、不生邪见，故仍用迦罗。"><b>问三</b>佛经为何多说「三摩耶」而不说「迦罗」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二</b>　「如是我闻」四字的来历：佛涅槃之夜、大迦叶击揵稚结集三藏、阿难被逐——头未至枕，廓然得悟。整部结集史将在卷二开场上演。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-0">壹 僧睿序</a>
  <a class="ol-sec" href="#sec-1">贰 归敬偈</a>
  <a class="ol-sec" href="#sec-2">叁 大问：佛为何说般若经</a>
  OL_CHAIN
  <a class="ol-sec" href="#sec-3">肆 释「如是我闻一时」</a>
  <a class="ol-sub" href="#sub-rushi">· 如是 · 信为能入</a>
  <a class="ol-sub" href="#sub-wo">· 我 · 随俗说我</a>
  <a class="ol-sub" href="#sub-wen">· 闻 · 谁在闻</a>
  <a class="ol-sub" href="#sub-yi">· 一 · 一异之辩</a>
  <a class="ol-sub" href="#sub-shi">· 时 · 迦罗与三摩耶</a>
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/1.md 双语对勘版与 split/1.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷一试点</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d1-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d1-trans')}catch(e){}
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
<title>大智度论 · 卷一 · 对话流剧场</title>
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
/* 经→论交替（逐段注释型卷） */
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
  <h1>大智度论<span class="vol">卷第一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">僧睿序 — 佛说般若经的二十二重因缘 — 四悉檀 — 长爪梵志 —「如是我闻一时」逐字五门</div>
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
