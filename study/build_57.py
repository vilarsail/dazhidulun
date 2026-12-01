#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷五十七 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复标记查找（卷 23 先例）、SEC_STARTS 单调断言（卷 37 先例）、
 qcard/经声部链号轨（卷 27/33/44 先例）、jing_first 变体（卷 50 先例）、
 段尾「◎」剥除（卷 31/34/50 先例，本卷实际无◎，机制保留）；
 译文对位前将「问说/答说/回答说/回答道/回答/问曰/答曰」归一为「问：/答：」
 ——本卷译文多用「回答说：」式措辞，不归一则问答对位失败（卷 50 先例）。）

用法（在项目根目录运行）：
    python3 study/build_57.py split/57.md split/57.notes.md study/57.html

数据：
    split/57.md        原文＋白话逐段对照
    split/57.notes.md  ①—㊾ 术语注释（本卷实际 49 条）
输出：
    study/57.html      单文件自包含教学页（一卷一页）

卷五十七结构（通读 split/57.md 后手工标注；卷中实含两品——释宝塔
校量品第三十二＋释述诚品第三十三，卷中换题一次；四组【经】/【论】交替）：
    章壹   宝塔校量品·经——受持般若的威神护持：两阵诵般若刀箭不伤；
           毒蛊火水不能伤（大明咒）；但书写供养亦蒙诸天守护；菩提树喻
    章贰   宝塔校量品·论释——刀兵之辩两回合（现见死于刀兵之难·业有
           必受不必受；不受不读但书写之难·意与读诵同）；福慧二事具足
    章叁   宝塔校量品·经——全卷大问：帝释问书持供般若与起塔供舍利
           何者福多；佛反问「佛一切种智从何道学」；万法从般若生清单；
           阎浮提几所人信三宝；佛眼观离般若方便力多堕二乘
    章肆   宝塔校量品·论释——校量之辩（何以舍利校量·对机设问；智人
           少故如盲不识金宝）；信解之辩三回合（不坏信无疑决了差别·
           渡水喻；须陀洹亦学般若·三乘共有）
    章伍   宝塔校量品·经论——七宝塔从一由旬递进至满三千大千世界，
           皆不如书持般若；塔为实为假之问与塔史（吉梨姞王·德主转轮王）；
           舍利是无记法，行般若即时得果
    章陆   述诚品·经论——般若在世则三宝不灭、一切善法现于世；深井
           绠短之喻（体性常住不灭，「在世」指经卷可修习者）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · CHAIN 35 单元：壹贰章经论各 5 目；叁章经 7 目（校量主线逐段立目）；
    肆章论 10 目；伍章经论合 3 目（塔史并入塔实假问答单元）；
    陆章述诚品经论 5 目；
  · 四组嵌套攻防立 ROUND_GROUPS（刀兵之辩 2·校量之辩 2·信解之辩 3·
    在世之辩 2，共 9 回合）；
  · 他宗问难三处：现见诵般若死于刀兵（现实之难）、不受不读但书写云何
    得福（实用之难）、般若不生不灭何以言在世（体相之难）；其余问答
    （何以舍利校量、阎浮提何以不供、不坏信无疑决了、须陀洹亦学般若）
    为论主设问，以问卡承担发问；
  · STORIES 一则：塔喻史实（迦叶佛后吉梨姞王起塔高五十里、德主转轮王
    一日起五百塔高五百由旬）——论释中引出的叙事段，立缘声部。
