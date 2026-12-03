#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷四十五 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复标记查找；本卷【经】后有连续多个经文块，jing_next 持续到
 【论】分隔条才复位；经文卡补链号锚点（build_44 先例的最小引擎扩展）。）

用法（在项目根目录运行）：
    python3 study/build_45.py split/45.md split/45.notes.md study/45.html

数据：
    split/45.md        原文＋白话逐段对照
    split/45.notes.md  ①—㊳ 术语注释（本卷实际 39 条）
输出：
    study/45.html      单文件自包含教学页（一卷一页）

卷四十五结构（通读 split/45.md 后手工标注；释摩诃萨品第十三＋释断见品第十
四＋释大庄严品第十五，四组【经】/【论】交替）：
    章壹   摩诃萨品——毕定众上首；大心不可坏如金刚（十愿）；大快心·不
           动心·利益安乐心；欲法喜法乐法；住空住三昧；八人之辩·不动心
           之辩；金刚心相十念
    章贰   断见品上——舍利弗说「为断诸见故说法」；目连举带缘起（缘）；
           舍利弗何言我亦乐说
    章叁   断见品下——须菩提说无等等心；舍利弗难「凡夫心亦无漏不系」；
           无等等心之辩；心毕竟空故不着
    章肆   大庄严品——富楼那说不齐限众生；一波罗蜜生诸波罗蜜；庄严之辩
           六回合（何以问富楼那·声闻何以不名·云何大庄严·檀生六·檀为
           初门·一波生六何以大）；资粮器仗喻·大军庄严喻
    章伍   发趣大乘——四禅四无量摄六度；发趣之辩四回合（禅为首·但说四
           无量·五神通何以不说·一切种修）；信行法行·非智非不智·偈收

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 真问难语气标「问难」六处：八人难、不动心难、舍利弗乐说难、何以问富
    楼那难、檀生六难、禅为首难；其余「云何／何以」为论主设问；
  · 目连举带（问曰缘起＋缝衣掷带＋地动问佛）为全卷唯一叙事段，标「缘」；
  · 经中舍利弗与须菩提的往复（无等等心之辩）亦切回合；无序跋，PREF_LEADS 留空。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT_PATH = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '45.md')
    NOTES = os.path.join(BASE, 'split', '45.notes.md')
    OUT_PATH = os.path.join(BASE, 'study', '45.html')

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

# ---------------- 2. 语义标注层 ◆ 卷四十五（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊳）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：摩诃萨品（15 目，含二辩）——
CHAIN1 = [
    ('经问：何以故名摩诃萨', '尔时，须菩提白佛言',
     '问「何以故名摩诃萨」——佛答：于毕定众中为上首，是故名摩诃萨。'),
    ('毕定众：性地人乃至阿鞞跋致', '须菩提白佛言：“世尊！何等为毕',
     '毕定众＝性地人、八人、四果、辟支佛、初发心乃至阿鞞跋致——菩萨于中生大心作上首。'),
    ('大心不可坏如金刚：十愿', '须菩提白佛言：“世尊！何等是菩',
     '大誓庄严·舍一切·等心·三乘度生而实无人得灭度·解不生相·纯萨婆若心行六度——住是心为上首。'),
    ('代众生受苦，后自成佛', '“须菩提！菩萨摩诃萨应生如是心',
     '代十方三恶道众生受苦至入涅槃，众生尽度后方自集功德成佛——是名大心如金刚。'),
    ('大快心：不起三毒二乘心', '“复次，须菩提！菩萨摩诃萨生大',
     '从初发意至菩提，不生染瞋痴恼、不生二乘心——住是心亦不念有是心。'),
    ('不动心：常念一切种智', '“复次，须菩提！菩萨摩诃萨应生',
     '常念一切种智心，亦不念有是心——是名不动心。'),
    ('利益安乐心：救济不舍', '“复次，须菩提！菩萨摩诃萨于一',
     '救济一切众生、不舍一切众生，亦不念有是心。'),
    ('欲法喜法乐法', '“复次，须菩提！菩萨摩诃萨应当',
     '法＝不破诸法实相；信忍受是欲喜，常修行是乐——皆用无所得故。'),
    ('住空·住诸法·住金刚三昧', '“复次，须菩提！菩萨摩诃萨行般',
     '住内空乃至无法有法空、住四念处乃至十八不共法、住如金刚三昧乃至离着虚空不染三昧——以此因缘名摩诃萨。'),
    ('论·释摩诃萨：大·萨埵', '释曰：须菩提已从佛闻',
     '摩诃＝大，萨埵＝心／众生；众生三分（正定·邪定·不定），于正定中当最大。'),
    ('难：十五心何以名八人', '问曰：是十五心中',
     '见谛道多用见忍，智随于忍，忍功大故；住八忍中故名八人。'),
    ('初发意菩萨二释', '“初发意菩萨”者，有人言',
     '一说得无生法忍随菩提相发心是真发意；一说凡夫闻佛功德发大悲心，如转轮王太子初胎已贵。'),
    ('金刚心：结使不能动', '是菩萨欲为一切圣人主',
     '金刚山不为风摇——瞋骂割截心不变异，乞头目髓脑尽能与之，是名金刚心。'),
    ('金刚心相十念', '复次，佛自说“金刚心相”',
     '无量世誓庄严·舍内外·等心·三乘度·度已无其功而不悔·知不生相·回向萨婆若·一相无量相门皆通达。'),
    ('大快心·安乐心·乐法收束', '“大快心”者，虽有牢固心',
     '牢固未是大快（马有力未快）；等心是佛道本，常行慈悲无瞋，观缘和无自性无痴——结归「何况小者」。'),
]

