#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷四十四 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫。
 本卷【经】后有连续多个经文块，jing_next 持续到【论】分隔条才复位
 ——经文块全部按经文卡／v-jing 声部渲染（build_32 先例）。）

用法（在项目根目录运行）：
    python3 study/build_44.py split/44.md split/44.notes.md study/44.html

数据：
    split/44.md        原文＋白话逐段对照
    split/44.notes.md  ①—㊿ 术语注释（50 条，本卷实际 50 条）
输出：
    study/44.html      单文件自包含教学页（一卷一页）

卷四十四结构（通读 split/44.md 后手工标注；释幻人无作品第十一＋释句义品
第十二，五组【经】/【论】交替）：
    章壹   幻人无作品——幻人学般若得萨婆若不？佛反诘「色与幻有异不」，
           答不异；幻无垢净生灭、假名菩萨；幻人之辩五回合（无心识云何
           言行·佛何以还问·受想行识如何如幻·识即六情·但说六情有五众）
    章贰   新发意菩萨·方便与善知识——无方便无善知识则怖；应萨婆若心观
           九相不可得；色本自空；方便之辩二回合（何以生此疑·何以但说萨
           婆若相应心）；善知识特在回向一切智
    章叁   无方便·恶知识与魔事——离萨婆若心取般若定相；恶魔作佛／辟支
           佛／和尚父母／比丘形像教离六度；魔是佛贼，软语贼喻
    章肆   句义品——「无句义，是菩萨句义」；鸟迹梦幻响影焰化·日出劫烧
           佛光连珠喻；句义之辩四回合；天竺语法菩提萨埵和合；洗臭死狗喻
    章伍   一切法——十对分类（善不善记无记世出世漏无漏为无为共不共）；
           世出世间之辩·色如之辩（色是有为云何无为——色入如中更不生灭）

语义层（CHAIN / ROUND_GROUPS / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 本卷论释皆龙树自问自答式行文，真「他宗问难」语气仅五处标「问难」：
    幻人无心识难、受想行识如何如幻难、但说六情有五众难、方便种种相难、
    色如是有为难；其余「云何／何以」为论主设问；
  · 全卷无论叙故事（魔事六喻为经中教诫列举，非本生叙事），STORIES 留空；
  · 无序跋，PREF_LEADS 留空。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT_PATH = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '44.md')
    NOTES = os.path.join(BASE, 'split', '44.notes.md')
    OUT_PATH = os.path.join(BASE, 'study', '44.html')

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

# ---------------- 2. 语义标注层 ◆ 卷四十四（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：幻人无作品（11 目，含幻人之辩五回合）——
CHAIN1 = [
    ('经问：幻人学般若得萨婆若不', '尔时，慧命须菩提白佛言',
     '有人来问「幻人学六度乃至一切种智，得萨婆若不？」——须菩提自认无从答，请问于佛。'),
    ('佛反诘：色与幻有异不', '佛告须菩提：“我还问汝',
     '佛不直答，反诘须菩提：色受想行识、六根六触、四念处乃至阿耨菩提——与幻有异不？'),
    ('答不异：幻即是色乃至即是菩提', '“不也！世尊！”“何以故？色不异幻',
     '须菩提一以贯之答「不异」：色即是幻、幻即是色，乃至阿耨多罗三藐三菩提即是幻。'),
    ('幻无垢净生灭，但有假名', '佛告须菩提：“于汝意云何？幻有',
     '幻无垢净、无生灭；不生不灭法不能学般若得萨婆若——菩萨只是五众假名，无业无业因缘。'),
    ('结论：如幻人学，以无所得故得', '须菩提白佛言：“世尊！菩萨摩诃',
     '须菩提领解：菩萨应如幻人学般若——五阴即是幻人；梦、响、影、焰、化五众，性无所有故。'),
    ('论起：须菩提何故以此问佛', '问曰：须菩提何以故以是事问佛',
     '上品佛答舍利弗甚深空义「诸法一相无分别」——须菩提遂疑：幻人与实菩萨何异？'),
    ('难：幻人无心识，云何言行', '问曰：幻人不能行功德',
     '答：虽实不行，人见似行——幻人布施持戒坐禅说法，无智人谓为真行，不知是幻。'),
    ('疑团：幻人亦幻作佛，有何差别', '须菩提作是念：“若如佛说诸法',
     '幻人幻作佛行六度降魔成道，实菩萨行实道得作佛度众生——二者差别何在？'),
    ('佛何以还问令随意答', '问曰：佛何以不直答',
     '须菩提能观五众空，犹于佛法「有所贵」不能观如幻——故佛以喻反诘，令自答自疑。'),
    ('难：受想行识如何亦如幻', '问曰：若色不异幻可尔',
     '答：幻人有忧喜苦乐相，无智者谓有受想行识；五众诳慧眼，如咒术现城郭——先世无明为咒。'),
    ('识即是六情，六情即是五众', '问曰：何以故说“识即是六情',
     '识是十二因缘第三事，六情不离五众；又破五百岁后离色说识、离识说色之见——内空乃至无法有法空中不可得。'),
]

