#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷五十二 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复标记查找（卷 23 先例）；本卷【经】后连续多个经文块，
 jing_next 持续到【论】分隔条才复位（卷 32/46 先例），但仅【经】后首块
 且 ≤60 字者出经文卡，其余一律经声部；经文卡补链号锚点（卷 44 先例）；
 问答合写的 qcard 若同时是链条单元，补链号轨（卷 27/33 先例）；
 节界锚点 SEC_STARTS 单调断言 fail fast（卷 37 先例）。）

用法（在项目根目录运行）：
    python3 study/build_52.py split/52.md split/52.notes.md study/52.html

数据：
    split/52.md        原文＋白话逐段对照
    split/52.notes.md  ①—㊳ 术语注释（本卷实际 38 条，模板 ≥40 断言按
                       实际放宽至 ≥38）
输出：
    study/52.html      单文件自包含教学页（一卷一页）

卷五十二结构（通读 split/52.md 后手工标注；释会宗品第二十四＋释十无品
第二十五，卷中换题一次；六组【经】/【论】交替）：
    章壹   会宗品——富楼那问「使说般若今乃说摩诃衍」；佛答一切三乘善法
           皆摄入般若，摩诃衍与般若无二无别；论：为新学钝根发问、三乘
           善法皆为涅槃（三门）、空义一故随顺无错
    章贰   十无品·菩萨不可得——须菩提十无之赞（前际后际中际不可得·
           但有名字·毕竟不生）；舍利弗连环十问；须菩提以众生空五众空
           六度空答；论：空行第一何以更说、大树一斫不能办喻、以我喻
           菩萨（石蜜喻甘露）、舍利弗事事致问为断疑、五众空亦非菩萨
    章叁   十无品·无边与假名——色如虚空无边无中；一切种一切处求菩萨
           不可得（自法中无自法他法）；菩萨但有假名（色名非色）；论：
           色有形云何无边（四大无处不有不可以斗称量）、色离心如草木
           瓦石、假名字中假名字相不可得
    章肆   十无品·毕竟不生——诸法和合生故无自性；无常亦不失（破常倒
           断灭倒）；色非作法作者不可得；毕竟不生即是般若波罗蜜无二无
           别；不没不悔如梦如幻；论：眼识和合不得言谁见、云何以般若教
           般若、梦喻觉已无恐
    章伍   五种正观·无二法数——不受不视不住不着不言是；不生非色不灭
           非识；色乃至一切种智入无二法数；论：五种正观行（空聚落喻）、
           未破色生爱破色又着空故说不二

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · CHAIN 30 单元：壹章 6＋贰章 10＋叁章 4＋肆章 6＋伍章 4；块 2 段首
    「尔时，慧命①」角标紧随 5 字之后，锚点取角标后术语前 8 字
    「富楼那弥多罗尼子」（find 的 o[:60] 包含匹配定位，卷 51 先例）；
  · 一组嵌套攻防立 ROUND_GROUPS：菩萨无得之辩 6 回合（26–44：何以更说·
    即是菩萨·以我喻菩萨·事事致问·五众应有·空即是菩萨）；其余孤立问答
    （色有形云何无边、末后何以说无二法数）保持 v-q/v-a 声部不立回合；
  · 他宗问难八处：上已说今何以更说（前后相违）、以我喻菩萨（比喻之难）、
    舍利弗何以事事致问（行为之难）、五众应有（立论之难）、空即是菩萨
    （追难）、色有形云何无边（现量之难）＋回合内 31（解是法者即是
    菩萨）与 102（末后何以说无二）为论主设问不标；
  · 本卷无论中叙事（空聚落、石蜜、梦喻皆为设喻），STORIES 留空；无序
    跋，PREF_LEADS 留空。