# —— 章贰链：断见品上·舍利弗断诸见（5 目）——
CHAIN2 = [
    ('经·舍利弗说：为断诸见故说法', '尔时，慧命舍利弗白佛言',
     '我见众生见乃至转法轮见——为断如是诸见故而为说法，是名摩诃萨。'),
    ('经·须菩提问：何以色见是妄见', '须菩提语舍利弗言：“何因缘故色',
     '答：无方便故于色生见，用有所得故；以方便力断诸见而说法，用无所得故。'),
    ('缘·目连举带：命舍利弗', '问曰：佛将五百大阿罗汉',
     '佛欲说本业因缘而舍利弗不在；目连摩衣即成、举带不动、入深定地大震动——神通有阶梯。'),
    ('难：舍利弗何言我亦乐说', '如舍利弗智慧与佛悬殊',
     '非显智慧高心——舍利弗逐佛转法轮广益众生，多人信乐其语，故佛说已次说。'),
    ('三种见习着入骨髓', '舍利弗言：“我见及知者',
     '我见·诸见·法见三种，无始世界来习着入骨髓——须菩提问、舍利弗答「观色求定相生色见」。'),
]

# —— 章叁链：断见品下·无等等心（3 目，含一辩）——
CHAIN3 = [
    ('经·须菩提说：无等等心', '尔时，须菩提白佛言：“世尊！我',
     '阿耨菩提心无等等、不共二乘——一切智心无漏不系，于中亦不着。'),
    ('辩·凡夫心亦无漏不系？', '舍利弗语须菩提：“如须菩提说一',
     '舍利弗步步进逼：凡夫心、色、十八不共法皆性空无漏不系——须菩提一一然可：以无所得故名摩诃萨。'),
    ('论·释不着：心毕竟空', '释曰：须菩提说摩诃萨',
     '是心毕竟空，无有心相非心相，诸相毕竟清净故无声闻心乃至佛心——不着是心亦为尊贵。'),
]