# —— 章贰链：新发意菩萨·方便与善知识（10 目，含方便之辩二回合）——
CHAIN2 = [
    ('经问：新发意闻般若将无怖畏', '须菩提白佛言：“世尊！新发大乘',
     '新发大乘意菩萨闻般若甚深义，将无惊怖畏？——佛答：无方便、无善知识则怖。'),
    ('方便总相：观九相亦不可得', '“复次，须菩提！菩萨摩诃萨应萨',
     '应萨婆若心观色无常乃至离相，是相亦不可得——是名般若中方便。'),
    ('以不可得之行安六度', '“是时菩萨作是念',
     '为众生说无常等亦不可得是檀；不以二乘心观诸法是尸罗；忍乐诸相是羼提；不舍不息是毗梨耶；不起二乘意是禅。'),
    ('色本自空：不以空故色空', '“复次，须菩提！菩萨摩诃萨行般',
     '不以空色故色空——色即是空，空即是色，色从本已来自空；乃至十八不共法亦如是。'),
    ('善知识相：说不可得·回向一切智', '须菩提白佛言：“世尊！何等是菩',
     '善知识说色无常亦不可得，持善根不向二乘、但向一切智——说五蕴、六情、四念处、十八不共法皆如是。'),
    ('论起：新发意何以生此疑', '问曰：须菩提何以生此疑',
     '闻无菩萨行般若、但空五众——谁当行般若？故问佛。'),
    ('内外因缘不具足则怖', '佛言：若菩萨内、外因缘不具足',
     '内无正忆念利智深悲，外不生中国土、不得善知识断疑——内外不和合故惊怖畏。'),
    ('归一：萨婆若相应心观诸法', '今须菩提问是方便',
     '难：方便有种种观相，何以但说萨婆若相应心？答：先观空生着，今大悲度生、观法亦不得——如药师和合诸药。'),
    ('复次：色从本已来自空', '复次，菩萨方便者，非十八空故',
     '非十八空强令色空——色相本空，空即是色；乃至诸佛法亦如是。'),
    ('善知识惟「回向」为异', '善知识者，教人令以是智慧回向',
     '菩萨先已知无常空观；善知识所教，特在以此智慧回向阿耨菩提。'),
]

