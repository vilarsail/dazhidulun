#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷四十一 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、find_from 重复标记、
 qcard 链号轨、jing_next 持续到【论】才复位（卷 32 先例）；
 段首「◎」分段工具残留统一剥除（卷 31/33/34 先例）；
 节界锚点 SEC_STARTS 单调断言 fail fast（卷 37 先例））

用法（在项目根目录运行）：
    python3 study/build_41.py split/41.md split/41.notes.md study/41.html

数据：
    split/41.md        原文＋白话逐段对照
    split/41.notes.md  ① 术语　释义……（本卷实际 50 条）
输出：
    study/41.html      单文件自包含教学页（一卷一页）

卷四十一结构（通读 split/41.md 后手工标注；释三假品第七 + 释劝学品第八，
卷中换题一次）：
    章壹   三假品(上)·但名字假——佛命须菩提说般若，须菩提言「不见是法
           名菩萨」；佛说般若·菩萨·菩萨字但有名字（我名·身·五众·根尘
           ·头·草木·诸佛·梦响影幻炎化）；命说之辩二回合；火喻名字与义；
           三种波罗聂提（法假·受假·名字假）★
    章贰   三假品(下)·不见与不著——不见色名字常无常乐苦我无我；有为
           无为性中不见；诸法不见法性；怖畏之辩二回合（心心数法不可得）
    章叁   劝学品(上)·当学般若——欲具足六度、知诸法、断结使、得诸三昧、
           满众生愿当学般若；重说之辩一回合（初品已说何以重说）；受为
           系缚主
    章肆   劝学品(下)·堕顶与法爱——不堕恶道贫贱声闻辟支佛不堕顶；无
           方便入三昧是堕顶；法爱是顺道法爱生（药反成病·熟瓶盛水）；
           堕顶之辩五回合
    章伍   无生与心净——云何无生：十八空互不见；不念一切法；心相常净
           （虚空客尘喻）；菩提心·无等等心·大心差别；菩提亦虚诳；从佛
           口生四第一；心净之辩三回合；三乘同学般若

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 本卷无叙事故事（火喻、骨喻、熟瓶、客尘均为论中设喻，嵌入论证行文），
    STORIES 留空；
  · 他宗问难判定：「须菩提言无菩萨与佛相反、佛何以同之」（文本内部张力）、
    「得顶不堕云何顶堕」（经文自相矛盾之难）、「般若是菩萨事何以三乘学」
    （声闻立场之难）三处标「问难」；重说型设问（初品已说何以重说、顶先
    已说何以重说）依卷四十先例不标问难；
  · 五组嵌套攻防：命说之辩（2）·怖畏之辩（2）·重说之辩（1）·堕顶之辩
    （5）·心净之辩（3），共 13 回合；22 目设 rail（含经文一目：云何无生）；
  · 十三个问曰全部是回合首块 → 13 张问卡（无独立的节开篇之问）。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '41.md')
    NOTES = os.path.join(BASE, 'split', '41.notes.md')
    OUT   = os.path.join(BASE, 'study', '41.html')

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
    lines = [l.replace('◎', '') for l in open(SRC, encoding='utf-8').read().split('\n')]
    # 本卷段首「◎」（分段工具残留标记）统一剥除（卷 31/33/34 先例）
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