"""
import re, os, html, sys

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用，卷 6/62 先例）
    SRC = os.path.join(_BASE, 'split', '57.md')
    NOTES = os.path.join(_BASE, 'split', '57.notes.md')
    OUT = os.path.join(_BASE, 'study', '57.html')

# ---------------- 1. 解析正文块 ----------------
PUNCT_TURN = '。？！；：”'   # 问曰：/答曰： 之前出现这些字符，才算对话轮换标记

def norm_trans(t):
    """译文对位前归一：本卷（及诸卷）译文措辞不一，统一为 问：/答：
    （卷 50 先例；仅改译文措辞，不动原文）。"""
    return (t.replace('回答道：', '答：').replace('回答说：', '答：')
             .replace('回答：', '答：').replace('答说：', '答：')
             .replace('问说：', '问：').replace('问曰：', '问：')
             .replace('答曰：', '答：'))

def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段。
    只在对话轮换处切——问曰：/答曰： 须居段首，或紧邻句末标点；
    「尔时，世尊以偈答曰：」式的行文标记不切（否则碎块+译文重复）。"""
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
    # 段尾「◎」（分段工具残留）统一剥除（卷 31/34/50 先例；本卷无◎，机制保留）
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
    # 译文措辞归一（须在悬挂标记搬移之前，否则「答：」对不上位）
    for m2 in merged:
        m2['trans'] = norm_trans(m2['trans'])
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
# 链条 35 单元：（标签, 锚点, 领读）——壹章经 5 + 贰章论 5 + 叁章经 7 +
# 肆章论 10 + 伍章经论 3 + 陆章述诚品 5
CHAIN = [
    # —— 壹 宝塔校量品·经：威神护持 ——
    ('经·两阵诵般若刀箭不伤', '尔时佛告释提桓因',
     '两阵战时诵般若，入阵不失命、刀箭不伤——长夜行六度，自除亦除他三毒刀箭。'),
    ('经·毒蛊火水不能伤', '“复次，憍尸迦！是善男子',
     '毒药蛊道火坑深水刀杀皆不能伤——般若是大明咒；学咒者不得我、不得诸法，以不可得故不恼自他。'),
    ('经·大明咒与三世诸佛', '“学是大明咒故',
     '三世诸佛皆学此大明咒得阿耨菩提；得已观一切众生心，随意说法。'),
    ('经·但书写亦蒙守护', '“复次，憍尸迦！般若波罗蜜',
     '不受不读、但书写供养，人非人亦不能得便——诸天皆来供养礼拜，今世即得此功德。'),
    ('经·菩提树喻', '“譬如若人、若畜生来入',
     '菩提树下三世诸佛成道处，威德所被众恶不入——况般若是诸佛之母，尽心供养岂无功德。'),
    # —— 贰 宝塔校量品·论释：刀兵之辩 ——
    ('业有必受不必受', '问曰：现有受持、读诵',
     '答：业有必受、不必受二种——《法句》为必受报者说，此为不必受报者说。'),
    ('释·福慧二事具足', '复次，善男子、善女人，若远离',
     '远离恶法调伏其心，广集福德（五度）与智慧（般若）二事故，不中失命。'),
    ('外道咒术况般若', '复次，如外道神仙咒术力故',
     '外道咒术入水不溺入火不热，况般若是十方诸佛所因成就的咒术。'),
    ('但书写云何得福', '问曰：如上所说，是事可信',
     '答：先闻师说深入爱乐，不识文字雇人书写尽心供养——意与读诵者同，故亦得功德。'),
    ('菩提树威德喻', '“人不能得便”者',
     '诸天守护难信，故佛以菩提树为喻：树尚有威德，况诸佛母般若所在之处。'),
    # —— 叁 宝塔校量品·经：舍利校量大问 ——
    ('大问·供般若与供舍利孰福多', '释提桓因白佛言：“世尊！若善',
     '帝释问：书持供般若与涅槃后起塔供舍利，何者福多？佛反问：佛一切种智从何道学？——从般若中得，身是智所依处。'),
    ('经·供般若即供一切种智', '“复次，憍尸迦！善男子、善女',
     '供养般若即为供养一切种智——以万法皆从般若生。'),
    ('经·万法从般若生', '“以是故，憍尸迦！若有善男子',
     '五度十八空、成就众生净佛世界、三乘圣果乃至诸佛——皆从般若生，故供般若福多。'),
    ('经·阎浮提何以不供般若', '尔时，释提桓因白佛言：“世尊',
     '阎浮提人不知供养般若之利？佛反问：几所人信三宝不坏、无疑、决了？'),
    ('经·几所人得圣道', '“憍尸迦！于汝意云何？阎浮提几',
     '得三十七品乃至发菩提心者几何？——帝释自答：少所人。'),
    ('经·佛印证·少所人行菩萨道', '佛告释提桓因：“如是！如是',
     '佛印证：少所人发心，发心中少所人行菩萨道——前世不闻三宝名乃至一切种智名故。'),
    ('经·佛眼观离般若堕二乘', '“憍尸迦！我以佛眼见东方',
     '东方无量众生发心，离般若方便力，若一若二住不退转，多堕二乘——故应受持书写、依止般若。'),
    # —— 肆 宝塔校量品·论释：校量问答 ——
    ('论·何以舍利校量', '问曰：佛已种种赞般若功德',
     '答：信根多者喜供养舍利，慧根多者好读诵——对机设问。'),
    ('论·反问与不定答', '“华香、璎珞”等义，如先说',
     '「于汝意云何」是四答中之反问答：随人心异，佛不定答，故反问令帝释自说。'),
    ('论·五度从般若生', '“从般若波罗蜜中生五波罗蜜”',
     '无方便智布施回向不名檀波罗蜜；十八空即智慧，性同故以智慧为主——言从般若生。'),
    ('论·空与戒施相成', '行般若波罗蜜，得诸法实相',
     '若一切法空则无罪无福、何用施戒？——得实相不堕二边，用中道通达布施持戒，果报故有三乘。'),
    ('论·盲者不识金宝', '问曰：阎浮提人多贪利福德',
     '答：智人少故不知供般若无咎——譬如金宝，盲者不识。'),
    ('论·不坏信无疑决了', '问曰：不坏信、无疑、决了',
     '答：或言无差，庄严种种说以开悟人心；或言以无疑知不坏、以决了知无疑。'),
    ('论·无疑与决了', '问曰：无疑、决了有何异',
     '答：渡水喻——初入是无疑，出彼岸是决了；见谛道不坏信、修道无疑、无学道决了。'),
    ('论·三事果报与帝释能知', '是三事，得何果报',
     '有为果无为果分别；帝释报生他心通、入观众生心三昧故知诸道少——佛眼所见为证。'),
    ('论·法华密迹义同般若', '“诸余善法入般若波罗蜜”者',
     '《法华经》《密迹经》等，十二部经中义同般若者，虽不名般若经，其义即同。'),
    ('论·须陀洹亦学般若', '问曰：云何须陀洹亦学般若',
     '答：六度三十七品乃至一切种智非独菩萨法，三乘共有，各随分学。'),
    # —— 伍 宝塔校量品·经论：七宝塔递进校量 ——
    ('经·七宝塔递进不如供般若', '“憍尸迦！若有善男子、善女人，佛般涅槃后',
     '塔从一由旬递进至满三千大千世界、一一众生各起——皆不如书持供养般若；供般若即供三世佛。'),
    ('论·塔为譬喻', '释曰：般若波罗蜜，若闻',
     '般若功德欲更说，以现事为证：人见土塔高大即谓塔主福德极大，况七宝塔满三千大千世界。'),
    ('论·塔实与假·塔史', '问曰：是塔为实、为假',
     '答：为分别福德多小，不应问虚实——迦叶佛后吉梨姞王塔高五十里、德主转轮王一日起五百塔，史有先例。'),
    ('论·舍利是无记法', '舍利是无记法',
     '般若摄一切善法，出生佛尚应供养，况出生三乘人天乐；舍利无记法后乃与果，行般若即时得果。'),
    # —— 陆 述诚品·经论：般若在世三宝不灭 ——
    ('经·五眼三乘皆从般若生', '尔时，佛告释提桓因：“如是',
     '佛印可：一切智种智、五眼、三乘——皆从般若生，故供般若过供七宝塔百千万倍。'),
    ('经·般若在世三宝不灭', '“以是故，憍尸迦！善男子、善女人书是般若',
     '般若在世则三宝不灭、一切善法现于世——世间便有圣种、诸天、佛道转法轮。'),
    ('论·佛印可帝释', '释曰：上帝释答佛',
     '帝释非一切智人，所说或错——故佛印可「如是！如是」。'),
    ('论·深井绠短喻', '问曰：若般若波罗蜜相',
     '答：般若体性有佛无佛常住不灭；「在世」指经卷可修习者——深井绠短，非井失也。'),
    ('论·三宝摄义·方便门', '问曰：若说三宝，尽摄一切',
     '答：诸法诸道皆广解三宝中义；十善四禅等是道方便门，故别说。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('刀兵之辩', [
        ('问曰：现有受持、读诵', '现见诵般若死于刀兵？',
         '答：业有必受、不必受二种——《法句》为必受者说，此为不必受者说。'),
        ('问曰：如上所说，是事可信', '不受不读，但书写云何得福？',
         '答：先闻师说深入爱乐，雇人书写尽心供养——意与读诵者同。'),
    ], '释提桓因白佛言：“世尊！若善'),
    ('校量之辩', [
        ('问曰：佛已种种赞般若功德', '何以以舍利校量般若？',
         '答：信根多者喜供养舍利，慧根多者好读诵——对机设问。'),
        ('问曰：阎浮提人多贪利福德', '世人贪利，何以不供般若？',
         '答：智人少故，不知供般若无咎——譬如金宝，盲者不识。'),
    ], '问曰：不坏信、无疑、决了'),
    ('信解之辩', [
        ('问曰：不坏信、无疑、决了', '三事有何差别？',
         '答：或言无差；或言以无疑知不坏、以决了知无疑。'),
        ('问曰：无疑、决了有何异', '无疑与决了何异？',
         '答：渡水喻——初入是无疑，出彼岸是决了；见谛·修道·无学道分判。'),
        ('问曰：云何须陀洹亦学般若', '初果何以亦学般若？',
         '答：六度三十七品乃至一切种智三乘共有，各随分学。'),
    ], '大智度论释述诚品第三十三'),
    ('在世之辩', [
        ('问曰：若般若波罗蜜相', '不生不灭，何以言在世？',
         '答：体性常住；「在世」指经卷可修习者——深井绠短，非井失也。'),
        ('问曰：若说三宝，尽摄一切', '三宝已摄一切，何须别说？',
         '答：诸法诸道皆广解三宝中义；十善四禅是道方便门，故别说。'),
    ], '大智度论卷第五十七'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：现有受持、读诵',     # 现实之难：现见死于刀兵
    '问曰：如上所说，是事可信', # 实用之难：不受不读云何得福
    '问曰：若般若波罗蜜相',     # 体相之难：不生不灭何以言在世
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('有人言：有实、有假', '能起七宝塔满三千大千世界'),   # 塔喻史实（吉梨姞王·德主转轮王）
]
CUES = ()   # 本卷无对话引文声部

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
    （问卡若是某链条单元，补链号锚点与进度轨——卷 27/33 先例）"""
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

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 49 条

    # ---- 卷内定位（四组【经】/【论】交替＋卷中换题） ----
    i_title = find(blocks, '大智度论释宝塔校量品第三十二')     # 块0 卷首标题
    i_author = find(blocks, '圣者龙树造')
    i_lun1   = find(blocks, '【论】')
    i_jing2  = find_from(blocks, '【经】', i_lun1 + 1)
    i_lun2   = find_from(blocks, '【论】', i_jing2 + 1)
    i_jing3  = find_from(blocks, '【经】', i_lun2 + 1)
    i_pin2   = find(blocks, '大智度论释述诚品第三十三')        # 品题（卷中换题）
    i_lun3   = find_from(blocks, '【论】', i_pin2 + 1)
    i_volend = find(blocks, '大智度论卷第五十七')

    SEC_STARTS = [i_lun1, i_jing2, i_lun2, i_jing3, i_pin2, i_lun3]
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

    caption_set = {i_title, i_author, i_pin2}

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
        jing_next = False   # 上一块是否为【经】标记（持续到【论】复位，卷 32/46/50 先例）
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
                jing_next = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            if jing_next and not (o.startswith('圣者龙树') or o.startswith('后秦龟兹国')):
                no, lab, note = chain_map.get(i, (None, None, ''))
                H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if i in caption_set or o.startswith('圣者龙树') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第五十七 终 ——</div>')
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

    # —— 壹 宝塔校量品·经：威神护持 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>宝塔校量品 · 经——威神护持</h2>
    <span class="meta">五目 · 约{chars(0, i_lun1)}千字</span></div>
    <p class="lead">【经】佛告帝释：受持般若者两阵战时诵之，刀箭不伤；毒蛊火水不能害——般若是大明咒；不受不读但书写供养，人非人亦不能得便，如菩提树下三世诸佛成道处。四重护持，下章论释逐一受难。</p>''')
    emit_range(0, i_lun1 - 1)
    H.append('</section>')

    # —— 贰 宝塔校量品·论释：刀兵之辩 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>论释 · 刀兵之辩</h2>
    <span class="meta">五目 · 两回合 · 约{chars(i_lun1, i_jing2)}千字</span></div>
    <p class="lead">【论】现见诵般若者死于刀兵，佛语岂虚？——业有必受、不必受二种：重罪不可免，轻罪可救，如大逆重罪与轻罪当死之别。不受不读但书写供养，云何得福？——先闻师说深入爱乐，意与读诵者同。</p>''')
    emit_range(i_lun1, i_jing2 - 1)
    H.append('</section>')

    # —— 叁 宝塔校量品·经：舍利校量大问 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>宝塔校量品 · 经——舍利校量大问</h2>
    <span class="meta">七目 · 约{chars(i_jing2, i_lun2)}千字</span></div>
    <p class="lead">【经】全卷大问登场：书持供养般若，与涅槃后起塔供舍利，何者福多？佛反问「佛一切种智从何道学」——从般若中得，故身是智所依处、供智则福多；万法从般若生；帝释问阎浮提人何以不供，佛眼观离般若方便力者多堕二乘。</p>
    <div class="bigq"><span class="bq-tag">问</span><p>书写般若波罗蜜以花香伎乐供养，与佛般涅槃后供养舍利、起塔供养——是二何者得福多？</p>
    <p class="trans">帝释之问贯穿全卷：供般若与供舍利、起塔，两种供养哪一种福报更多？佛以反问作答：佛的一切种智从哪条道修学而来？——从般若波罗蜜中得，故供养般若即是供养一切种智。</p></div>''')
    emit_range(i_jing2, i_lun2 - 1)
    H.append('</section>')

    # —— 肆 宝塔校量品·论释：校量问答 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>论释 · 校量与信解之辩</h2>
    <span class="meta">十目 · 五回合 · 约{chars(i_lun2, i_jing3)}千字</span></div>
    <p class="lead">【论】何以以舍利校量？——信根多者喜供舍利，慧根多者好读诵，对机设问。世人贪利何以不供般若？——智人少，如金宝盲者不识。「不坏信、无疑、决了」三义连环两问，以渡水喻分判；末答须陀洹亦学般若——三乘共有，各随分学。</p>''')
    emit_range(i_lun2, i_jing3 - 1)
    H.append('</section>')

    # —— 伍 宝塔校量品·经论：七宝塔递进 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>宝塔校量品 · 经论——七宝塔递进校量</h2>
    <span class="meta">三目 · 约{chars(i_jing3, i_pin2)}千字</span></div>
    <p class="lead">【经】七宝塔从高一由旬、满阎浮提、满四天下、满小千世界，递进至满三千大千世界、一一众生各起塔——皆不如书持供养般若。【论】塔为实为假？不应问虚实——吉梨姞王塔、德主转轮王五百塔史有先例；舍利是无记法，行般若即时得果。</p>''')
    emit_range(i_jing3, i_pin2 - 1)
    H.append('</section>')

    # —— 陆 述诚品·经论：般若在世三宝不灭 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>述诚品 · 经论——般若在世，三宝不灭</h2>
    <span class="meta">五目 · 两回合 · 约{chars(i_pin2, len(blocks))}千字</span></div>
    <p class="lead">【经】换题述诚品：五眼三乘皆从般若生；般若在世则三宝不灭、一切善法现于世。【论】般若不生不灭如虚空，何以言「在世」？——体性常住，「在世」指经卷可修习者：深井绠短，非井失也。</p>''')
    emit_range(i_pin2, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(offs):
        return ''.join(f'<a class="ol-ch" href="#ch-{n}">{n}　{CHAIN[n-1][0]}</a>'
                       for n in offs)
    CH_SEC = [(1, range(1, 6)), (2, range(6, 11)), (3, range(11, 18)),
              (4, range(18, 28)), (5, range(28, 31)), (6, range(31, 37))]
    ol = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, num, title in [('sec-1', '壹', '宝塔校量品·经：威神护持'), ('sec-2', '贰', '论释·刀兵之辩'),
                            ('sec-3', '叁', '经：舍利校量大问'), ('sec-4', '肆', '论释·校量与信解之辩'),
                            ('sec-5', '伍', '经论：七宝塔递进校量'), ('sec-6', '陆', '述诚品·般若在世三宝不灭')]:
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
HERE = 57  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十七</b>（宝塔校量品·述诚品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这是一部什么书？</h3>
    <p>《大智度论》是<b>龙树</b>（约二三世纪）为《摩诃般若波罗蜜经》（大品般若经，90 品）所写的<b>注释</b>，后秦时由<b>鸠摩罗什</b>在长安逍遥园译出。梵本十万偈，罗什「三分除二」译为一百卷——本页为卷五十七，释「宝塔校量品」并「述诚品」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题，标注为「问」；少数是代外人发出的<b>问难</b>（如「现见诵般若者死于刀兵」），标注为「问·难」。<b>答曰</b>是论主的回答。<span class="fu-demo">校量</span>是本卷的骨架：从一座塔递进到满三千大千世界之塔，步步与般若校量。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-jing"></i>经 · 经文</span>
      <span><i class="sw sw-verse"></i>偈 · 诗体颂文</span><span><i class="sw sw-story"></i>缘 · 故事叙事</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替四组。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（45–70 分钟）</h3>
    <p>① 壹贰章读威神护持与刀兵之辩（10 分钟）→ ② 叁章精读<b>舍利校量大问</b>——全卷核心（15 分钟）→ ③ 肆章选读信解之辩渡水喻（10 分钟）→ ④ 伍章看七宝塔七级递进（5 分钟）→ ⑤ 陆章深井之喻＋读毕自测（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">万法从般若生</div><div class="sub">五度·十八空·三乘·诸佛——皆般若生</div><div class="tap">点击展开</div></div>
    <div class="back">无方便智布施回向，不名檀波罗蜜；十八空即智慧，性同故以智慧为主。供般若即供一切种智，故七宝塔从一由旬递进至满三千大千世界，皆不如书持供养般若。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">供养在心，不取相则福大</div><div class="sub">取人相福田虽大功德薄</div><div class="tap">点击展开</div></div>
    <div class="back">供养佛时若取人相，人毕竟不可得，福田虽大而功德薄少；供养般若则如所闻——不取人相、不取法相，用是心供养故福德大。般若是诸佛母、诸佛师，胜供十方佛非不敬佛。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">深井绠短，非井失也</div><div class="sub">般若体性常住·「在世」指经卷</div><div class="tap">点击展开</div></div>
    <div class="back">般若不生不灭如虚空，何以言「般若在世三宝不灭」？——在世指经卷可修习读诵者，是因中说果。井深绠短便言失井，井实不失；行者不能书写修习故言灭。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="佛反问：佛得一切种智及相好身，从何道学得？——从般若波罗蜜中学得；不以是身名为佛，得一切种智故名为佛。身是一切种智所依处，故供般若福多。"><b>问一</b>供般若与供舍利何者福多？佛如何作答？</div>
  <div class="qz" data-a="业有必受、不必受二种：必应受报者《法句》说业缘难逃；不必受报者，读诵般若得济度——如重罪不可免、轻罪用力势财物可救。"><b>问二</b>现见诵般若者死于刀兵，如何会通？</div>
  <div class="qz" data-a="三义或说无差别（庄严种种说）；或说：渡水喻——初入水是无疑，出彼岸是决了；见谛道不坏信、修道无疑、无学道决了。"><b>问三</b>「不坏信、无疑、决了」三义有何差别？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十八</b>　劝受持品：诸天劝帝释受持般若——退阿修罗、救五死相；梵志品外道求短而遥绕佛；阿难称誉品问「何以独称誉般若」——般若于五度为尊导。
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
<div class="credits">生成自 split/57.md 双语对勘版与 split/57.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十七</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d57-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d57-trans')}catch(e){}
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
<title>大智度论 · 卷五十七 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第五十七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">宝塔校量品——供般若与供舍利孰福多 · 刀兵不伤之辩 — 述诚品——般若在世三宝不灭</div>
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