# —— 章叁链：无方便·恶知识与魔事（6 目）——
CHAIN3 = [
    ('经问：无方便随恶知识则怖', '须菩提白佛言：“世尊！云何菩萨',
     '反问：云何无方便随恶知识闻般若则怖？——佛答：离一切智心修般若、取般若定相，是自无方便。'),
    ('恶知识相：六种魔事不说教', '须菩提白佛言：“世尊！云何菩萨摩诃萨随',
     '恶知识教离六度；恶魔作佛、辟支佛、和尚阿阇梨、父母、比丘形像教离菩萨道——不说魔事魔罪，皆是恶知识。'),
    ('释：取般若定相是无方便', '释曰：先略说无方便',
     '先略后广：离一切种智相应心、取般若定相——自无方便，又加恶知识教。'),
    ('恶知识种种坏人', '复次，恶知识，大失利益',
     '不信罪福教远离、着毕竟空言何所行、赞小乘令自了——种种因缘教令远离六度。'),
    ('魔是佛贼：不教觉知', '复次，恶知识者，不教弟子令觉知',
     '魔是欲界主、憎行道者，佛威力大故但坏小菩萨——作佛身、辟支佛身、和尚父母身教离佛道。'),
    ('软语贼喻：急当身心远离', '“远离”者，以其无利益',
     '软语贼亲近害人，恶知识过于是：贼害今世一身，恶知识世世害慧命、夺法宝。'),
]

# —— 章肆链：句义品（7 目，含句义之辩四回合）——
CHAIN4 = [
    ('经问：云何为菩萨句义', '尔时，须菩提白佛言',
     '问「云何为菩萨句义」——佛答：无句义，是菩萨句义；阿耨菩提中无有义处、亦无我。'),
    ('譬喻连珠：鸟迹梦幻响影焰化', '“须菩提！譬如鸟飞虚空无有足迹',
     '鸟飞虚空无足迹、梦幻响影焰化无实义、如法性实际无有义、幻人五众无有义——菩萨句义无所有亦如是。'),
    ('何法不生灭故无处所', '须菩提白佛言：“何法不生、不灭',
     '色乃至十八不共法不生不灭故无处所；净义毕竟不可得，净中我、知者、见者不可得。'),
    ('日出劫烧·佛光掩诸天光', '“须菩提！譬如日出时无有黑闇',
     '日出无闇、劫烧无物、佛戒中无破戒、佛光中日月诸天光不现——收于一切法不合不散、一相无相。'),
    ('论起：已破菩萨字，何复问句义', '问曰：上来佛与须菩提种种因缘',
     '须菩提破菩萨字，佛不破——字从本毕竟空，但五众中数假名菩萨，众生以假名为实。'),
    ('天竺语法：菩提萨埵和合为句', '问曰：何等是“菩萨句义”',
     '众字成语、众语成句：菩提交萨埵，二语和合名「菩提萨埵」——名字语句皆同一事，无所在。'),
    ('何以种种广说譬喻·云何为净', '问曰：但以“鸟飞虚空”',
     '众生有好义有好喻，譬喻解义令心乐着；我净：求我相不可得——如洗臭死狗，非净非不净。'),
]