# —— 章肆链：大庄严品（9 目，含庄严之辩六回合）——
CHAIN4 = [
    ('经·富楼那说：大庄严·发趣·乘', '尔时，富楼那弥多罗尼子白佛言',
     '第三位说法者接棒：是菩萨大庄严、发趣大乘、乘于大乘——以是故名摩诃萨。'),
    ('经·不齐限众生，普为一切', '舍利弗语富楼那言：“云何名菩萨',
     '不为尔所人、不齐限若干——普为一切众生，自具足六度亦令一切众生行。'),
    ('经·檀一波罗蜜中生五', '“复次，舍利弗！菩萨摩诃萨行檀',
     '布施时共一切众生回向萨婆若＝檀；不向二乘＝尸罗；信忍欲＝羼提；勤修不息＝毗梨耶；摄心＝禅。'),
    ('经·五度各摄五·观法如幻', '“复次，舍利弗！菩萨摩诃萨行尸',
     '尸罗羼提毗梨耶禅般若各各摄五——观诸法如幻、不得施者物者受者，是般若大庄严。'),
    ('论·法师第一欲说', '释曰：富楼那闻上二大弟子',
     '富楼那说法第一，佛已印可二弟子，故次欲说摩诃萨义。'),
    ('难：舍利弗何以问富楼那', '问曰：须菩提说般若波罗蜜主',
     '二人是婆罗门俱以母字为名——舍利弗智中大、富楼那说法中大，等故共论；又有《七车譬喻》亲厚因缘。'),
    ('大庄严喻：资粮器仗', '所说“摩诃萨”义者',
     '远行重资粮、破贼备器仗——无量劫集福德智慧，破魔入烦恼贼故以六度自庄严。'),
    ('云何大庄严：共与回向', '问曰：云何名“大庄严”',
     '福德共一切众生、回向菩提，不求人王天王乃至涅槃乐——持此果报尽为度众生。'),
    ('辩·檀生六·檀为初门', '问曰：何以但檀波罗蜜中说生六',
     '一波罗蜜各各生六亦无咎（初小后大）；诸佛说法檀为初门——摄众生法无过于檀，大军都集庄严方能破敌。'),
]

# —— 章伍链：发趣大乘（7 目，含发趣之辩四回合）——
CHAIN5 = [
    ('经·问：云何发趣大乘', '慧命舍利弗问富楼那弥多罗尼子',
     '从四禅四无量心入：禅无量心共众生回向萨婆若，不随禅生——是禅波罗蜜发趣大乘。'),
    ('经·四无量心摄六度', '“复次，菩萨摩诃萨行慈心',
     '慈安乐·悲救济·喜度生·舍令得漏尽；不向二乘、不随禅生——但行清净行。'),
    ('经·一切种修·三世三界智', '“复次，舍利弗！菩萨摩诃萨发趣',
     '一切种修四念处乃至十八不共法；十八空智、不定不乱智、非常非无常智——不行三世三界亦非不知。'),
    ('难：禅波罗蜜何以为首', '问曰：六波罗蜜中，若逆说',
     '发大庄严无众生能坏——无禅定心未离欲易坏；行禅入慈无量，刀不能伤水火不害；鸟无两翼不能飞。'),
    ('难：但说四无量·五神通何不说', '问曰：四禅中有种种功德',
     '四无量取众生相缘众生，有慈悲能利益；五神通先已说、大悲是根本——六度和合方名发趣大乘。'),
    ('难：云何一切种修', '问曰：云何一切种修四念处',
     '信行性观无常苦、法行性观空无我——菩萨度众生故一切门皆修皆学。'),
    ('十八空·非智非不智·偈收', '复次，发大乘者，以十八空',
     '以十八空破十八种法亦舍其智；非智者空故、非不智者入般若故——「行者舍诸法，亦不依止慧」决定智偈收卷。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('八人之辩', [
        ('问曰：是十五心中', '十五心何以名「八人」？',
         '答：见谛道多用见忍、智随于忍，住八忍中故名八人。'),
    ], '“须陀洹、斯陀含'),
    ('不动心之辩', [
        ('问曰：若心牢固如金刚', '牢固即不动，何复说不动心？',
         '答：牢固犹有增减（如树可摇）；动有外缘内缘二种——常忆念一切智故不动。'),
    ], '复次，菩萨应种种因缘利益众生'),
    ('无等等心之辩', [
        ('舍利弗语须菩提：“如须菩提说一', '凡夫心亦无漏不系？',
         '舍利弗步步进逼：凡夫、色、四念处乃至十八不共法皆性空无漏不系——须菩提然可，归于无所得。'),
    ], '释曰：须菩提说摩诃萨'),
    ('庄严之辩', [
        ('问曰：须菩提说般若波罗蜜主', '舍利弗何以问富楼那？',
         '答：二人俱婆罗门俱大——智慧大与说法大等故共论，《七车譬喻》已为亲厚。'),
        ('舍利弗问富楼那：“声闻、辟支佛', '二乘亦趣道，何以不名大？',
         '答：有量有限自为度身；菩萨不分别不齐限，令一切众生尽入大乘作佛。'),
        ('问曰：云何名“大庄严”', '云何名大庄严？',
         '答：为度众生为菩提故行六度——福德共一切众生、回向萨婆若，连涅槃乐亦不求。'),
        ('问曰：何以但檀波罗蜜中说生六', '檀生六、余但生五？',
         '答：各各生六亦无咎——初小后大，诸法皆然。'),
        ('问曰：佛何以故说檀为初门', '檀何以为初门？',
         '答：摄众生法无过于檀——怨家得施成中人，三十二相皆从布施得。'),
        ('问曰：富楼那何以故说“一波罗蜜中', '一波生六何以即大庄严？',
         '答：各各别行势少，如兵未集无战力——六度一时庄严如大军都集，能破烦恼魔贼。'),
    ], '“十方诸佛称名赞叹”'),
    ('发趣之辩', [
        ('问曰：六波罗蜜中，若逆说', '禅波罗蜜何以为首？',
         '答：无禅定余度易坏，行禅入慈无量无能坏——鸟无两翼不能飞。'),
        ('问曰：四禅中有种种功德', '何以但说四无量心？',
         '答：四无量取众生相缘众生，有慈悲能利益；八背舍九次第无如是利。'),
        ('问曰：菩萨住五神通', '五神通广利众生，何不说？',
         '答：大悲是菩萨根本；五神通先已说——未说故今说四无量心。'),
        ('问曰：云何一切种修四念处', '云何一切种修？',
         '答：信行性观无常苦、法行性观空无我——度众生故一切门皆修皆学。'),
    ], '复次，发大乘者，以十八空'),
]