"""
import re, os, html, sys

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用，卷 6/62 先例）
    SRC = os.path.join(_BASE, 'split', '52.md')
    NOTES = os.path.join(_BASE, 'split', '52.notes.md')
    OUT = os.path.join(_BASE, 'study', '52.html')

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
    t = trans.replace('回答道：', '答：').replace('回答：', '答：').replace('回答说：', '答：') \
        if trans else trans   # 「回答X：」回字会残留在上一片译文尾部，统一归一为「答：」再对位
    tps = [t for t in re.split(r'(?=(?:问：|答：))', t) if t] if t else []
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
# 链条 30 单元：（标签, 锚点, 领读）——壹章 6＋贰章 10＋叁章 4＋肆章 6＋伍章 4
CHAIN = [
    # —— 壹 会宗品 ——
    ('富楼那之问', '富楼那弥多罗尼子',
     '问：佛使须菩提为菩萨说般若，今乃说摩诃衍为？——义一而名字异，新学之惑。'),
    ('佛印定·随顺般若', '“须菩提！以是因缘故',
     '佛印定：摩诃衍不异般若波罗蜜，般若波罗蜜不异摩诃衍——无二无别。'),
    ('论·为新学发问', '者言：富楼那虽自无疑',
     '富楼那自无疑，为新学钝根者不解「义一名异」故问；佛答随顺无违错。'),
    ('论·涅槃三门', '此义初已论之',
     '随顺的因缘：三乘善法皆为涅槃，涅槃门三种——一切法皆入空、无相、无作门。'),
    ('论·三乘法分类', '何等三乘助道法摄在般若中',
     '分类：三十七品三脱门是三乘共法，六度是菩萨法，十力乃至常舍行是佛法。'),
    ('论·空义一故无错', '复次，摩诃衍空',
     '摩诃衍空般若亦空，空义一故随顺无错；从不合不散无色无形到一相无相。'),
    # —— 贰 十无品·菩萨不可得 ——
    ('经·十无之赞', '慧命须菩提白佛言',
     '须菩提立宗：菩萨前际后际中际不可得、但有名字、毕竟不生——我当教谁般若？'),
    ('经·舍利弗连环问', '舍利弗问：“须菩提',
     '舍利弗连环十问：一一追「何因缘故」——为断新学之疑而设问。'),
    ('经·众生空故', '尔时，须菩提报舍利弗言',
     '答问之纲：众生无所有、空、离故菩萨前际不可得；色受想行识例同。'),
    ('经·六度亦尔', '“舍利弗！檀波罗蜜',
     '六度空、离、性无，菩萨前际不可得——空中前后中际不可得，空菩萨前际无二无别。'),
    ('论·何以更说', '问曰：上已说',
     '问：前已说为谁说般若，今何以更说？答：不应作是问——须菩提空行第一，常乐说空。'),
    ('论·大树一斫喻', '复次，上略说',
     '十种广分别之由：「若无我为谁修善」之忧——我本来自无，今无所失；大树不可一斫。'),
    ('论·以我喻菩萨', '答曰：是般若波罗蜜中',
     '先破罪中之我（易解易化），后破一切法空（耳闻眼见相违）；以小喻大，如石蜜喻甘露。'),
    ('论·事事致问之由', '答曰：须菩提声闻人',
     '舍利弗事事质问：恐人疑佛偏顺须菩提；亦令须菩善于佛前善分别深义，使众敬信。'),
    ('论·我众生人一物', '须菩提答义：我、众生、人',
     '我众生人即是一物：未得道名凡夫，悟空小深名辟支佛，大慈大悲行六度名菩萨。'),
    ('论·空亦非菩萨', '问曰：若五众空者',
     '追难：空即是菩萨？答：五众空亦非菩萨——空无所有、无分别故。'),
    # —— 叁 十无品·无边与假名 ——
    ('经·色如虚空', '“如舍利弗言：‘色无边故',
     '色如虚空：边不可得、中不可得——无边无中但说名虚空，故色无边菩萨亦无边。'),
    ('经·一切处不可得', '“如舍利弗言：‘何因缘故，于一切种',
     '色于色中不可得、于受中不可得……乃至菩萨于般若中亦不可得——一切法无所有。'),
    ('经·但有假名', '“如舍利弗言：‘何因缘故说菩萨',
     '色是假名，受想行识是假名，色名非色；名字相空故，菩萨但有假名。'),
    ('论·色有形云何无边', '问曰：心、心数法无形',
     '答：无处不有色，不可以五情得其限、不可以斗称量其多少——四大无处不有故名大。'),
    # —— 肆 十无品·毕竟不生 ——
    ('经·说我毕竟不生', '“如舍利弗言：‘何因缘故，说我',
     '我毕竟不可得，云何当有生？色乃至声闻佛毕竟不可得，云何当有生？'),
    ('经·无常亦不失', '“复次，舍利弗！一切法无常',
     '无常破常倒、不失破断灭倒——无常即是动相即是空相，入实相之门。'),
    ('经·毕竟不生即般若', '‘何因缘故，毕竟不生法',
     '毕竟不生即是般若波罗蜜，般若波罗蜜即是毕竟不生——无二无别。'),
    ('经·不没不悔', '‘何因缘故，菩萨闻',
     '菩萨不见诸法有觉知相，见一切法如梦如幻如炎如影如化——故不怖不畏。'),
    ('论·眼识和合喻', '是众法亦从和合边生',
     '眼色明空欲见心和合生眼识——各各不得有所见，和合中亦不应有见；见法毕竟空。'),
    ('论·以般若教般若', '“毕竟不生，当教谁般若”者',
     '毕竟不生即实相即般若——云何以般若教般若？离毕竟不生更无菩萨可教。'),
    # —— 伍 五种正观·无二法数 ——
    ('经·不受不视不住不着', '白佛言：“世尊！菩萨摩诃萨行',
     '行般若时于一切法：不受、不视、不住、不着、不言是——五众六度例同。'),
    ('论·五种正观行', '者言：须菩提白佛',
     '五正观：不受（无常火烧心）、不视（不取相）、不住（空聚落喻）、不着、不言是色。'),
    ('论·空聚落喻', '所谓“不受”',
     '五众如空聚落，贼所止处，智者不应久住——无量过罪云何可着。'),
    ('论·入无二法数', '问曰：末后何以故说',
     '未破色生爱结，破色又着空见——今以空智观色皆空不二，故说入无二法数。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('菩萨无得之辩', [
        ('问曰：上已说', '何以更说？',
         '答：不应作是问——须菩提空行第一，常以空门利益众生。'),
        ('问曰：众生及五众法毕竟不生', '解法者即菩萨？',
         '答：毕竟不生不名为色——五众是生相，毕竟不生中无是分别。'),
        ('问曰：我与菩萨是一物', '云何以我喻菩萨？',
         '答：先破罪中之我易化，后破一切法空难解；以小喻大如石蜜喻甘露。'),
        ('问曰：舍利弗知空、无我义', '何以事事致问？',
         '答：断新学「佛偏顺须菩提」之疑；令善分别深义，使众敬信。'),
        ('问曰：五众和合有菩萨', '五众应有？',
         '答：无我故五众无所属，无所属故空，空故无菩萨。'),
        ('问曰：若五众空者', '空即是菩萨？',
         '答：空无所有、无分别故，五众空亦非菩萨。'),
    ], '若说无菩萨，则三世皆无'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：上已说',             # 前后相违之难
    '问曰：我与菩萨是一物',     # 比喻之难
    '问曰：舍利弗知空、无我义', # 行为之难
    '问曰：五众和合有菩萨',     # 立论之难
    '问曰：若五众空者',         # 追难
    '问曰：心、心数法无形',     # 现量之难
}
# 「问曰：众生及五众法毕竟不生」（解法者即菩萨）与「问曰：末后何以故说」
# （入无二法数）为论主设问，不标。

STORIES = []   # 本卷无论中叙事，空聚落·石蜜·梦喻皆为设喻
CUES = ()      # 本卷无对话引文声部

PREF_LEADS = {}   # 本卷无序跋

# ---------------- 3. 定位 ----------------
def find(blocks, anchor):
    for i, b in enumerate(blocks):
        o = b['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit('锚点未找到: ' + anchor)

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找——卷 23 先例"""
    for i in range(start, len(blocks)):
        if blocks[i]['orig'].strip() == anchor:
            return i
    raise SystemExit('锚点未找到(自后查找): ' + anchor)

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
        rail = (f'<span class="rail" title="单元 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has_trans}"{chain_attr}>'
            f'{rail}<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard_html(b, ch=None):
    """小问卡：与大问卡同族样式的细粒度问题卡
    （问卡若是某链条单元，补链号锚点与进度轨，保证侧栏可定位——卷 27/33 先例）"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="qcard{nan} has-trans"{ch_attr}>{rail}<span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card_html(b, ch=None):
    """经文卡：【经】分隔条后紧邻的短经文（≤60字），含白话对照。
    经文卡若是链条单元，补链号锚点与进度轨（卷 44 先例）。"""
    inner = termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="lemma-card"{ch_attr}>{rail}<span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    # 本卷注释实有 38 条（①—㊳），模板默认 ≥40 按实际放宽并注明
    assert len(TERMS) >= 38, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位（五组【经】/【论】交替＋卷中换题） ----
    i_title  = find(blocks, '大智度论释会宗品第二十四')       # 块0 卷首标题
    i_lun1   = find(blocks, '【论】')                          # 第一组【论】
    i_pin2   = find(blocks, '大智度论释十无品第二十五')        # 块11 十无品品题
    J, st = [], 0
    for _ in range(5):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_s3, i_s4, i_s5 = J[2], J[3], J[4]                       # 叁＝无边假名之经，肆＝毕竟不生之经，伍＝无二法数之经
    i_volend = find(blocks, '大智度论卷第五十二')

    SEC_STARTS = [i_pin2, i_s3, i_s4, i_s5, i_volend]
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'大节边界非单调: {a} >= {b2}'   # fail fast（build_37 先例）

    chain_idx = [find(blocks, a) for _, a, _ in CHAIN]
    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            assert en > s, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s, en, gname, lab, lead, k + 1))

    # 小问卡：每个以「问曰」起头的回合首块（本卷无回合外的节开篇之问）
    qcard_set = set()
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    caption_set = {i_title, i_pin2}

    def voice_of(i, b):
        o = b['orig']
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e):
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 上一块是否为【经】标记
        jing_first = False  # 【经】后首块（短则出经文卡，其余一律经声部）
        open_stack = []     # 已开启回合的 lr 索引（关闭检查针对已开回合本身）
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
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True; jing_first = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            # 本卷【经】后有连续多个经文块：jing_next 持续到【论】分隔条才复位
            # （卷 32/46 先例）；但仅首块且 ≤60 字出经文卡，其余一律经声部
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                no, lab, note = chain_map.get(i, (None, None, ''))
                if len(o) <= 60 and jing_first and i not in story_set:
                    H.append(lemma_card_html(b, (no, lab) if no else None))
                else:
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_first = False
                continue
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第五十二 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b, chain_map.get(i)))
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

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 会宗品 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>会宗品 · 般若会归一宗</h2>
    <span class="meta">六目 · 约{chars(0, i_pin2)}千字</span></div>
    <p class="lead">【经】富楼那问：佛使须菩提为菩萨说般若波罗蜜，今乃说摩诃衍为？佛答：一切三乘善法皆摄入般若波罗蜜中；摩诃衍不异般若，无二无别。【论】富楼那自无疑，为新学钝根者「不解义一而名字异」故发问；三乘善法皆为涅槃，涅槃三门；摩诃衍空般若亦空，空义一故随顺无错。</p>''')
    emit_range(0, i_pin2 - 1)
    H.append('</section>')

    # —— 贰 十无品·菩萨不可得 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>十无品 · 菩萨不可得</h2>
    <span class="meta">十目 · 一辩六回合 · 约{chars(i_pin2, i_s3)}千字</span></div>
    <p class="lead">【经】须菩提十无之赞：菩萨前际后际中际不可得、但有名字、毕竟不生——舍利弗连环十问「何因缘故」，须菩提以众生空、五众空、六度空一一答之。【论】空行第一何以更说？大树不可一斫喻；以我喻菩萨（石蜜喻甘露——先破罪中之我易化，后破法空难解）；舍利弗事事致问为断新学之疑；五众空亦非菩萨。</p>
    <div class="bigq"><span class="bq-tag">问</span><p>菩萨摩诃萨前际不可得，后际不可得，中际不可得……于一切种、一切处，求菩萨不可得。世尊！我当教何等菩萨摩诃萨般若波罗蜜？</p>
    <p class="trans">须菩提立宗：菩萨在三世中、在五蕴中、在一切种类处所中都了不可得——那么我应当教哪位菩萨般若波罗蜜呢？舍利弗连环追问每一句的「何因缘故」，本卷经论即依这组问答展开。</p></div>''')
    emit_range(i_pin2, i_s3 - 1)
    H.append('</section>')

    # —— 叁 十无品·无边与假名 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>无边与假名 · 求菩萨不可得</h2>
    <span class="meta">四目 · 约{chars(i_s3, i_s4)}千字</span></div>
    <p class="lead">【经】色如虚空——边不可得、中不可得；色于色中不可得、于受中不可得，乃至菩萨于般若中不可得；色是假名、六度是假名，名字相空故菩萨但有假名。【论】色有形云何无边？四大无处不有，不可以五情得其限、不可以斗称量；色离心心数法如草木瓦石；假名字中假名字相不可得。</p>''')
    emit_range(i_s3, i_s4 - 1)
    H.append('</section>')

    # —— 肆 十无品·毕竟不生 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>毕竟不生 · 即是般若</h2>
    <span class="meta">六目 · 约{chars(i_s4, i_s5)}千字</span></div>
    <p class="lead">【经】诸法和合生故无自性；一切法无常亦不失——无常破常倒、不失破断灭倒；色非作法，作者不可得故毕竟不生；毕竟不生即是般若波罗蜜，无二无别；菩萨闻之心不没不悔——不见诸法觉知相，如梦如幻。【论】眼色明空和合生识，不得言谁见；云何以般若教般若；梦中见怖畏，觉已无恐。</p>''')
    emit_range(i_s4, i_s5 - 1)
    H.append('</section>')

    # —— 伍 五种正观·无二法数 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>五种正观 · 入无二法数</h2>
    <span class="meta">四目 · 约{chars(i_s5, len(blocks))}千字</span></div>
    <p class="lead">【经】菩萨行般若时于一切法不受、不视、不住、不着、不言是；不见色乃至一切种智；色不生是非色、色不灭相是非色——色乃至一切种智入无二法数。【论】五种正观行：不受（无常火能烧心）、不视（不取相）、不住（空聚落贼所止处）、不着（无量过罪）、不言是色（不以邪见说）；未破色生爱，破色又着空——故说离二入不二。</p>''')
    emit_range(i_s5, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(offs):
        return ''.join(f'<a class="ol-ch" href="#ch-{n}">{n}　{CHAIN[n-1][0]}</a>'
                       for n in offs)
    CH_SEC = [(1, range(1, 7)), (2, range(7, 17)), (3, range(17, 21)),
              (4, range(21, 27)), (5, range(27, 31))]
    ol = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, num, title in [('sec-1', '壹', '会宗品·般若会归一宗'), ('sec-2', '贰', '十无品·菩萨不可得'),
                            ('sec-3', '叁', '无边与假名'), ('sec-4', '肆', '毕竟不生·即是般若'),
                            ('sec-5', '伍', '五种正观·无二法数')]:
        ol += f'<a class="ol-sec" href="#{sid}">{num} {title}</a>'
        for s, rng in CH_SEC:
            if f'sec-{s}' == sid:
                ol += chain_links(rng)
    ol += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    H.append(FOOT_HTML.replace('OL_SECS', ol))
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
HERE = 52  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十二</b>（会宗品·十无品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这是一部什么书？</h3>
    <p>《大智度论》是<b>龙树</b>（约二三世纪）为《摩诃般若波罗蜜经》（大品般若经，90 品）所写的<b>注释</b>，后秦时由<b>鸠摩罗什</b>在长安逍遥园译出。梵本十万偈，罗什「三分除二」译为一百卷——本页为卷五十二，释「会宗品」并「十无品」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题，标注为「问」；少数是代外道、声闻发出的<b>问难</b>，标注为「问·难」。本卷看点：舍利弗对须菩提的<b>连环十问</b>（经文中，声部「经」），与龙树论的<b>菩萨无得之辩</b>六回合。<span class="fu-demo">复次</span>表示「再补充一条理由」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-jing"></i>经 · 经文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替六组。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（45–75 分钟）</h3>
    <p>① 壹章会宗品速读（10 分钟）→ ② 贰章先读<b>菩萨无得之辩</b>六回合，再扫舍利弗连环问（15 分钟）→ ③ 叁肆章选读<b>假名</b>与<b>毕竟不生</b>二目 → ④ 伍章五种正观＋读毕自测。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">会宗：般若是宗体</div><div class="sub">义一而名字异</div><div class="tap">点击展开</div></div>
    <div class="back">富楼那之问的结症是「不解义一而名字异」：般若是宗，摩诃衍是乘，三十七品、六度、十力皆摄入般若——摩诃衍不异般若波罗蜜，无二无别。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">十无的读法</div><div class="sub">不是我消失了，是本来无生</div><div class="tap">点击展开</div></div>
    <div class="back">「我，从本已来无，非先有今无」——修行者若认为先有我今以般若故无，便生忧戚；知我本来自无，今无所失，故无所忧。大树不可一斫，故须十种广分别。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">五种正观</div><div class="sub">不受·不视·不住·不着·不言是</div><div class="tap">点击展开</div></div>
    <div class="back">五众如空聚落，贼所止处，智者不应久住；未破色则生爱结，破色又着空见——故色乃至一切种智皆离二边，入无二法数。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="为新学钝根者「不解义一而名字异」：佛使说般若，须菩提乃说摩诃衍，似有出入。佛以一切三乘善法皆摄入般若、摩诃衍与般若无二无别答之。"><b>问一</b>富楼那之问的结症是什么？佛如何答？</div>
  <div class="qz" data-a="须菩提是声闻人、德不如菩萨，而于佛前说深般若，新学菩萨或疑佛偏顺须菩提；舍利弗事事质问，令须菩提善分别深义，使众人敬信。"><b>问二</b>舍利弗明知空义，何以对须菩提事事致问？</div>
  <div class="qz" data-a="无常破「常倒」，不失破「断灭倒」；「无常即是动相，即是空相」——合此二即入实相之门。"><b>问三</b>「一切法无常亦不失」双遣哪两种颠倒？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十三</b>　无生品：承「毕竟不生」再进一步——色无生、菩萨无生、诸法无生；「若菩萨闻作是说心不没不悔」的深观延续。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  OL_SECS
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/52.md 双语对勘版与 split/52.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十二</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d52-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d52-trans')}catch(e){}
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
<title>大智度论 · 卷五十二 · 对话流剧场</title>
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
.sw-jing{background:var(--bronze)}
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
  <h1>大智度论<span class="vol">卷第五十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">会宗——般若摄三乘一切善法 — 十无——菩萨不可得·但有假名·毕竟不生</div>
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