# —— 章伍链：一切法十对分类（8 目，含二辩）——
CHAIN5 = [
    ('经问：何等是一切法', '须菩提白佛言：“世尊！何等是一',
     '问一切法无碍相——佛总答十对：善不善、记无记、世出世、漏无漏、为无为、共不共。'),
    ('世间善法：孝养九相十念', '须菩提白佛言：“世尊！何等名世',
     '孝顺父母、供养沙门婆罗门、三福处、九不净相、四禅四无量四无色、十念——是名世间善法。'),
    ('不善·记·无记', '“何等不善法？”',
     '十不善道是名不善；善不善是记法；无记身口意业、四大、五众等是名无记。'),
    ('世间法·出世间法', '“何等名世间法？”',
     '五众十二入十八界十善道四禅等是世间法；三十七品、三解脱门、三无漏根、八背舍、九次第定、十力等是出世间法。'),
    ('漏无漏·为无为·共不共', '“何等为有漏法？”',
     '五受众等是有漏；四念处乃至一切种智是无漏；生住灭是有为；如法性实际是无为；四禅等凡圣共，十八不共法不共。'),
    ('论起：先世间后出世间', '问曰：须菩提何以故先问',
     '先问粗后问细——先知世间相，后则能知出世间相；并释沙门婆罗门、尊长、十念、方便生福德。'),
    ('出世间法释义', '“出世间法”者，三十七品',
     '明是三明、解脱有为无为；念是十念、慧是十一智、正忆随实相观；八背舍九次第定凡夫不得故名出世间。'),
    ('辩：色是有为，云何无为', '问曰：色如，色不离如',
     '色有二种：凡夫分别色与圣人所知实相如涅槃——色入如中更不生灭；结归不二法门，于无障碍法中不动。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('幻人之辩', [
        ('问曰：幻人不能行功德', '幻人无心识，云何言行？',
         '答：虽实不行，人见似行——无智人谓为真行，不知是幻。'),
        ('问曰：佛何以不直答', '佛何以还问令随意答？',
         '答：须菩提犹于佛法有所贵，不能观佛如幻——故以喻反诘令自答。'),
        ('问曰：若色不异幻可尔', '受想行识如何亦如幻？',
         '答：幻人有忧喜相诳肉眼，五众诳慧眼——先世无明为咒，幻出今五众。'),
        ('问曰：何以故说“识即是六情', '识即是六情，六情即五众？',
         '答：识是十二因缘第三事，色成名五情、名成名录情——六情不离五众。'),
        ('问曰：若尔者，十二因缘中', '何以但说六情有五众？',
         '答：识是今身之本，六情受苦乐能生罪福故偏说——其余十一因缘亦具五众。'),
    ], '复次，佛知五百岁后'),
    ('方便之辩', [
        ('问曰：须菩提何以生此疑', '新发意何以生此疑？',
         '答：闻无菩萨行般若、但空五众——谁当行般若？'),
        ('问曰：方便有观色无常等种种相', '何以但说萨婆若相应心？',
         '答：先观空生着，今大悲度生、观法亦不得——如药师和药，冷病与热药。'),
    ], '复次，菩萨方便者，非十八空故'),
    ('句义之辩', [
        ('问曰：上来佛与须菩提种种因缘', '已破菩萨字，何复问句义？',
         '答：须菩提破菩萨字，佛不破——字从本毕竟空，众生以假名为实。'),
        ('问曰：何等是“菩萨句义”', '天竺语法：菩提萨埵如何成句？',
         '答：众字成语、众语成句——菩提＋萨埵二语和合，名字语句皆同一事。'),
        ('问曰：但以“鸟飞虚空”', '一喻足矣，何以种种广说？',
         '答：众生有好义有好喻——譬喻解义，如端政之人加以严饰。'),
        ('问曰：我乃至知者、见者等', '「我净」云何说净？',
         '答：求我相不可得是名我净——如洗臭死狗，非净非不净。'),
    ], '如日月、星宿、真珠等'),
    ('世出世间之辩', [
        ('问曰：须菩提何以故先问', '先世间后出世间？',
         '答：先问粗、后问细——先知世间相，后则能知出世间相。'),
    ], '世间善法者，知有罪'),
    ('色如之辩', [
        ('问曰：色如，色不离如', '色是有为，云何无为？',
         '答：色有二种——凡夫分别色与圣人所知实相如涅槃；色入如中更不生灭。'),
    ], '如有为虽是五众'),
]

# 问难（非论主设问）锚点：本卷皆龙树自问自答式行文，仅五处真「疑难」语气标「问难」
NANnan = {
    '问曰：幻人不能行功德', '问曰：若色不异幻可尔',
    '问曰：若尔者，十二因缘中', '问曰：方便有观色无常等种种相',
    '问曰：色如，色不离如',
}

