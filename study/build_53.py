#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷五十三（无生品）教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复【经】/【论】标记查找（卷 23 先例）；【经】后连续经文块时
 jing_next 持续到【论】复位、仅首块且 ≤60 字出经文卡（卷 50/52 先例）；
 链条问卡补链号轨（卷 27/44 先例）；节界锚点 SEC_STARTS 单调断言
 fail fast（卷 37 先例）；「回答道/回答/回答说」归一为「答：」对位
 （卷 50 先例）。）

用法（在项目根目录运行）：
    python3 study/build_53.py split/53.md split/53.notes.md study/53.html

数据：
    split/53.md        原文＋白话逐段对照
    split/53.notes.md  ①—㊵ 术语注释（本卷实际 40 条，模板 ≥40 断言不变）
输出：
    study/53.html      单文件自包含教学页（一卷一页）

卷五十三结构（通读 split/53.md 后手工标注；释无生品第二十六，
六组【经】/【论】交替）：
    章壹  三问总纲——舍利弗问「何等是菩萨？何等是般若波罗蜜？何等是
          观？」；须菩提答：菩萨＝发大心求菩提而未得、般若＝远离、
          观＝非常非无常双非；论：何以更问（大树一斫不可断、般若无量
          义、清凉池喻）、释菩萨（三种菩提）、释远离（阿罗蜜音义）
    章贰  无生·不二·无二法数——经三问三答：色不生是非色（无生）、
          色不二是非色（不二）、色入无二法数；论：除厕喻（色本自无生
          非智使无生）、义一而观门异、无生＝自相空·不二＝散空
    章叁  毕竟净之辩——须菩提白佛：见一切法无生毕竟净；舍利弗难「若
          一切法不生，何以得果修道成佛转法轮」；答「不欲令无生法有所
          得」；论：无生观二种（柔顺忍／无生忍）、毕竟净之难、五种菩
          提、难心苦心不能度众生（大悲＋无所得）、转法轮义
    章肆  得道之辩——经：舍利弗与须菩提七回合攻防（生法得道？无生法
          得道？无知无得？六道别异？不生法生？生生不生生？乐说语言
          亦不生）；论：二法摄一切法、世间名字故有知有得、第一实义无
          知无得、生如幻化
    章伍  说法第一·净菩萨道——舍利弗赞说法人中应最在上；诸法无所依；
          世间／出世间六度（檀之三种碍与三分清净）；论：无诤三昧巧说
          空、不谦不受好人相、净＝开道、远道（六度）近道（三十七品）
    章陆  般若力·大悲念·地动——般若能生能受一切善法（巴豆喻）；舍利
          弗难「一切众生皆当作菩萨」→汝欲难我成我义；三种悲；佛赞承
          佛意；六种震动因缘

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · CHAIN 40 单元：壹 5＋贰 5＋叁 9＋肆 6＋伍 9＋陆 8；经文块锚点须
    截在首个角标前（如「尔时，慧命舍利弗」截在②前、「何因缘故言‘是色
    入无二法数’」截在㉒前）；肆章经文 9 块整体立为「得道之辩」回合组，
    其内不再标链条单元，发问由回合标签承担；
  · 两组嵌套攻防立 ROUND_GROUPS：毕竟净之辩 2 回合（30–33：舍利弗之
    难·须菩提之答）、得道之辩 7 回合（51–59）；组止点取其后【论】分隔
    条（find_from「自某块起向后」查找），分隔条不落回合容器内；
  · 他宗问难九处（皆以虚线问难签标注）：上已问今何以更问（重复之难）、
    上品竟便应问（前后相违）、汝先自说今何以更问（重复之难）、菩萨未
    尽结云何毕竟净（现量之难）、何以不说辟支佛行（详略之难）、舍利弗
    何以更问生不生（行为之难）、五百罗汉各记第一何以更赞（相违之难）、
    净道何以故更问（重复之难）、菩萨道何以故更问（重复之难）；「云何
    是五种菩提」「谁能随顺」「何以说毕竟空念」为论主设问不标；
  · 本卷无论中叙事（除厕喻、老病依他力、巴豆喻皆为设喻），STORIES
    留空；无序跋，PREF_LEADS 留空；经文卡（≤60 字首块）本卷不出现，
    六组经文块皆长文走 v-jing 经声部。
