#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷五十一 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复标记查找（卷 23 先例）；本卷【经】后连续多个经文块，
 jing_next 持续到【论】分隔条才复位（卷 32/46 先例），但仅【经】后首块
 且 ≤60 字者出经文卡，其余一律经声部；经文卡补链号锚点（卷 44 先例）；
 节界锚点 SEC_STARTS 单调断言 fail fast（卷 37 先例）；
 段首/段尾「◎」（分段工具残留）统一剥除（卷 31/34 先例）。）

用法（在项目根目录运行）：
    python3 study/build_51.py split/51.md split/51.notes.md study/51.html

数据：
    split/51.md        原文＋白话逐段对照
    split/51.notes.md  ①—㊽ 术语注释（本卷实际 48 条）
输出：
    study/51.html      单文件自包含教学页（一卷一页）

卷五十一结构（通读 split/51.md 后手工标注；释胜出品第二十二＋释含受品
第二十三，卷中换题一次；五组【经】/【论】交替。全卷以须菩提赞叹的四事
为纲——胜出一切世间、与虚空等（含受众生）、无来无去无住、三世等）：
    章壹   胜出（经1–19＋论20–38）——须菩提赞「胜出一切世间」，佛印定
           摩诃衍体（六度·陀罗尼三昧门·十八空·道品）；遍历「若实有、
           非无法者不能胜出」：三界、五众、入处、法性、六度、十八空、
           三乘圣众、诸佛相好音声法轮；论：三人度恶道喻（三乘方便异）、
           虚空含受喻、无为法云何言无、龙王之难
    章贰   与虚空等·含受（经40–49＋论51–55＋经56–68＋论69–90）——
           「摩诃衍与虚空等」种种非相；「受无量众生」众生无所有故虚空
           无所有故摩诃衍无所有；虚空之辩七回合（广大无边·心心数法·
           先问意不然·受相·常相·何以为喻·实无云何受）；释阿僧祇无量
    章叁   无来无去无住（经92–98＋论100–114）——色乃至有为无为，法、
           如、性、相五门遍历「无所从来亦无所去亦无所住」；去时之辩三
           回合（来去可见难·身动是去难·有何咎难——「去者不去，不去者
           亦不去」，中论「去去者」公案之论释形态）
    章肆   三世等（经116–129＋论131–142）——三世空、等等空、空中空亦
           不可得；过去未来现在菩萨皆衍中学得一切种智；论：等相待不等，
           不等毕竟无故等亦无；舍非因缘与不具足因缘，说具足因缘六度

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · CHAIN 32 单元：壹章经文 3＋论释 9；贰章经论 9；叁章经论 3；肆章经论 8；
    首单元锚点取「“世尊！摩诃衍」（段首「慧命②」紧邻角标，6 字锚点
    无法落在角标之前，故取角标后首个术语前 7 字，用 find 的 o[:60] 包含
    匹配定位）；
  · 两组嵌套攻防立 ROUND_GROUPS：虚空之辩 7 回合（70–86）、去时之辩
    3 回合（101–110）；胜出品与含受品前段的孤立问答（何以更说·无为法
    云何言无·三十二相已后·独说三善道·龙王之难·有为色法云何等空·
    无所有便足）不立回合，保持 v-q/v-a 声部；
  · 他宗问难十七处（NANnan 见代码注）：凡质问佛行、前后相违、引经相
    违、现量相违者皆标「问·难」；「何以故三世等中檀不可得」为论主
    设问，不标；
  · 三人度恶道为论中譬喻非叙事（卷 43/46 先例），STORIES 留空；本卷
    无序跋，PREF_LEADS 留空。