# 本卷无论叙故事（魔事六喻为经中教诫列举，非本生叙事），留空
STORIES = []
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
    本卷经中分类问答多落在此形态，而链条单元须有 #ch-N 锚点供侧栏定位，
    故经文卡补链号锚点与进度轨（最小引擎扩展，build_44 自用）。"""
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 50 条

    # ---- 卷内定位（五组【经】/【论】） ----
    i_title = find(blocks, '大智度论释幻人')                  # 块0 卷首标题（① 角标前截断）
    i_pin2  = find(blocks, '大智度论释句义')                  # 块59 句义品品题
    J, st = [], 0
    for _ in range(5):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_s2, i_s3, i_s5 = J[1], J[2], J[4]
    i_volend = find(blocks, '大智度论卷第四十四')

    SEC_STARTS = [i_s2, i_s3, i_pin2, i_s5, i_volend]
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
    qcard_set = {find(blocks, '问曰：须菩提何以故以是事问佛')}   # 壹论开篇之问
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
                if len(o) <= 60:
                    H.append(lemma_card_html(b, (no, lab) if no else None))
                else:
                    H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第四十四 终 ——</div>')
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

    # —— 壹 幻人无作品 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>幻人无作品 · 幻人与实菩萨</h2>
    <span class="meta">十一目 · 一辩 · 约{chars(0, i_s2)}千字</span></div>
    <p class="lead">【经】须菩提问「幻人学般若得萨婆若不」——佛反诘「色与幻有异不」，须菩提答「不异」，推至「但有假名、性无所有」，结归<b>以无所得故</b>得萨婆若。【论】逐层释疑：<b>幻人之辩</b>五回合——无心识云何言行、佛何以还问、受想行识如何如幻、识与六情五众互即。</p>''')
    emit_range(0, i_s2 - 1)
    H.append('</section>')

    # —— 贰 新发意菩萨·方便与善知识 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>新发意菩萨 · 方便与善知识</h2>
    <span class="meta">十目 · 一辩 · 约{chars(i_s2, i_s3)}千字</span></div>
    <p class="lead">【经】新发意菩萨闻般若将无怖畏？佛答：<b>无方便、无善知识则怖</b>；正说方便——应萨婆若心观色九相亦不可得，六度各以「不向二乘」为相，色本自空。【论】怖畏归<b>内外因缘不具足</b>；<b>方便之辩</b>二回合归一「萨婆若相应心观诸法亦不得」；善知识特在<b>回向一切智</b>。</p>''')
    emit_range(i_s2, i_s3 - 1)
    H.append('</section>')

    # —— 叁 无方便·恶知识与魔事 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>无方便 · 恶知识与魔事</h2>
    <span class="meta">六目 · 约{chars(i_s3, i_pin2)}千字</span></div>
    <p class="lead">【经】反说无方便随恶知识：离萨婆若心修般若、取般若定相；恶魔作佛、辟支佛、和尚阿阇梨、父母、比丘形像教离菩萨道。【论】<b>魔是佛贼</b>，恶知识世世害人甚于<b>软语贼</b>——知已，急当身心远离。</p>''')
    emit_range(i_s3, i_pin2 - 1)
    H.append('</section>')

    # —— 肆 句义品 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>句义品 · 无句义是菩萨句义</h2>
    <span class="meta">七目 · 一辩 · 约{chars(i_pin2, i_s5)}千字</span></div>
    <p class="lead">【经】「云何为菩萨句义」——佛答「<b>无句义，是菩萨句义</b>」；鸟迹梦幻响影焰化、日出劫烧佛光一连譬喻。【论】<b>句义之辩</b>四回合；天竺语法众字成语众语成句，菩提萨埵二语和合；<b>洗臭死狗喻</b>——非净非不净。</p>''')
    emit_range(i_pin2, i_s5 - 1)
    H.append('</section>')

    # —— 伍 一切法十对分类 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>一切法 · 十对分类</h2>
    <span class="meta">八目 · 二辩 · 约{chars(i_s5, i_volend + 1)}千字</span></div>
    <p class="lead">【经】一切法十对——善不善、记无记、世出世、漏无漏、为无为、共不共；世间善法孝养九相十念，出世间法三十七品八背舍九次第定。【论】先粗后细；<b>色如之辩</b>——色是有为云何无为？色入如中更不生灭，结归<b>不二法门</b>。</p>''')
    emit_range(i_s5, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 幻人无作品', CHAIN1),
                             ('sec-2', '贰 方便与善知识', CHAIN2),
                             ('sec-3', '叁 恶知识与魔事', CHAIN3),
                             ('sec-4', '肆 句义品', CHAIN4),
                             ('sec-5', '伍 一切法十对', CHAIN5)]:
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷四十四）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 44  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷四十四</b>（幻人无作品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>般若正说「逐品释」地带：本卷含<b>幻人无作品第十一</b>与<b>句义品第十二</b>。承上品「菩萨字毕竟空」，须菩提追问到底：既一切法空，<b>幻人修学与实菩萨修行还有何差别</b>？佛以「不异」一字答之，再展开方便、善知识、恶知识、句义、一切法五大主题。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：色即是幻，无所得故得</h3>
    <p>「色即是幻，幻即是色，乃至阿耨菩提即是幻」——修行与幻作的差别只在<b>「无所得」与「有所得」</b>。句义品一连譬喻：鸟飞虚空无足迹、日出无闇、佛光中诸天光不现……读时留意譬喻如何代替正面立论。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替五组，经文出「经文卡」或「经」声部。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章「幻人之辩」精读（25 分钟）→ ② 贰章抓「方便＝萨婆若相应心观法亦不得」与善知识回向（15 分钟）→ ③ 叁章六种魔事与软语贼喻（15 分钟）→ ④ 肆章譬喻连珠＋洗臭死狗喻（15 分钟）→ ⑤ 伍章十对分类选读（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">色即是幻，无所得故得</div><div class="sub">幻人与实菩萨差在哪里</div><div class="tap">点击展开</div></div>
    <div class="back">色即是幻乃至阿耨菩提即是幻——幻人与实菩萨于「一相无分别」处无别，皆性无所有。差别只在：幻人「但诳人眼」无所行，菩萨以无所得心行六度。学般若当如幻人学——「以无所得故」得萨婆若，不是以有所得故。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不怖畏的两根拐杖</div><div class="sub">内方便 · 外善知识</div><div class="tap">点击展开</div></div>
    <div class="back">新发意菩萨闻空生怖，过在内外因缘不具足：内方便＝应萨婆若心观诸法相「亦不可得」（大悲度生而不着法）；外善知识＝说无常等亦不可得，持善根「不向二乘、但向一切智」——特在「回向」二字。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">恶知识以法门判</div><div class="sub">不以形相判 · 软语贼喻</div><div class="tap">点击展开</div></div>
    <div class="back">恶魔可作佛身、辟支佛身、和尚阿阇梨身、父母身、比丘身，凡教离六波罗蜜、赞小乘、以有所得说诸法空，皆是魔事。软语贼亲近害人：贼害今世一身，恶知识世世害慧命根、夺法宝——知已，急当身心远离。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="佛反诘「色与幻有异不？」须菩提答不异——色即是幻乃至阿耨菩提即是幻；不生不灭、但有假名之法不能得萨婆若，菩萨「以无所得故」当得。"><b>问一</b>「幻人学般若得萨婆若不？」佛如何回答？</div>
  <div class="qz" data-a="内外因缘不具足：内无正忆念、利智慧、深悲心等方便；外不生中国土、不得善知识断疑——内外不和合故惊怖畏。反之，应萨婆若心观诸法亦不得即不怖。"><b>问二</b>新发意菩萨闻般若惊怖畏，因缘何在？</div>
  <div class="qz" data-a="色有二种：凡夫肉眼忆想分别色，与圣人心所知色实相如涅槃。色入「如」中更不生不灭——有为法之「如」即无为，非谓生灭色当体即是无为。"><b>问三</b>色是有为法，为何说「色如」即无为？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四十五</b>　「摩诃萨品」：何故名为摩诃萨？——于毕定众中为上首，生大心不可坏如金刚，大誓庄严度一切众生，而实无众生得灭度者。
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
<div class="credits">生成自 split/44.md 双语对勘版与 split/44.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷四十四（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d44-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d44-trans')}catch(e){}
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
<title>大智度论 · 卷四十四 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第四十四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">幻人无作品 — 新发意·方便与善知识 — 恶知识魔事 — 菩萨句义 — 一切法十对</div>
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