# ---------------- 2. 语义标注层 ◆ 卷四十一（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 22 目（rail；含经文一目）——
CHAIN = [
    ('问：佛何以命须菩提', '问曰：佛既不自说',
     '答：菩萨利根胜声闻，佛何不自说？——舌相中已有二因缘，下举复次三：众畏佛不敢问、般若须杂说。'),
    ('须菩提承佛力说·传语人喻', '尔时，众会闻佛命须菩提',
     '众会惊疑：自智慧力还是佛力？须菩提自陈传语人——夜行险道无人执灯必不得过。'),
    ('问：言无菩萨，佛何以同', '问曰：佛命须菩提为诸菩萨说般若',
     '答：着心说与不着心说——须菩提不着心说空，佛印可不诃；常行空三昧故。'),
    ('释：名字与义·火喻', '复次，凡有二法',
     '凡法唯有名字与义二：能照能烧和合假名为火；说火不烧口、索火不得水——名不在三处，菩萨亦尔。'),
    ('释：坐禅观骨·草木设喻', '复次，菩萨有二种',
     '坐禅者以骨分和合为喻，诵经者以草木为喻——常习常观故以为喻，一一推寻皆无根本。'),
    ('释：三种波罗聂提（三假总纲）', '菩萨应如是学三种波罗聂提',
     '法假（五众等法）→受假（和合取相：众生·头骨·树）→名字假（梁椽瓦边立屋名）；行者先坏名字、次破受、破法，到诸法实相。'),
    ('释：不见与不著', '释曰：菩萨行般若波罗蜜',
     '观色法名字非常非无常；不见般若菩萨故破着——无碍智慧中增益六度入菩萨位，此章佛自教菩萨作如是观。'),
    ('问：怖畏何以重问三', '问曰：若佛已说不恐畏因缘',
     '须菩提三问怖畏：恐堕邪见→凡夫见心可得故怖、菩萨知心虚妄故不怖→意及意识是怖畏根本。'),
    ('问：初品已说何以重说', '问曰：初品中言',
     '答：初品劝行未说般若体，今因闻般若味劝学六度等；又破「空即断灭无所复作」之疑；深妙故重说。'),
    ('释：受为系缚主', '一切世间系缚，受为主',
     '乐受生贪、苦受生瞋、不苦不乐受生痴——故经但说「知六受」，余心数法不说。'),
    ('问：何等善根不堕四事', '问曰：何等善根故',
     '答：不贪不瞋不痴三善根——结使衰薄，深入禅定慈悲般若，无事不得，何况四事。'),
    ('问：何以但问堕顶', '问曰：何以四事中但问堕顶',
     '答：三事先已说，堕顶未说故问。'),
    ('问：顶先已说何以重说', '问曰：“顶”者是法位',
     '答：虽释其义而名字各异；下明法爱为「生」——如药反成病、生瓶不堪盛水。'),
    ('问：一事何以名顶·位·不生', '问曰：是一事，何以故名为',
     '答：柔顺忍无生忍中间所有法名顶；住顶直趣佛道不复畏堕——如声闻暖忍中间名顶法。'),
    ('问：得顶不堕，云何顶堕', '问曰：若得顶不堕',
     '答：垂近应得而失名堕——上山既到顶不畏，未到之间倾危；顶增长坚固即菩萨位、即无生忍。'),
    ('经：云何无生·十八空互不见', '舍利弗问须菩提：“云何名菩萨摩诃萨',
     '内空不见外空、外空不见内空，十八空各各互不见；复次不念一切法——行般若得入菩萨位，心不应念不应高。'),
    ('问：菩提心·无等等心·大心', '问曰：“菩提心',
     '答：初发缘道名菩提心；檀尸二度安立亦名菩提心；羼提毗梨耶似佛心（割肉慈念怨家）名无等等心；大悲方便拔苦名大心。'),
    ('释：心相常净·客尘喻', '复次，菩萨得如是大智',
     '如虚空假来烟云覆蔽，心常自清净、烦恼客来故不净——此清净非汝所作，不应自高，毕竟空故。'),
    ('问：舍利弗何以重问', '问曰：舍利弗知心相常净',
     '发心深入深着，虽闻心空犹取无心相——须菩提答：无心相中毕竟清净，有无不可得，不应难。'),
    ('释：菩提亦虚诳', '诸菩萨深着阿耨多罗三藐三菩提故',
     '「云何菩提亦虚诳？」众心惊不悦；须菩提三思于佛前以实相答：菩提从虚诳法边生，亦是空、不坏不分别。'),
    ('释：从佛口生·四第一', '“从佛口生”者',
     '婆罗门从梵口生喻；取法分不取财分；舍利弗智慧、目连神足、迦叶头陀、须菩提无诤——各第一。'),
    ('问：三乘何以皆学般若', '问曰：般若波罗蜜是菩萨事',
     '答：般若说诸法实相即无余涅槃，三乘同归；离空解脱门无道无涅槃——故三乘皆应学。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('命说之辩', [
        ('问曰：佛既不自说', '佛何以命须菩提说？',
         '答：舌相中已有二因缘；佛威德尊重众不敢问；般若有杂说、法身说二种，故命须菩提为首。'),
        ('问曰：佛命须菩提为诸菩萨说般若', '言「无菩萨」与佛相反，佛何以同之？',
         '答：二种说——着心说与不着心说；须菩提不着心说空故佛不诃；常行空三昧知诸法空。'),
    ], '复次，凡有二法'),
    ('怖畏之辩', [
        ('问曰：若佛已说不恐畏因缘', '已说不怖因缘，何以重问？',
         '答：恐「法都空无所有堕邪见」——佛明言心心数法不可得不可见，故无畏；凡夫怖、菩萨不怖之别。'),
        ('问曰：若尔者，何以复有第三问', '何以还有第三问？',
         '答：意识中多分别故生怖，五识时顷促无所分别——欲破怖畏根本，故重问无咎。'),
    ], '若菩萨能行如是般若波罗蜜'),
    ('重说之辩', [
        ('问曰：初品中言', '初品已说「当学般若」，何以重说？',
         '答：初品劝行未说般若体；今已闻般若味，因欲得六度等功德当学；又破「空是断灭」之疑；深妙故重说。'),
    ], '“六波罗蜜”义'),
    ('堕顶之辩', [
        ('问曰：何等善根故', '何等善根不堕恶道贫贱声闻辟支佛与顶？',
         '答：不贪善根入禅定、不瞋善根入慈悲、不痴善根入般若——无事不得，何况四事。'),
        ('问曰：何以四事中但问堕顶', '四事何以但问堕顶？',
         '答：三事先已说，堕顶未说故问。'),
        ('问曰：“顶”者是法位', '顶先已说，何以重说？',
         '答：虽释其义名字各异；法爱于无生忍无利益故名「生」——药反成病，法爱为累。'),
        ('问曰：是一事，何以故名为', '一事何以名顶·位·不生？',
         '答：柔顺忍无生忍中间名顶；住顶直趣佛道——如声闻暖忍中间名顶法。'),
        ('问曰：若得顶不堕', '得顶不堕，云何「顶堕」？',
         '答：垂近应得而失名堕——上山既到顶不畏，未到之间倾危；顶增长坚固名菩萨位、亦名无生忍。'),
    ], 'JING@复次，“位”者'),
    ('心净之辩', [
        ('问曰：“菩提心', '菩提心·无等等心·大心有何差别？',
         '答：发心缘道·檀尸安立名菩提心；羼提毗梨耶似佛心名无等等心；大悲方便拔苦、灭一切观不堕断灭名大心。'),
        ('问曰：舍利弗知心相常净', '舍利弗已知常净，何以重问？',
         '答：发心深入深着，虽闻心空犹取无心相——无心相中毕竟清净，有无不可得，不应难。'),
        ('问曰：般若波罗蜜是菩萨事', '般若是菩萨事，何以三乘皆学？',
         '答：般若说诸法实相即无余涅槃，三乘同归；离空解脱门无道无涅槃。'),
    ], '大智度论卷第四十一'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：佛命须菩提为诸菩萨说般若',     # 言无菩萨与佛相反，佛何以同之
    '问曰：若得顶不堕',                   # 得顶不堕与顶堕自相矛盾之难
    '问曰：般若波罗蜜是菩萨事',           # 声闻立场：般若是菩萨事何以三乘学
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
# 本卷无叙事故事：火喻·骨喻·熟瓶·客尘皆为论中设喻，嵌入论证行文，保守不标。
STORIES = []
CUES = ()

PREF_LEADS = {}   # 本卷无序文

# 节开篇之问（升级为问卡；若同时是链条单元则带 rail）
# 本卷问曰全部是回合首块，无独立的节开篇之问。
QCARD_ANCHORS = []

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

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找（skill §5 坑位惯例）"""
    for i in range(start, len(blocks)):
        if blocks[i]['orig'].strip() == anchor:
            return i
    raise SystemExit('锚点未找到(自后查找): ' + anchor)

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
    is_verse = '\n' in b['orig'] and voice not in ('jing', 'story', 'cue')   # 多行叙事段非偈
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
    """小问卡：与大问卡同族样式的细粒度问题卡"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    # 问卡若是某链条单元（节开篇之问），补链号锚点与进度轨，保证侧栏可定位
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="qcard{nan} has-trans"{ch_attr}>{rail}<span class="qk">{qk}</span>'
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 50 条

    # ---- 卷内定位 ----
    i_cap1   = find(blocks, '大智度论释三假品第七')           # 卷题（三假品）
    i_cap8   = find(blocks, '大智度论释劝学品第八')           # 卷中换题（劝学品）
    i_volend = find(blocks, '大智度论卷第四十一')             # 卷尾
    J = []                                                    # 五段【经】块
    st = 0
    for _ in range(5):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    assert all(J[n] < J[n + 1] for n in range(4)), f'【经】块位置异常: {J}'
    assert J[0] == i_cap1 + 2, f'首【经】应紧跟卷题与译者: J[0]={J[0]}'

    # 节界锚点单调断言（卷 37 先例，fail fast）；J[0] 在壹章内部，不作节界
    SEC_STARTS = [i_cap1, J[1], i_cap8, J[3], J[4]]
    SEC_ENDS   = [J[1] - 1, i_cap8 - 1, J[3] - 1, J[4] - 1, i_volend]   # 含端
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'节界非单调: {a} >= {b2}'

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN:
        n += 1
        chain_map[find(blocks, anc)] = (n, lab, lead)
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        if gend.startswith('JING@'):    # 组止于其后第一个【经】（分组标记不可作锚）
            a = find(blocks, gend[5:])
            e = find_from(blocks, '【经】', a + 1)
        else:
            e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            assert en > s, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s, en, gname, lab, lead, k + 1))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    # 小问卡：节开篇之问 + 每个以「问曰」起头的回合首块
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    caption_set = {i_cap1, i_cap8}

    def voice_of(i, b):
        o = b['orig']
        if o.startswith(CUES): return 'cue'
        if i in story_set: return 'story'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or chain_map
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False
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
            for pa, lead in PREF_LEADS.items():
                if o.startswith(pa):
                    H.append(f'<div class="leadnote">{lead}</div>')
                    break
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            # 本卷【经】后有连续多个经文块：jing_next 持续到【论】分隔条才复位
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if i in caption_set:
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.startswith('圣者龙树') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第四十一(释第七品讫第八品) 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b, cmap.get(i)))
                continue
            v = voice_of(i, b)
            no, lab, note = cmap.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 三假品(上) ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>三假品(上) · 但名字假</h2>
    <span class="meta">一经一论 · 六目 + 二回合 · 约{chars(SEC_STARTS[0], SEC_ENDS[0])}千字</span></div>
    <p class="lead">【经】佛命须菩提教诸菩萨般若波罗蜜；须菩提言「不见是法名菩萨，云何教菩萨」？佛说：<b>般若波罗蜜、菩萨、菩萨字亦但有名字</b>——我名、身、五众、根尘、头、草木、过去诸佛、梦响影幻炎化，皆和合故有不生不灭，三假施设应当学。【论】<b>命说之辩二回合</b>（佛何以命须菩提／言无菩萨何以同之）；<b>火喻</b>名字与义；<b>三种波罗聂提</b>——法假·受假·名字假，先坏名字、次破受、破法，到诸法实相。</p>''')
    emit_range(SEC_STARTS[0], SEC_ENDS[0])
    H.append('</section>')

    # —— 贰 三假品(下) ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>三假品(下) · 不见与不著</h2>
    <span class="meta">一经一论 · 二目 + 二回合 · 约{chars(SEC_STARTS[1], SEC_ENDS[1])}千字</span></div>
    <p class="lead">【经】不见色名字常无常乐苦我无我；有为无为性中不见般若菩萨；佛连环反问「色是菩萨不」；诸法不见法性、法性不见诸法——一切心心数法不可得故不怖不畏。【论】释「不见与不著」：破着故不见，无碍智慧中增益六度入菩萨位；<b>怖畏之辩二回合</b>：已说不怖何以重问？何以还有第三问？——意及意识是怖畏根本。</p>''')
    emit_range(SEC_STARTS[1], SEC_ENDS[1])
    H.append('</section>')

    # —— 叁 劝学品(上) ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>劝学品(上) · 当学般若</h2>
    <span class="meta">一经一论 · 二目 + 一回合 · 约{chars(SEC_STARTS[2], SEC_ENDS[2])}千字</span></div>
    <p class="lead">【经】须菩提广劝：欲具足六波罗蜜、欲知色乃至识、欲断淫瞋痴一切结使、欲得四禅四无量诸三昧门、欲满一切众生愿——<b>当学般若波罗蜜</b>。【论】<b>重说之辩</b>：初品已说，何以重说？——初品劝行未说般若体，又破「空即断灭无所复作」之疑；<b>受为系缚主</b>：乐受生贪、苦受生瞋、舍受生痴。</p>''')
    emit_range(SEC_STARTS[2], SEC_ENDS[2])
    H.append('</section>')

    # —— 肆 劝学品(下) ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>劝学品(下) · 堕顶与法爱</h2>
    <span class="meta">一经一论 · 五目 + 五回合 · 约{chars(SEC_STARTS[3], SEC_ENDS[3])}千字</span></div>
    <p class="lead">【经】具足善根常不堕恶趣贫贱、不住声闻辟支佛地、<b>不堕菩萨顶</b>；舍利弗问：云何堕顶？——无方便入空无相无作三昧，是名堕顶；「生名爱法」，于空无相寂灭受念着，是<b>顺道法爱生</b>。【论】<b>堕顶之辩五回合</b>：何等善根／何以但问堕顶／顶先已说何以重说／一事何以名顶·位·不生／得顶不堕云何顶堕——法爱如药反成病，菩萨如熟瓶能盛水。</p>''')
    emit_range(SEC_STARTS[3], SEC_ENDS[3])
    H.append('</section>')

    # —— 伍 无生与心净 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>无生与心净</h2>
    <span class="meta">一经一论 · 七目 + 三回合 · 约{chars(SEC_STARTS[4], SEC_ENDS[4])}千字</span></div>
    <p class="lead">【经】舍利弗问云何无生——<b>内空不见外空，十八空各各互不见</b>；不念一切法；<b>心相常净</b>：与淫怒痴不合不离；「有无心相心不」之问答；舍利弗赞「汝真是佛子」；三乘皆当学般若。【论】<b>心净之辩三回合</b>：菩提心·无等等心·大心有何差别／舍利弗何以重问／三乘何以皆学——虚空客尘喻；菩提亦从虚诳法边生；从佛口生四第一。</p>''')
    emit_range(SEC_STARTS[4], SEC_ENDS[4])
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    CH_BY_SEC = [CHAIN[0:6], CHAIN[6:8], CHAIN[8:10], CHAIN[10:15], CHAIN[15:22]]
    for sid, stitle, chs in [('sec-1', '壹 三假品(上)·但名字假', CH_BY_SEC[0]),
                             ('sec-2', '贰 三假品(下)·不见与不著', CH_BY_SEC[1]),
                             ('sec-3', '叁 劝学品(上)·当学般若', CH_BY_SEC[2]),
                             ('sec-4', '肆 劝学品(下)·堕顶与法爱', CH_BY_SEC[3]),
                             ('sec-5', '伍 无生与心净', CH_BY_SEC[4])]:
        sec_links += f'<a class="ol-sec" href="#{sid}">{stitle}</a>'
        if chs:
            sec_links += chain_links(chs, off)
            off += len(chs)
    sec_links += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    H.append(FOOT_HTML.replace('OL_SECS', sec_links))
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷四十一·三假品）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 41  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷四十一</b>（三假品·劝学品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷四十以神通放光收束「往生品」，本卷转入<b>名相拆解场</b>：<b>三假品第七</b>说般若、菩萨、菩萨字「亦但有名字」——「但有名字谓为菩萨」是般若正说的起点；<b>劝学品第八</b>连举数十条「当学般若波罗蜜」广劝三乘，并引入「堕顶」与「法爱」这对菩萨修行最切身的警示。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：三假与三种波罗聂提</h3>
    <p>名假·受假·法假三重施设是本卷义理核心（第 6 目）：五众等法是「法假」，和合取相（众生·头骨·树）是「受假」，梁椽瓦边立「屋」名是「名字假」。<b>火喻</b>（说火不烧口、索火不得水）演示名字不在内、不在外、不在中间；修行路径即「先坏名字、次破受、破法，到诸法实相」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替五次，卷中换题一次（劝学品第八）。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章命说之辩＋火喻（15 分钟）→ ② 精读第 6 目三种波罗聂提——本卷义理核心（15 分钟）→ ③ 贰章怖畏之辩与「色是菩萨不」连环问答（15 分钟）→ ④ 肆章堕顶之辩——法爱与顶堕（15 分钟）→ ⑤ 伍章心相常净与菩提亦虚诳（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">三假：名·受·法，层层拆</div><div class="sub">先坏名字，次破受，破法到实相</div><div class="tap">点击展开</div></div>
    <div class="back">五众等法是「法波罗聂提」（法假）；五众和合名众生、诸骨和合名头、根茎枝叶和合名树，是「受波罗聂提」（受假）；梁椽瓦边更立「屋」名，是「名字波罗聂提」（名假）。修行即反向拆解：先坏名字假到受假，破受假到法假，破法假入诸法实相——实相即「诸法及名字空」的般若。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">但有名字，不在三处</div><div class="sub">说火不烧口，索火不得水</div><div class="tap">点击展开</div></div>
    <div class="back">名字若在义中，说「火」应烧口；若在义外，闻火名不应生火想；若在两中间，则无依止处、不可知——故知名字不在内、不在外、不在中间，但有假名。般若、菩萨、菩萨字亦如是：和合故有，不生不灭，但以世间名字故说。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">法爱与堕顶</div><div class="sub">药反成病，生瓶不堪盛水</div><div class="tap">点击展开</div></div>
    <div class="back">无方便入空、无相、无作三昧，不堕二乘亦不入菩萨位，名「堕顶」；于空、寂灭「受念着」，是顺道法爱生——法爱在人天为妙，于无生忍为累，如必死之人药反成病。垂近应得而失名「堕」：上山既到顶不畏堕，未到之间倾危畏堕；顶增长坚固即菩萨位、即无生忍。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="名假施设、受假施设、法假施设（三种波罗聂提）。五众等法是法假；和合取相（众生·头骨·树）是受假；多名字边更立名字（梁椽瓦边立屋名）是名字假。修行反向拆解：先坏名字到受、破受到法、破法到诸法实相。"><b>问一</b>「三假」是哪三种？修行如何层层拆解？</div>
  <div class="qz" data-a="不矛盾：垂近应得而失者名为「堕」。得顶者智慧安隐不畏堕——如上山既到顶则不畏；未到之间倾危畏堕。顶增长坚固名为菩萨位、亦名无生法忍；无方便入三昧而生顺道法爱者，垂近而失，故名顶堕。"><b>问二</b>经说「得顶不堕」，又说「顶堕」——矛盾吗？</div>
  <div class="qz" data-a="心相常净：知此心与淫怒痴、诸结使、声闻辟支佛心不合不离，是名心相常净。如虚空常自清净，烟云尘雾假来覆蔽；心亦如是，烦恼如客来覆蔽故为不净，除去烦恼如本清净——此清净非汝所作，不应自高，毕竟空故。"><b>问三</b>「心相常净」是什么意思？为何清净了还不应自高？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四十二</b>　释集散品第九之上：须菩提问「菩萨欲成就众生、当于何住、应学般若」——佛答「色即是散，无集无散」？集与散均假名，散法中无集无散；幻人无作品相续展开，般若的「不可得」语言游戏正式开场。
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
<div class="credits">生成自 split/41.md 双语对勘版与 split/41.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷四十一（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d41-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d41-trans')}catch(e){}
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
  var segs=[].slice.call(document.querySelectorAll('.seg[id^="ch-"],.qcard[id^="ch-"]'));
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
<title>大智度论 · 卷四十一 · 对话流剧场</title>
<style>
/* ============ 大智度论·纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第四十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">释三假品第七·劝学品第八 — 但名字假 — 三种波罗聂提 — 不见与不著 — 当学般若 — 堕顶与法爱 — 心相常净</div>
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