"""
import re, os, html, sys

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用，卷 6/62 先例）
    SRC = os.path.join(_BASE, 'split', '51.md')
    NOTES = os.path.join(_BASE, 'split', '51.notes.md')
    OUT = os.path.join(_BASE, 'study', '51.html')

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
    lines = [l.replace('◎', '') for l in open(SRC, encoding='utf-8').read().split('\n')]
    # 本卷卷首与卷中段带「◎」（分段工具残留），统一剥除（卷 31/34 先例）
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
# 链条 32 单元：（标签, 锚点, 领读）——壹章 12（经3＋论9）＋贰章 9＋叁章 3＋肆章 8
CHAIN = [
    # —— 壹 胜出·经 ——
    ('赞·胜出一切世间', '“世尊！摩诃衍',
     '须菩提赞摩诃衍四事之一：胜出一切世间及天人阿修罗——摧破而后胜出。'),
    ('佛印定·摩诃衍体', '佛告须菩提：“如是',
     '佛印定摩诃衍体：六波罗蜜、陀罗尼三昧门、十八空、四念处乃至十八不共法。'),
    ('胜出之理·若实有则不胜', '“如须菩提所言',
     '遍历公式：三界、五众、入处、法性、六度、圣众、佛相——「若实有、非无法者，不能胜出」。'),
    # —— 壹 胜出·论 ——
    ('三人度恶道喻', '譬如三人度恶道',
     '夜逃独脱（阿罗汉）·以钱求免（辟支佛）·大王将大军全济（菩萨）——俱免生死，方便道异。'),
    ('虚空含受喻', '譬如虚空含受一切国土',
     '虚空含受一切国土而不尽；摩诃衍含受三世诸佛弟子亦不满——破三时故三世等。'),
    ('何以更说摩诃衍', '问曰：佛应赞须菩提所叹',
     '问：佛何以不答「善哉」而更说？答：前说摩诃衍义远，今略说相而后广述。'),
    ('三界虚诳故能胜出', '如须菩提所说摩诃衍',
     '三界如幻如梦，虚妄因缘而有；摩诃衍与三界相违故能摧破——若力等则不能胜。'),
    ('无为法云何言无', '问曰：有为法',
     '问：如、法性、实际是无为实法，云何言无？答：无为空故；有为实相即无为法。'),
    ('别相说胜出', '复次，上总相说摩诃衍',
     '别相四胜：身相胜众生、光明胜诸天、音声胜天乐、法轮胜轮王——利益深故。'),
    ('涅槃无咎', '复次，若众生实有者',
     '众生实有则度入涅槃过于杀生；以颠倒见我故说涅槃——无众生可灭，故无咎。'),
    ('何以独说三善道', '问曰：“一切世间”者',
     '问：一切世间何以独说胜出天人阿修罗？答：尚破三善道，何况恶道。'),
    ('龙王之难', '问曰：《龙王经》中说',
     '问：《龙王经》说龙得菩萨道，何以是恶道？答：龙得道者少；或大菩萨所变化。'),
    # —— 贰 与虚空等·含受 ——
    ('经·与虚空等种种非相', '佛告须菩提：“汝所言',
     '佛印定「与空等」：无方无色、非长非短、非过现未、非垢非净、非常非断——双遣一切。'),
    ('有为色法云何等空', '问曰：虚空应尔',
     '问：摩诃衍是有为色法，云何等虚空？答：出世间六度与如法性实际和合故似虚空。'),
    ('无所有便足', '问曰：如虚空，言',
     '问：言「无所有」便足，何以又说无种种相？答：为初发心菩萨着内外相故。'),
    ('经·含受众生无所有', '“须菩提！如汝所言',
     '受生的秘密：众生无所有→虚空无所有→摩诃衍无所有——以无所有故能受无量众生。'),
    ('广大无边之难', '问曰：何以不说',
     '问：何不说「广大无边故能受」？答：现见无所有而万物在其中——无所有故能受。'),
    ('心心数法不受', '问曰：心心数法',
     '问：心无形质何以不受？答：心是觉知相非受相，邪见不受正见——虚空一切皆受。'),
    ('虚空之辩·先问意不然', '问曰：我先问意不然',
     '再难：应说「无量无边故能受」？答：虚空无自相，待色相说——无自相则无虚空。'),
    ('释阿僧祇无量', '“阿僧祇”者',
     '释名：「阿」言无、「僧祇」言数；量名总相、边名别相——诸法空故无数无量。'),
    ('含受总结', '是摩诃衍能含受一切',
     '含受众生与法，二事相因；先总相说一切法空，后一一别说——实际若无，何况余法。'),
    # —— 叁 无来无去无住 ——
    ('经·不见来去处住', '“须菩提！汝所言：‘是摩诃衍不见来处',
     '佛印定第三赞：一切诸法不动相故，无来处、无去处、无住处。'),
    ('论·一切法亦无来去', '者言：佛谓：“须菩提',
     '佛反问：何以只赞摩诃衍？一切法亦无来去住——实相不动故。'),
    ('论·释色五法', '何者是？所谓色',
     '色、色法、色如、色性、色相五门：如水沫不牢但诳人眼；见烟知火，由相知性。'),
    # —— 肆 三世等 ——
    ('经·三世等空', '“须菩提！汝所言：‘是摩诃衍，前际不可得',
     '佛印定第四赞：前际后际中际不可得；三世空、摩诃衍空、菩萨空——空非一非异。'),
    ('经·等不等相不可得', '“是衍中，等、不等相',
     '衍中平等与不平等相俱不可得：常无常、乐苦、我无我、三界度三界皆不可得。'),
    ('经·三世中不可得', '“须菩提！过去色',
     '空中空亦不可得，何况空中三世色受想行识——三世求檀波罗蜜亦不可得。'),
    ('经·住般若学三世等', '“如是，须菩提',
     '收束：住般若中学三世等相，具足一切种智；三世诸佛皆此衍中学。'),
    ('论·等等者空', '三世等，等者空',
     '三世相空、空义如先说；菩萨如是解，不以无始为疲、不以无边为难。'),
    ('论·等相待不等', '是摩诃衍中等相不可得',
     '不等相待故有等；不等毕竟无故等亦无——得三世等三昧，破是不等相。'),
    ('檀不可得问答', '问曰：何以故三世',
     '问：三世及等中檀波罗蜜何以不可得？答：等中无三世，等等中等相亦不可得。'),
    ('论·具足因缘', '今佛舍非因缘',
     '舍非因缘（自然得）与不具足因缘（时节·福德），说具足因缘——六波罗蜜成佛道。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('虚空之辩', [
        ('问曰：何以不说', '广大无边故能受？',
         '答：现见虚空无所有而万物在其中——无所有故能受。'),
        ('问曰：心心数法', '心无形质何以不受？',
         '答：心是觉知相非受相，且邪见不受正见；虚空一切皆受。'),
        ('问曰：我先问意不然', '无量无边故能受？',
         '答：虚空无自相，待色相说虚空——无自相则无虚空，况无量无边。'),
        ('问曰：汝言受相', '受相即是虚空？',
         '答：受相即无色相，色不到处名虚空；未有色时应有虚空——是作法非常。'),
        ('问曰：若常有虚空', '相在虚空何处住？',
         '答：先无相后相无所住，先有相则相无所相——断诸语言，寂灭如无余涅槃。'),
        ('问曰：若一切法如是', '何以复以虚空为喻？',
         '答：众生于诸法生着而不于虚空生着——以粗现事破微细事。'),
        ('问曰：若实无虚空', '无虚空云何能受？',
         '答：佛说：摩诃衍无→阿僧祇无→无量无→无边无→一切法无——以无故能受。'),
    ], '答曰：以是故，佛说'),
    ('去时之辩', [
        ('问曰：诸法现有来、去可见', '现量见来去？',
         '答：佛法中无我去者，来去相亦无；三世求去相不可得——已去未去去时俱无去。'),
        ('问曰：有身动处是名为“去”', '身动即是去？',
         '答：离去相去时不可得，离去时去相不可得——云何去时去。'),
        ('问曰：若尔，有何咎？', '二去过在何处？',
         '答：有二去则去者不去、不去者亦不去；离去不去亦无有去。'),
    ], '来者、住者亦如是'),
]

# 问难（非论主设问）锚点——凡质问佛行、前后相违、引经相违、现量相违者
NANnan = {
    '问曰：佛应赞须菩提所叹',     # 佛应赞善哉何以更说（佛行起难）
    '问曰：有为法',               # 无为实法云何言无（义理之难）
    '问曰：从三十二相已后',       # 何以不说胜出（经文取舍之难）
    '问曰：“一切世间”者',         # 何以独说三善道（经文之难）
    '问曰：《龙王经》中说',       # 引经相违之难
    '问曰：虚空应尔',             # 有为色法云何等空（义理之难）
    '问曰：如虚空，言',           # 无所有便足（经文之难）
    '问曰：何以不说',             # 广大无边故能受（立言取舍之难）
    '问曰：心心数法',             # 心无形质何以不受
    '问曰：我先问意不然',         # 明言问意被误解
    '问曰：汝言受相',             # 受相即是虚空
    '问曰：若常有虚空',           # 常虚空相现之难
    '问曰：若一切法如是',         # 何以复以虚空为喻
    '问曰：若实无虚空',           # 无虚空云何能受
    '问曰：诸法现有来、去可见',   # 现量相违之难
    '问曰：有身动处是名为“去”',   # 身动是去之难
    '问曰：若尔，有何咎？',       # 追问二去之咎
}
# 「问曰：何以故三世」（檀不可得）为论主设问，不标。

STORIES = []   # 三人度恶道等为论中譬喻非叙事（卷 43/46 先例）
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 48 条

    # ---- 卷内定位（五组【经】/【论】交替＋卷中换题） ----
    i_title  = find(blocks, '大智度论释胜出')                 # 块0 卷首标题（① 角标前截断）
    i_lun1   = find(blocks, '【论】')                          # 第一组【论】（胜出品论释起）
    i_pin2   = find(blocks, '大智度论释含受品第二十三')        # 块39 含受品品题
    J, st = [], 0
    for _ in range(5):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_s3, i_s4 = J[3], J[4]                                   # 叁章＝无来去住之经，肆章＝三世等之经
    i_volend = find(blocks, '大智度论卷第五十一')

    SEC_STARTS = [i_lun1, i_pin2, i_s3, i_s4, i_volend]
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
                H.append('<div class="caption">—— 大智度论卷第五十一 终 ——</div>')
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

    # —— 壹 胜出 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>胜出 · 摧破而后超胜</h2>
    <span class="meta">十二目 · 约{chars(0, i_lun1)}千字</span></div>
    <p class="lead">【经】须菩提赞摩诃衍「胜出一切世间及诸天、人、阿修罗」；佛印定摩诃衍体（六度、陀罗尼三昧门、十八空、道品），再以同一句式遍历三界、五众、入处、法性、六度、三乘圣众、佛相音声法轮——「若实有、非无法者，摩诃衍不能胜出」。【论】三人度恶道喻分判三乘方便；无为实法云何言无、龙王何属恶道诸问答。</p>
    <div class="bigq"><span class="bq-tag">赞</span><p>世尊！是摩诃衍胜出一切世间及诸天、人、阿修罗；与虚空等，受无量无边阿僧祇众生；不见来处、不见去处、不见住处；前际不可得，后际不可得，中际不可得，三世等是摩诃衍。</p>
    <p class="trans">须菩提以四事赞叹大乘：一、胜出一切世间；二、如虚空般含受无量众生；三、无来无去无住；四、三世平等。全卷经论即依这四赞展开——先「胜出」，次「与空等·含受」，次「无来去住」，末「三世等」。</p></div>''')
    emit_range(0, i_lun1 - 1)
    H.append('</section>')

    # —— 贰 与虚空等·含受 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>与虚空等 · 无所有故能受</h2>
    <span class="meta">九目 · 一辩七回合 · 约{chars(i_lun1, i_s3)}千字</span></div>
    <p class="lead">【经】「摩诃衍与虚空等」——无方无色、非过现未、非常非断，双遣一切；「受无量众生」——众生无所有故虚空无所有，虚空无所有故摩诃衍无所有。【论】虚空之辩七回合：广大无边·心心数法·先问意不然·受相·常相·何以为喻·实无云何受——虚空无自相、因色立名，毕竟寂灭如无余涅槃；末释阿僧祇、无量、无边三名。</p>''')
    emit_range(i_lun1, i_s3 - 1)
    H.append('</section>')

    # —— 叁 无来无去无住 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>无来无去无住 · 去时去之辩</h2>
    <span class="meta">三目 · 一辩三回合 · 约{chars(i_s3, i_s4)}千字</span></div>
    <p class="lead">【经】「是摩诃衍不见来处、不见去处、不见住处」——色乃至有为无为，法、如、性、相五门遍历：无所从来，亦无所去，亦无所住。【论】佛反问：何以只赞摩诃衍？一切法实相不动故。下接去时之辩三回合（《中论》「已去无有去」公案的论释形态）：来去可见难·身动是去难·有何咎难——去者不去，不去者亦不去。</p>''')
    emit_range(i_s3, i_s4 - 1)
    H.append('</section>')

    # —— 肆 三世等 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>三世等 · 前际后际中际不可得</h2>
    <span class="meta">八目 · 约{chars(i_s4, len(blocks))}千字</span></div>
    <p class="lead">【经】三世空、等等空、空中空亦不可得——何况三世中色受想行识、六度、凡夫三乘诸相！过去诸菩萨、未来诸菩萨、今十方菩萨，皆于此衍中学得一切种智。【论】不等相待故有等，不等毕竟无故等亦无；佛舍「非因缘」与「不具足因缘」二说，正说具足因缘——六波罗蜜，三世菩萨学是乘成佛。</p>''')
    emit_range(i_s4, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(offs):
        return ''.join(f'<a class="ol-ch" href="#ch-{n}">{n}　{CHAIN[n-1][0]}</a>'
                       for n in offs)
    CH_SEC = [(1, range(1, 13)), (2, range(13, 22)), (3, range(22, 25)), (4, range(25, 33))]
    ol = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, num, title in [('sec-1', '壹', '胜出·摧破而后超胜'), ('sec-2', '贰', '与虚空等·无所有故能受'),
                            ('sec-3', '叁', '无来无去无住'), ('sec-4', '肆', '三世等')]:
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
HERE = 51  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十一</b>（胜出品·含受品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这是一部什么书？</h3>
    <p>《大智度论》是<b>龙树</b>（约二三世纪）为《摩诃般若波罗蜜经》（大品般若经，90 品）所写的<b>注释</b>，后秦时由<b>鸠摩罗什</b>在长安逍遥园译出。梵本十万偈，罗什「三分除二」译为一百卷——本页为卷五十一，释「胜出品」并「含受品」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题，标注为「问」；少数是代外道、声闻发出的<b>问难</b>，标注为「问·难」。本卷两场大辩——<b>虚空之辩</b>七回合、<b>去时之辩</b>三回合——是全卷义理最密处。<span class="fu-demo">复次</span>表示「再补充一条理由」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-jing"></i>经 · 经文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替五组。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（45–75 分钟）</h3>
    <p>① 壹章先读<b>三人度恶道喻</b>再扫经文遍历（15 分钟）→ ② 贰章精读<b>虚空之辩</b>七回合（15 分钟）→ ③ 叁章<b>去时之辩</b>（10 分钟）→ ④ 肆章三世等扫读＋读毕自测。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">胜出的逻辑</div><div class="sub">不是力大，是对境本空</div><div class="tap">点击展开</div></div>
    <div class="back">「若三界定实、常不虚妄，摩诃衍不能摧破胜出——力等故。」大乘胜出世间，恰因世间无法非法；凡夫所谓实有，是虚妄忆想分别、和合名字等有。这为「胜出」二字卸掉了神秘色彩。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无所有故能受</div><div class="sub">虚空受一切物的真正理由</div><div class="tap">点击展开</div></div>
    <div class="back">不说「广大无边故能受」，而说「无所有故能受」：虚空无自相、待色立名；众生五蕴和合但有空名。摩诃衍含受三世诸佛弟子亦不满——以无所有故，受无量无边。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">等亦复空</div><div class="sub">三世等的三重遣</div><div class="tap">点击展开</div></div>
    <div class="back">三世空→三世等等亦空→空中空亦不可得。不平等相待平等相而有，不等毕竟无故等亦无——凡立一「等」，立即遣去，是般若双遣的惯技。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="夜逃独脱其身＝阿罗汉（厌老病死直趣涅槃）；以钱求免＝辟支佛（入实相深于声闻、少悲）；大王将大军摧破寇贼全济＝菩萨（大悲、破魔与外道、断烦恼习）。三人俱免生死，方便道各异。"><b>问一</b>「三人度恶道」喻如何分判三乘？</div>
  <div class="qz" data-a="虚空无自相，待色相说虚空：未有色时不应有虚空，因色故知有无色——虚空但有假名无定法，故不得言无量无边；毕竟断诸语言，寂灭如无余涅槃。"><b>问二</b>「虚空无自相」如何成立？</div>
  <div class="qz" data-a="离去相则去时不可得，离去时则去相不可得；若去时有去，应离去相别有去时，且一去成二去——故去者不去，不去者亦不去，离去不去亦无有去。"><b>问三</b>「去时有去」为何不成立？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十二</b>　会宗品：富楼那问「佛使须菩提为菩萨说般若，今乃说摩诃衍为？」——佛答三乘一切善法皆摄入般若波罗蜜，摩诃衍与般若无二无别；继之十无品，菩萨前际后际中际不可得。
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
<div class="credits">生成自 split/51.md 双语对勘版与 split/51.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十一</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d51-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d51-trans')}catch(e){}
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
<title>大智度论 · 卷五十一 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第五十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">胜出——摧破三界超胜一切 — 与虚空等·含受众生 — 无来去住 — 三世等</div>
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