# 问难（非论主设问）锚点：本卷真「疑难」语气六处标「问难」
NANnan = {
    '问曰：是十五心中', '问曰：若心牢固如金刚',
    '如舍利弗智慧与佛悬殊', '问曰：须菩提说般若波罗蜜主',
    '问曰：何以但檀波罗蜜中说生六', '问曰：六波罗蜜中，若逆说',
}

# 目连举带：问曰缘起＋缝衣掷带＋地动问佛——全卷唯一叙事段
STORIES = [
    ('问曰：佛将五百大阿罗汉', '时，憍陈如问佛'),
]
CUES = ()

# 本卷无序跋，留空
PREF_LEADS = {}

# ---------------- 3. 定位（与模板一致，另加 find_from 处理重复标记） ----------------
def find(blocks, anchor):
    for i, b in enumerate(blocks):
        o = b['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit('锚点未找到: ' + anchor)

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找"""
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
    （问卡若是某链条单元（节开篇之问），补链号锚点与进度轨，保证侧栏可定位）"""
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
    链条单元须有 #ch-N 锚点供侧栏定位，故经文卡补链号锚点与进度轨
    （最小引擎扩展，build_44 先例）。"""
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
    assert len(TERMS) >= 39, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 39 条（①—㊳）

    # ---- 卷内定位（四组【经】/【论】，三品题） ----
    i_title = find(blocks, '大智度论释摩诃萨')                # 块0 卷首标题
    i_pin2  = find(blocks, '大智度论释断见')                  # 块38 断见品品题
    i_pin3  = find(blocks, '大智度论释大庄严')                # 块62 大庄严品品题
    J, st = [], 0
    for _ in range(4):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_s2 = i_pin2                                             # 贰章自品题起
    i_s3 = J[2]                                               # 叁章＝无等等心经论组（【经】#3）
    i_s5 = J[3]                                               # 伍章＝发趣大乘经论组（【经】#4）
    i_volend = find(blocks, '大智度论卷第四十五')

    SEC_STARTS = [i_s2, i_s3, i_pin3, i_s5, i_volend]
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'大节边界非单调: {a} >= {b2}'   # fail fast（build_37 先例）

    chain_map, n = {}, 0
    for lab, anc, lead in ALL_CHAINS:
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
            assert en > s, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s, en, gname, lab, lead, k + 1))

    # 小问卡：非回合的节开篇之问 + 每个以「问曰」起头的回合首块
    qcard_set = set()
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    caption_set = {i_title, i_pin2, i_pin3}

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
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
                no, lab, note = chain_map.get(i, (None, None, ''))
                if len(o) <= 60 and i not in story_set:
                    H.append(lemma_card_html(b, (no, lab) if no else None))
                else:
                    H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第四十五 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b, chain_map.get(i)))
                continue
            v = voice_of(i, b)
            no, lab, note = chain_map.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 摩诃萨品 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>摩诃萨品 · 毕定众上首与四种心</h2>
    <span class="meta">十五目 · 二辩 · 约{chars(0, i_s2)}千字</span></div>
    <p class="lead">【经】何以故名摩诃萨？——于<b>毕定众</b>中为上首；生<b>大心不可坏如金刚</b>（大誓庄严十愿）、大快心、不动心、利益安乐心，欲法喜法乐法，住空住三昧。【论】众生三分，正定中当最大；<b>八人之辩</b>·<b>不动心之辩</b>；<b>金刚心相十念</b>——中心不悔不没，以不可得空故。</p>''')
    emit_range(0, i_s2 - 1)
    H.append('</section>')

    # —— 贰 断见品上 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>断见品上 · 为断诸见故说法</h2>
    <span class="meta">五目 · 约{chars(i_s2, i_s3)}千字</span></div>
    <p class="lead">【经】舍利弗接棒：「我见众生见乃至转法轮见——<b>为断如是诸见故而为说法</b>」。【论】<b>目连举带</b>缘起（摩衣即成·举带不动·地大震动）；舍利弗何言「我亦乐说」；三种见无始习着入骨髓。</p>''')
    emit_range(i_s2, i_s3 - 1)
    H.append('</section>')

    # —— 叁 断见品下 · 无等等心 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>断见品下 · 无等等心之辩</h2>
    <span class="meta">三目 · 一辩 · 约{chars(i_s3, i_pin3)}千字</span></div>
    <p class="lead">【经】须菩提说阿耨菩提心<b>无等等、不共二乘</b>；舍利弗步步进逼：凡夫心、色、十八不共法皆性空无漏不系——须菩提一一然可。【论】是心毕竟空，不着是心亦为尊贵——以一切法<b>无所得</b>故。</p>''')
    emit_range(i_s3, i_pin3 - 1)
    H.append('</section>')

    # —— 肆 大庄严品 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>大庄严品 · 不齐限众生</h2>
    <span class="meta">九目 · 一辩六回合 · 约{chars(i_pin3, i_s5)}千字</span></div>
    <p class="lead">【经】富楼那说：不为尔所人、不齐限若干——<b>普为一切众生</b>；一波罗蜜生诸波罗蜜。【论】<b>庄严之辩</b>六回合；资粮器仗喻·大军庄严喻；<b>檀为初门</b>——摄众生法无过于檀。</p>''')
    emit_range(i_pin3, i_s5 - 1)
    H.append('</section>')

    # —— 伍 发趣大乘 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>发趣大乘 · 禅为首发趣</h2>
    <span class="meta">七目 · 一辩四回合 · 约{chars(i_s5, i_volend + 1)}千字</span></div>
    <p class="lead">【经】舍利弗问云何发趣大乘——四禅四无量心摄六度，一切种修，三世三界智不行亦非不知。【论】<b>发趣之辩</b>四回合（禅为首·但说四无量·五神通·一切种修）；<b>非智非不智</b>，「行者舍诸法，亦不依止慧」偈收卷。</p>''')
    emit_range(i_s5, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 摩诃萨品', CHAIN1),
                             ('sec-2', '贰 断见品上', CHAIN2),
                             ('sec-3', '叁 无等等心之辩', CHAIN3),
                             ('sec-4', '肆 大庄严品', CHAIN4),
                             ('sec-5', '伍 发趣大乘', CHAIN5)]:
        sec_links += f'<a class="ol-sec" href="#{sid}">{stitle}</a>'
        if chs:
            sec_links += chain_links(chs, off)
            off += len(chs)
    sec_links += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    H.append(FOOT_HTML.replace('OL_SECS', sec_links))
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦'),
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷四十五）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 45  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷四十五</b>（摩诃萨品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>般若正说「逐品释」地带：本卷三品连讲<b>摩诃萨</b>——摩诃萨品（毕定众上首与四种心）、断见品（舍利弗说断诸见）、大庄严品（不齐限众生·发趣大乘）。上卷问「幻人学般若」，本卷问「谁配称大菩萨」。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：三弟子接棒说「大」</h3>
    <p>须菩提说<b>无等等心</b>（不着是心）、舍利弗说<b>断诸见</b>（目连举带衬托其深定）、富楼那说<b>大庄严</b>（不齐限众生）——一人一义互相策应，读时留意「<b>不念有是心</b>」如何为每一义收尾。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替四组；目连举带是全卷唯一叙事段，标「缘」声部。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章精读十愿与四种心（25 分钟）→ ② 贰章读目连举带（10 分钟）→ ③ 叁章攻防三连问（15 分钟）→ ④ 肆章庄严之辩与大军喻（20 分钟）→ ⑤ 伍章发趣之辩与收卷偈（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">金刚心，以无所得故</div><div class="sub">大心不可坏 · 亦不念有是心</div><div class="tap">点击展开</div></div>
    <div class="back">金刚心＝结使不能动、代众生受苦不悔不缩；但生大心而生憍慢则罪过凡夫——「是法用无所得故」为每种心收尾。大不在力猛，在不着：如马有力未为大快，等心无偏才是佛道之本。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无等等心，凡夫亦空</div><div class="sub">舍利弗的连环追问</div><div class="tap">点击展开</div></div>
    <div class="back">一切智心无漏不系固可贵；但凡夫心、色、十八不共法皆性空无漏不系——菩萨不自高。是心毕竟空，无有心相非心相；不念有是心、亦不着是心，以一切法无所得故名摩诃萨。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">大庄严＝不齐限</div><div class="sub">一波罗蜜生诸波罗蜜</div><div class="tap">点击展开</div></div>
    <div class="back">二乘有量有限自为度身；菩萨不分别不齐限，令一切众生尽入大乘。一波罗蜜各各别行势少——如兵未集无战力；六度一时庄严如大军都集，能破烦恼魔贼。檀为初门：摄众生法无过于檀。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="众生三分：正定必入涅槃、邪定必入恶道、不定。菩萨于毕定众（性地人乃至阿鞞跋致）中生大心不可坏如金刚而为上首——于正定众生中当最大，故名摩诃萨。"><b>问一</b>「摩诃萨」之名从何而来？</div>
  <div class="qz" data-a="目连摩舍利弗缝衣即成，举其腰带则入深定举之不动、地大震动——舍利弗所入定目连不识其名，佛所入定舍利弗不识其名。神通有阶梯，衬托断诸见之深。"><b>问二</b>「目连举带」故事说了什么？</div>
  <div class="qz" data-a="声闻辟支佛有量有限、自为度身；菩萨不分别不齐限，普为一切众生，自具足六度亦令众生行——一波罗蜜生诸波罗蜜，如大军都集庄严方能破敌。"><b>问三</b>富楼那说「大庄严」，大在哪里？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四十六</b>　「乘乘品」：云何「乘于大乘」？——乘六度而三事不可得，「菩萨但有名字」，神通游戏从一佛国至一佛国。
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
<div class="credits">生成自 split/45.md 双语对勘版与 split/45.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷四十五（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d45-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d45-trans')}catch(e){}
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
  var segs=[].slice.call(document.querySelectorAll('.seg[id^="ch-"],.qcard[id^="ch-"],.lemma-card[id^="ch-"]'));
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
<title>大智度论 · 卷四十五 · 对话流剧场</title>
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
  background:var(--card);padding:20px 24px;margin:22px 8px;text-align:center;position:relative}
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
  <h1>大智度论<span class="vol">卷第四十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">摩诃萨品·毕定众上首 — 断见品·无等等心之辩 — 大庄严品 — 发趣大乘</div>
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