"""
import re, os, html, sys

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用，卷 6/62 先例）
    SRC = os.path.join(_BASE, 'split', '53.md')
    NOTES = os.path.join(_BASE, 'split', '53.notes.md')
    OUT = os.path.join(_BASE, 'study', '53.html')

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
# 链条 40 单元：（标签, 锚点, 领读）——壹 5＋贰 5＋叁 9＋肆 6＋伍 9＋陆 8
CHAIN = [
    # —— 壹 三问总纲 ——
    ('经·三问总起', '尔时，慧命舍利弗',
     '问：何等是菩萨？何等是般若波罗蜜？何等是观？——答：发大心求菩提名菩萨，般若名远离，观是双非。'),
    ('论·何以更问', '问曰：所谓“菩萨义',
     '问：上文已问过，何以更问？—答：大树非一斫可断；般若无量义，后来者未闻，故重问。'),
    ('论·无量义·清凉池', '复次，是般若波罗蜜，有无量义',
     '般若如大海无量、如须弥严饰；佛不立经书不严饰言语，如清凉池各饱而去。'),
    ('论·释菩萨', '“菩萨”者。“菩提”有三种',
     '菩提有三：罗汉、辟支佛、佛菩提；萨埵名大心——发大心求无上菩提而未得，名菩提萨埵。'),
    ('论·释远离', '菩萨得如是智慧',
     '远离即空之别名；「阿罗蜜」秦言远离，与「波罗蜜」音近义会——般若能令人远离诸法。'),
    # —— 贰 无生·不二·无二法数 ——
    ('经·无生：不生是非色', '何因缘故，色不生，是非色',
     '问：何以「色不生」即「非色」？—答：色相空，色空中无色无生。'),
    ('经·不二：不二是非色', '汝何因缘故言‘色不二',
     '问：何以「色不二」即「非色」？—答：一切法不合不散、无色无形，一相所谓无相。'),
    ('经·无二法数', '何因缘故言‘是色入无二法数',
     '问：何以「色入无二法数」？—答：色不异无生，色即是无生——不落生与无生二数。'),
    ('论·除厕喻', '“何因缘故，色不生，为非色',
     '色性常自无生，非智使无生——如除厕作舍犹存不净想，知厕本幻化则无厕想。'),
    ('论·义一观门异', '问曰：汝先自说',
     '问：无生即无二，何以更问？—答：义虽一，所入观门异；无生＝自相空，不二＝散空。'),
    # —— 叁 毕竟净之辩 ——
    ('经·毕竟净之赞', '尔时，须菩提白佛言：“世尊',
     '须菩提白佛：见色无生毕竟净，乃至见佛、佛法无生毕竟净——凡夫、三乘、佛法皆无生。'),
    ('经·舍利弗之难', '舍利弗语须菩提：“如我闻',
     '难：若一切法不生，何得须陀洹乃至佛果？何以修道、受苦、成佛、转法轮？'),
    ('经·不欲令有所得', '须菩提语舍利弗：“我不欲令',
     '答：我不欲令无生法有所得——难心苦心不能利益无量众生，怜愍如父母子想方能度。'),
    ('论·无生观二种', '者言：无生观有二种',
     '一柔顺忍观（未毕竟净），一无生忍观（毕竟净）——渐习柔顺，乃得无生。'),
    ('论·毕竟净之难', '问曰：菩萨未尽结',
     '问：菩萨未尽结、未得佛道，云何言毕竟净？—答：坐道场时乃尽，无所妨故。'),
    ('论·五种菩提', '问曰：云何是五种菩提',
     '答：一柔顺忍、二无生忍及三种菩提；又发心、伏心、明、出到、无上五位菩提。'),
    ('论·何以不说辟支佛行', '问曰：声闻道广说断结义',
     '问：何以不说辟支佛行？—答：无复异道；菩萨但难行苦行为希有，能感物故说。'),
    ('论·大悲难行·转法轮', '复次，如舍利弗难意',
     '众生着乐菩萨何独受苦？—大慈大悲如父母子想，自然生爱；法不转故不名转，为破颠倒名转法轮。'),
    # —— 肆 得道之辩（经 9 块立回合组，不标链条） ——
    ('论·无生相云何证', '者言：尔时，舍利弗知须菩提',
     '难：无生相云何证？用生法证？用不生法证？—二法皆不受，俱有过故。'),
    ('论·二法摄一切法', '舍利弗作是念：“佛经说二法',
     '佛经二法摄一切法：有为无为；须菩提离二法，云何说得道？—故言有知有得。'),
    ('论·世俗与第一义', '须菩提恐违前语',
     '有知有得，不以二法：世间名字故有须陀洹乃至佛；第一实义中无知无得。'),
    ('论·生生不生生皆破', '若“生”生，生法已生',
     '生生则不应更生，不生生则未有故不应生，半生半不生亦不生——生如幻梦，应离不取相。'),
    ('论·世谛幻化', '舍利弗问：“何等法二俱不受',
     '以世谛故说毕竟不生：世谛虚诳可有生，生如幻化——不生因缘即不合不散。'),
    ('论·爱乐无生受赞', '舍利弗闻须菩提所说',
     '舍利弗言「汝实爱乐说无生法」；须菩提受问无愧——空相尚不受，何况余相。'),
    # —— 伍 说法第一·净菩萨道 ——
    ('经·说法人中最在上', '尔时，舍利弗语须菩提：“须菩提于说法人中',
     '舍利弗赞：说法人中应最在上，随所问皆能答——须菩提答：诸法无所依故。'),
    ('经·诸法无所依', '云何诸法无所依',
     '色性常空，不依内、不依外、不依两中间——乃至一切种智，性常空故无所依。'),
    ('经·净菩萨道', '云何行六波罗蜜时净菩萨道',
     '六度皆有世间、出世间：有所依名世间（不动不出），无所依名出世间（能动能出）。'),
    ('经·世间出世间檀', '云何世间檀波罗蜜？云何出',
     '世间檀着我他施三碍相；出世间檀三分清净——我不可得、不见受者、施物不可得。'),
    ('论·说法第一之由', '问曰：五百阿罗汉',
     '佛已各记第一，何以更赞？—富楼那利益众生第一，须菩提常行无诤、巧说一种空法门。'),
    ('论·不谦不受', '尔时，须菩提不谦不受',
     '好人相：不自赞毁、不赞毁他；实赞故不谦，断法爱故心不高——但答无所依止因缘。'),
    ('论·净道何以更问', '问曰：净色乃至净一切种智',
     '问：净即净菩萨道，何以更问？—答：此事深妙不可顿得，问新学初方便道；净＝开道。'),
    ('论·远道近道', '此中佛说：远道',
     '六波罗蜜杂故远，三十七品但有禅定智慧故近；从初发意至金刚三昧，皆是菩提道。'),
    # —— 陆 般若力·大悲念·地动 ——
    ('经·般若力', '尔时，舍利弗赞须菩提言：“善哉',
     '问：何等波罗蜜力？—答：般若波罗蜜力——能生一切诸善法，三世诸佛皆由之得菩提。'),
    ('经·大悲念之难', '舍利弗复问：“欲使菩萨摩诃萨',
     '难：常不离大悲念，则一切众生皆当作菩萨？—答：汝欲难我而成我义，众生无故念亦无。'),
    ('经·佛赞承佛意', '尔时，佛赞须菩提言',
     '佛证其说：如汝所说般若，皆是承佛意故——说品时世界六种震动、十二那由他天人得忍。'),
    ('论·般若力最胜', '者言：舍利弗作是念',
     '非佛力非须菩提力，是般若力——如和合下药巴豆最有力，破烦恼拔邪见般若最胜。'),
    ('论·谁能行般若', '问曰：种种赞此般若波罗蜜',
     '问：谁能随顺行般若？—答：无量世集福德利根者；常不离大悲及毕竟空念。'),
    ('论·难成我义', '尔时，舍利弗难须菩提',
     '毕竟空无相无分别，不应菩萨有而众生无！—毕竟空破烦恼示涅槃，大悲引之还入善法。'),
    ('论·三种悲', '问曰：此中念',
     '答：无所得空与毕竟空名异义一；悲有三种：众生缘、法缘、无缘——无缘悲从毕竟空生。'),
    ('论·地动因缘', '“说是品时，三千大千世界',
     '地动四缘：地神欢喜主生、福德感风动水、龙王出水欲听、佛神力欲导众益生信。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# （止点写 '【论】§N' 时，实际止点是该组首块之后第一个【论】分隔条，
#   分隔条不落回合容器内）
ROUND_GROUPS = [
    ('毕竟净之辩', [
        ('舍利弗语须菩提：“如我闻', '一切法不生，何以修道成佛？',
         '难：不应得须陀洹乃至辟支佛；无六道别异；菩萨何受苦、佛何转法轮？'),
        ('须菩提语舍利弗：“我不欲令', '不欲令无生法有所得',
         '答：我不欲令无生法中有六种圣人及六道别异——得无生法证故，差别于无生中都无所有。'),
    ], '【论】§叁'),
    ('得道之辩', [
        ('今欲令以生法得道', '以生法得道？',
         '难：生法虚诳已破；答：我不欲令以生法得道。'),
        ('今须菩提欲令以无生法得道', '以无生法得道？',
         '再难：无生未有法相，云何得证？—答：我亦不欲令以无生法得道。'),
        ('如须菩提所说，无知无得', '无知无得？',
         '答：有知有得，不以二法——世间名字故有知有得、有须陀洹乃至诸佛。'),
        ('若世间名字故有知有得', '六道别异亦名字耶？',
         '反征：六道别异亦世间名字故有？—答：如是如是！第一实义中无业无报。'),
        ('不生法生？生法生', '不生法生？生法生？',
         '答：二俱不欲——色乃至阿耨菩提皆不生法自性空。'),
        ('生生？不生生', '生生？不生生？',
         '答：非生生非不生生——生与不生不合不散，无色无形，一相无相。'),
        ('是乐说语言亦不生', '乐说语言亦不生？',
         '答：如是如是——色乃至一切种智不生，乐说及语言亦不生，是实清净。'),
    ], '【论】§肆'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：所谓“菩萨义',       # 上已问今何以更问（重复之难）
    '问曰：上品竟，便应问',     # 前后相违之难
    '问曰：汝先自说',           # 重复之难
    '问曰：菩萨未尽结',         # 现量之难
    '问曰：声闻道广说断结义',   # 详略之难
    '问曰：须菩提已种种因缘定说', # 行为之难
    '问曰：五百阿罗汉',         # 相违之难
    '问曰：净色乃至净一切种智', # 重复之难
    '问曰：菩萨道即是',         # 重复之难
}
# 「问曰：云何是五种菩提」「问曰：种种赞此般若波罗蜜（谁能行）」
# 「问曰：此中念（何以说毕竟空念）」为论主设问，不标。

STORIES = []   # 本卷无论中叙事，除厕喻·老病依他力·巴豆喻皆为设喻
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
    （问卡若是某链条单元，补链号锚点与进度轨——卷 27/33/44 先例）"""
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
    # 本卷注释实有 40 条（①—㊵），与模板 ≥40 断言一致
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位（六组【经】/【论】交替） ----
    i_title  = find(blocks, '大智度论释无生品')               # 块0 卷首标题
    i_volend = find(blocks, '大智度论卷第五十三')
    # 六个【经】/【论】分隔条（自后查找，卷 23 先例）
    J, st = [], 0
    for _ in range(6):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_s1, i_s2, i_s3, i_s4, i_s5, i_s6 = J
    L, st = [], 0
    for _ in range(6):
        k = find_from(blocks, '【论】', st)
        L.append(k); st = k + 1
    i_l1, i_l2, i_l3, i_l4, i_l5, i_l6 = L

    SEC_STARTS = [i_s1, i_s2, i_s3, i_s4, i_s5, i_s6, i_volend]
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'大节边界非单调: {a} >= {b2}'   # fail fast（build_37 先例）

    chain_idx = [find(blocks, a) for _, a, _ in CHAIN]
    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        # 组止点形如 '【论】§N'：实际止点是其首块之后第一个【论】分隔条
        gm = re.match(r'^【论】§(.+)$', gend)
        g0 = find(blocks, rounds[0][0])
        e = find_from(blocks, '【论】', g0 + 1) if gm else find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            assert en > s, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s, en, gname, lab, lead, k + 1))

    # 小问卡：回合内问曰起头块 ＋ 手工节开篇之问（论贰开篇，无链条）
    qcard_set = set()
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])
    qcard_set.add(find(blocks, '问曰：上品竟，便应问'))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    caption_set = {i_title}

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
            # （卷 50/52 先例）；但仅首块且 ≤60 字出经文卡，其余一律经声部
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
                H.append('<div class="caption">—— 大智度论卷第五十三 终 ——</div>')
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

    # —— 壹 三问总纲 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>三问总纲 · 菩萨·般若·观</h2>
    <span class="meta">五目 · 约{chars(0, i_s2)}千字</span></div>
    <p class="lead">【经】舍利弗三问：「何等是菩萨？何等是般若波罗蜜？何等是观？」须菩提答：为无上菩提发大心名菩萨；远离故名般若波罗蜜；观色非常非无常等双非而观。【论】大树非一斫可断故更问（清凉池喻）；菩提三种、萨埵名大心；「阿罗蜜」秦言远离，与「波罗蜜」音近义会。</p>
    <div class="bigq"><span class="bq-tag">问</span><p>菩萨摩诃萨行般若波罗蜜观诸法，何等是菩萨？何等是般若波罗蜜？何等是观？</p>
    <p class="trans">舍利弗之问是本品总纲：什么是菩萨？什么是般若波罗蜜？什么是观？——答曰：为无上菩提发大心故名菩萨；「远离」故名般若波罗蜜（远离即空之别名）；观色「非常非无常、非乐非苦、非我非无我」等双非，是名观。</p></div>''')
    emit_range(0, i_s2 - 1)
    H.append('</section>')

    # —— 贰 无生·不二·无二法数 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>无生 · 不二 · 无二法数</h2>
    <span class="meta">五目 · 约{chars(i_s2, i_s3)}千字</span></div>
    <p class="lead">【经】三问三答递进：「色不生，是非色」（无生）；「色不二，是非色」（不二）；「色入无二法数」（色即无生，不落二数）。【论】色性常自无生，非智慧力使令无生——除厕喻：知厕本幻化所作，则无厕想；无生与不二义一而观门异：无生＝自相空，不二＝散空。</p>''')
    emit_range(i_s2, i_s3 - 1)
    H.append('</section>')

    # —— 叁 毕竟净之辩·五种菩提 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>毕竟净之辩 · 五种菩提</h2>
    <span class="meta">九目 · 一辩二回合 · 约{chars(i_s3, i_s4)}千字</span></div>
    <p class="lead">【经】须菩提白佛：见色乃至佛、佛法无生，毕竟净故。舍利弗作难：若一切法不生，何得须陀洹乃至佛果？何修道、何受苦、何转法轮？——答：我不欲令无生法有所得；难心苦心不能利益众生，怜愍如父母子想、用无所得故。【论】无生观二种（柔顺忍／无生忍）；毕竟净之难；五种菩提；法不转故不名转，为破颠倒名转法轮。</p>''')
    emit_range(i_s3, i_s4 - 1)
    H.append('</section>')

    # —— 肆 得道之辩 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>得道之辩 · 世谛与第一义</h2>
    <span class="meta">六目 · 一辩七回合 · 约{chars(i_s4, i_s5)}千字</span></div>
    <p class="lead">【经】舍利弗连环追难七回合：以生法得道？以无生法得道？——二俱不欲；无知无得？——有知有得，不以二法，世间名字故有；不生法生？生生？不生生？——皆非；乐说语言亦不生。【论】有为无为二法摄一切法，须菩提离二法而说；第一实义中无业无报、无知无得；生如幻梦，应离、应不取相。</p>''')
    emit_range(i_s4, i_s5 - 1)
    H.append('</section>')

    # —— 伍 说法第一·净菩萨道 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>说法第一 · 净菩萨道</h2>
    <span class="meta">九目 · 约{chars(i_s5, i_s6)}千字</span></div>
    <p class="lead">【经】舍利弗赞须菩提说法人中应最在上——答：诸法无所依故，色性常空不依内外中间；六度皆有世间、出世间：世间檀着我他施三碍（不动不出），出世间檀三分清净（能动能出）。【论】须菩提常行无诤三昧、巧说一种空法门故胜富楼那；不谦不受是好人相；净＝开道（如去道中荆棘）；远道六度、近道三十七品。</p>''')
    emit_range(i_s5, i_s6 - 1)
    H.append('</section>')

    # —— 陆 般若力·大悲念·地动 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>般若力 · 大悲念 · 地动</h2>
    <span class="meta">八目 · 约{chars(i_s6, len(blocks))}千字</span></div>
    <p class="lead">【经】「何等波罗蜜力？」——般若波罗蜜力，能生能受一切诸善法；舍利弗难「常不离大悲念则众生皆当作菩萨」——汝欲难我而成我义；佛赞承佛意，说品时世界六种震动。【论】如和合下药巴豆最有力——般若破烦恼拔邪见最胜；悲有三种，无缘悲从毕竟空生；地动四缘。</p>''')
    emit_range(i_s6, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(offs):
        return ''.join(f'<a class="ol-ch" href="#ch-{n}">{n}　{CHAIN[n-1][0]}</a>'
                       for n in offs)
    CH_SEC = [(1, range(1, 6)), (2, range(6, 11)), (3, range(11, 19)),
              (4, range(19, 25)), (5, range(25, 33)), (6, range(33, 41))]
    ol = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, num, title in [('sec-1', '壹', '三问总纲·菩萨般若观'), ('sec-2', '贰', '无生·不二·无二法数'),
                            ('sec-3', '叁', '毕竟净之辩·五种菩提'), ('sec-4', '肆', '得道之辩·世谛第一义'),
                            ('sec-5', '伍', '说法第一·净菩萨道'), ('sec-6', '陆', '般若力·大悲念·地动')]:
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
HERE = 53  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十三</b>（无生品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这是一部什么书？</h3>
    <p>《大智度论》是<b>龙树</b>（约二三世纪）为《摩诃般若波罗蜜经》（大品般若经，90 品）所写的<b>注释</b>，后秦时由<b>鸠摩罗什</b>在长安逍遥园译出。梵本十万偈，罗什「三分除二」译为一百卷——本页为卷五十三，释「无生品」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题，标注为「问」；少数是代外道、声闻发出的<b>问难</b>，标注为「问·难」。本卷看点：舍利弗与须菩提在<b>佛前论法</b>——「毕竟净之辩」二回合与「得道之辩」七回合，皆在经文中。<span class="fu-demo">复次</span>表示「再补充一条理由」。</p>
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
    <p>① 壹章三问总纲（10 分钟）→ ② 贰章无生·不二·无二法数三问递进与<b>除厕喻</b>（10 分钟）→ ③ 叁章<b>毕竟净之辩</b>与五种菩提（15 分钟）→ ④ 肆章<b>得道之辩</b>七回合精读（15 分钟）→ ⑤ 伍陆章选读＋读毕自测。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">无生是本自无生</div><div class="sub">非今智慧力故使无生</div><div class="tap">点击展开</div></div>
    <div class="back">「色性常自无生，非今智慧力故使无生」——如除厕作舍犹存不净想；若知厕本幻化所作，则无厕想。行者知色从本已来初自无生，不复存色想。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">世谛与第一义</div><div class="sub">世间名字故有知有得</div><div class="tap">点击展开</div></div>
    <div class="back">世间名字故有须陀洹乃至诸佛；第一实义中无知无得、无业无报、无生无灭、无净无垢。圣人圣法犹尚虚诳无定实，何况凡夫六道业及果报。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">大悲＋无所得</div><div class="sub">难心苦心不能度众生</div><div class="tap">点击展开</div></div>
    <div class="back">生难心苦心不能利益无量阿僧祇众生；怜愍众生如父母兄弟儿子想，用无所得故——毕竟空破烦恼示涅槃，大悲引之还入善法利益众生。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="远离即空之别名；「阿罗蜜」秦言远离，与「波罗蜜」（度彼岸）音相近、义相会，故以远离释般若波罗蜜——远离众界入乃至一切智。"><b>问一</b>为什么「远离」可以解释「般若波罗蜜」？</div>
  <div class="qz" data-a="义虽一，所入观门异：破生（初生后生、因中先有果）名无生，是自相空；破眼色有无等诸二名不二，是散空。行者或先入无生观门后入不二，或反是。"><b>问二</b>「无生」与「不二」义一，为什么要分说两种观门？</div>
  <div class="qz" data-a="我不欲令无生法有所得；生难心苦心不能利益无量众生——菩萨怜愍众生如父母儿子想，用无所得故，不成难行想苦行想，一心精进欢喜。"><b>问三</b>若一切法不生，菩萨何以还能度众生？须菩提如何答？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十四</b>　天主品：帝释问「菩萨摩诃萨习行般若波罗蜜，当学何法？」——幻人与化佛说法、新学与久学的差别，色等法亦是般若波罗蜜。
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
<div class="credits">生成自 split/53.md 双语对勘版与 split/53.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十三</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d53-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d53-trans')}catch(e){}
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
<title>大智度论 · 卷五十三 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第五十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">无生品——三问总纲 — 无生·不二·无二法数 — 毕竟净之辩·五种菩提 — 得道之辩 — 说法第一·净菩萨道 — 般若力·大悲念</div>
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
