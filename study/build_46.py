#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷四十六 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复标记查找；本卷【经】后有连续多个经文块（十八空逐空问答），
 jing_next 持续到【论】分隔条才复位；经文卡补链号锚点（build_44 先例）。）

用法（在项目根目录运行）：
    python3 study/build_46.py split/46.md split/46.notes.md study/46.html

数据：
    split/46.md        原文＋白话逐段对照
    split/46.notes.md  ①—㊵ 术语注释（本卷实际 40 条）
输出：
    study/46.html      单文件自包含教学页（一卷一页）

卷四十六结构（通读 split/46.md 后手工标注；释乘乘品第十六＋释无缚无脱品
第十七＋释摩诃衍品第十八，四组【经】/【论】交替）：
    章壹   乘乘品——云何乘于大乘：乘六度而三事不可得·菩萨但有名字·
           色乃至佛但有名字·神通游戏从一佛国至一佛国；论释乘大乘三阶
           （大庄严·发趣·乘）
    章贰   无缚无脱品上——幻师大庄严：住六度化转轮圣王给施说法，譬如
           幻师虽有所施实无所与；不齐限教化；庄严摄法之辩
    章叁   无缚无脱品下——无大庄严为大庄严（自相空故）；萨婆若非作法
           步步进逼；色无缚无脱；谁缚谁解——不缚不解菩萨道
    章肆   摩诃衍品经——摩诃衍六问；六波罗蜜释；十八空逐空问答
    章伍   摩诃衍释论上——般若与摩诃衍一义之辩八回合（王来营从喻·六
           度不多不少·檀五相·十善摄戒）
    章陆   摩诃衍释论下——无所得之辩六回合（草火水火喻·非常非灭离二
           边·何以更说四空·无相之辩·过如法性实际亦空）

语义层（CHAIN / ROUND_GROUPS / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 真问难语气标「问难」八处：何以问摩诃衍、善法多何以但说六度、檀有
    种种相何以但说五相、若尔则不须五相、十善何以摄众戒、有所得尚难何
    况无所得、佛以三相说无为云何无相、色自法识他法何以说过是名他法空；
    其余「云何／何以」为论主设问；
  · 幻师喻为经中譬喻非叙事，STORIES 留空；无序跋，PREF_LEADS 留空。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT_PATH = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '46.md')
    NOTES = os.path.join(BASE, 'split', '46.notes.md')
    OUT_PATH = os.path.join(BASE, 'study', '46.html')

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

# ---------------- 2. 语义标注层 ◆ 卷四十六（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊵）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：乘乘品（8 目）——
CHAIN1 = [
    ('经问：云何乘于大乘', '尔时，慧命舍利弗问富楼那',
     '问「云何名乘于大乘」——答：乘檀波罗蜜而不得檀、不得菩萨、不得受者，用无所得故。'),
    ('乘六度而修相不可得', '“复次，舍利弗！菩萨摩诃萨摩诃',
     '一心应萨婆若修四念处乃至十八不共法，法坏故——修相亦不可得。'),
    ('菩萨但有名字', '“复次，舍利弗！菩萨摩诃萨作是',
     '菩萨但有名字，众生不可得故——是名乘于大乘。'),
    ('色乃至佛，但有名字', '“复次，舍利弗！若菩萨摩诃萨作',
     '色但有名、四念处但有名、内空实际但有名、阿耨菩提与佛但有名——名中无有法可得。'),
    ('神通游戏：从一佛国至一佛国', '“复次，舍利弗！若菩萨摩诃萨从',
     '具足神通成就众生，净佛世界而无佛国想、无众生想——得一切种智转法轮，十方诸佛称名赞叹。'),
    ('论·乘大乘三阶', '释曰：富楼那以三事明摩诃萨',
     '布施不能破我相名大庄严；入众生空未入法空名发大庄严；因众生空入法空不见三事——名乘于大乘。'),
    ('论·修相不可得·假名字', '是菩萨以不杂心',
     '不杂心离二乘意为萨婆若修行，修相不可得；名字和合中复有名字——世出世间皆是假名。'),
    ('论·神通庄严游诸佛国', '复次，菩萨发大庄严',
     '雨七宝莲华供养诸佛、拔三恶道、变身无数听受法化——常乘大乘初无休息，五神通自庄严。'),
]

# —— 章贰链：无缚无脱品上·幻师大庄严（7 目，含一辩）——
CHAIN2 = [
    ('经问：何等是大庄严', '尔时，须菩提白佛言：“世尊！菩',
     '问「何等是大庄严、何等菩萨能大庄严」——佛答六度乃至一切种智庄严，光明震动，化转轮圣王给施说法。'),
    ('幻师喻：虽有所施实无所与', '“须菩提！譬如工幻师',
     '幻师化作大众须食与食——是幻师实有众生有给与不？不也！诸法相如幻故。'),
    ('尸罗羼提：教化如幻', '“复次，须菩提！菩萨摩诃萨住尸',
     '现生转轮圣王家以十善道教化；骂詈刀杖不起一念——实无众生行十善乃至忍辱。'),
    ('毗梨耶禅般若：不见乱定此彼岸', '“复次，须菩提！菩萨摩诃萨住毗',
     '身心精进教化；住诸法等不见乱定；行般若不见此岸彼岸——一一以幻师喻收。'),
    ('经·十方化身·不齐限教化', '“复次，须菩提！菩萨摩诃萨大庄',
     '十方世界随所应变身住六度亦教众生；不生「我教若干人」之念——当令无量无边阿僧祇众生得一切种智。'),
    ('论·须菩提问佛取定', '释曰：上富楼那说大庄严',
     '须菩提念富楼那未得一切智恐有错，故问佛取定；化作佛身转轮圣王，二施利益——虽住变化不生著相不自高。'),
    ('庄严摄法之辩', '问曰：六波罗蜜外，更有何法可庄',
     '答：诸功德皆六度中摄（或言别有智方便）；决定誓愿名大庄严——不作「度若干人不度余人」之念。'),
]

# —— 章叁链：无缚无脱品下（7 目）——
CHAIN3 = [
    ('经·无大庄严为大庄严', '尔时，须菩提白佛言：“世尊！如',
     '如我从佛所闻义：菩萨无大庄严为大庄严——色色相空乃至菩萨菩萨相空，诸法自相空故。'),
    ('经·萨婆若非作法', '佛告须菩提：“如是！如是！',
     '如是如是如汝所说——萨婆若非作法、众生亦非作法；作者不可得故，色乃至菩提皆非作非不作。'),
    ('经·色无缚无脱', '尔时，须菩提白佛言：“如我观佛',
     '如我观佛所说义：色无缚无脱、受想行识无缚无脱。'),
    ('经·富楼那问：何等无缚无脱', '尔时，富楼那弥多罗尼子语须菩提',
     '如梦响影幻焰化色无缚无脱；三世、善恶、无记、世出世、漏无漏皆无缚无脱——无所有故离故寂灭故不生故。'),
    ('论·无庄严何以为难', '释曰：须菩提言：“如我闻佛义',
     '会中生闻庄严毕竟空恐退没——须菩提故说发大庄严自相空、易行易得；知空寂灭而不舍本愿精进是真庄严。'),
    ('论·非作非不作：步步进逼', '佛证须菩提所说',
     '听者谓十八空能破是有用应实有作；如法性实际真实法应有作；菩萨佛一切种智是实法——佛一一破：毕竟空故无作。'),
    ('论·谁缚谁解：不缚不解', '行者念言：“佛法甚难',
     '诸法无作无缚无解，我等云何从苦得脱？——凡夫法虚诳故非缚，圣人法毕竟空故非解；烦恼不牵堕为不缚，不以无漏破烦恼为不解。'),
]

# —— 章肆链：摩诃衍品经·六度与十八空（8 目）——
CHAIN4 = [
    ('经·摩诃衍六问', '尔时，须菩提白佛言：“世尊！何',
     '何等是摩诃衍？云何发趣？发何处？至何处？住何处？谁当乘出？——佛先答：六波罗蜜是摩诃衍。'),
    ('经·六波罗蜜释', '“云何名檀波罗蜜？',
     '一一释六度：应萨婆若心·共一切众生·回向菩提·用无所得故——四句为共通结构。'),
    ('经·十八空总列', '“复次，须菩提！菩萨摩诃萨复有',
     '复有摩诃衍：内空外空内外空……无法有法空，十八空总列。'),
    ('经·内空外空内外空', '须菩提白佛言：“何等为内空？”',
     '内六根外六尘、内外六入——皆空，非常非灭故，何以故？性自尔。'),
    ('经·空空大空第一义空', '“何等为空空？”',
     '一切法空，是空亦空；十方大空；涅槃第一义空——层层递进，空亦复空。'),
    ('经·有为无为毕竟无始散空', '“何等为有为空？”',
     '三界有为空、无生住灭无为空、至竟不可得毕竟空、初来处不可得无始空、诸法无灭散空。'),
    ('经·性空自相空诸法空不可得空', '“何等为性空？”',
     '性非声闻辟支佛佛所作——性自尔；色坏相受受相各各自相空；五蕴诸法求之不可得。'),
    ('经·无法有法空·四空收束', '“何等为无法空？”',
     '无法空、有法空、无法有法空；更说法法空、无法无法空、自法自法空、他法他法空——是名摩诃衍。'),
]

# —— 章伍链：摩诃衍释论上·释名与戒（7 目，含摩诃衍之辩八回合）——
CHAIN5 = [
    ('论·般若与摩诃衍一义', '问曰：是经名为“般若波罗蜜”',
     '经名般若，佛命说般若，何以乃问摩诃衍？答：一义异名——说摩诃衍即知已说般若。'),
    ('王来营从喻·摩诃衍摄诸经', '“摩诃衍”名佛道',
     '如王来必有营从——摩诃衍摄《本起经》《法华经》等无量经，或佛说或化佛说；般若最大故摄一切助道法。'),
    ('难：何以不先说摩诃衍', '问曰：若尔者，初何以不先说',
     '答：般若最大故应先说；又佛放光召集、舍利弗请问、初品种种赞般若——因缘如是。'),
    ('难：善法多何以但说六度', '问曰：如摩诃衍序中说',
     '说般若则摄六度，说六度则摄一切善法——初发心作愿、方便皆在六度中随义相摄。'),
    ('难：何以正六不多不少', '问曰：何以故正说六波罗蜜',
     '佛为法王或略或广；六道众生身心苦恼——菩萨大悲欲灭六道苦故生六波罗蜜，不多不少。'),
    ('难：檀种种相何以但说五相', '问曰：檀波罗蜜有种种相',
     '五相摄一切布施：应萨婆若心缘佛道、舍内外舍烦恼、共众生是大悲、回向但求佛道、无所得得实相气分。'),
    ('辩：应心与回向何异', '问曰：先言“应萨婆若心”',
     '应萨婆若心为起福德因缘；回向但求佛道不求余报——赞佛智慧二种：无上正智与一切种智。'),
    ('难：十善何以摄众戒', '问曰：尸罗波罗蜜则总一切戒法',
     '大海总摄众流——十善为总相戒；酒食入不贪、杖加众生入不瞋；初后和合总名不善道；说十善则摄一切戒。'),
]

# —— 章陆链：摩诃衍释论下·无所得与四空（4 目，含无所得之辩六回合）——
CHAIN6 = [
    ('难：有所得尚难，何况无所得', '问曰：若用有所得集诸善法',
     '答：得无所得智慧执之为实反妨善行；不执则无所妨——着心修善如草中火易灭，实相大悲如水中生火无能灭。'),
    ('十八空·非常非灭离二边', '十八空者，六波罗蜜中说',
     '不习空者必堕二边：诸法实有则无灭义堕常；以空破有复贵空则堕断灭——离二边以中道行十八空，大悲度生。'),
    ('难：十八空已摄，何以更说四空', '问曰：若十八空已摄诸空',
     '诸佛二种说法：初略后广为解义，初广后略为易持——前广十八空，后略说四空相。'),
    ('辩：无相之辩·过实际亦空', '问曰：佛以三相说无为法',
     '破生故言无生、破住故言无住——无别实有无生法；如法性实际性自尔非观故空；未断见结者谓过此更有法，故说过此亦空。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('庄严摄法之辩', [
        ('问曰：六波罗蜜外，更有何法可庄', '六度外更有可庄严者？',
         '答：诸功德皆六度中摄；决定誓愿名大庄严——不作齐限之念。'),
    ], '复次，决定誓愿名为大庄严'),
    ('摩诃衍之辩', [
        ('问曰：是经名为“般若波罗蜜”', '何以问摩诃衍不问般若？',
         '答：一义异名——摩诃衍名佛道，说般若摄六度，说六度即具说菩萨道。'),
        ('问曰：若尔者，初何以不先说', '初何以不先说摩诃衍？',
         '答：般若最大故应先说——佛放光召集、舍利弗请问、初品赞叹，因缘如是。'),
        ('问曰：如摩诃衍序中说', '善法多，何以但说六度？',
         '答：说六度则摄一切善法——发愿、方便皆在六度中随义相摄。'),
        ('问曰：何以故正说六波罗蜜', '何以正六，不多不少？',
         '答：六道众生身心苦恼各别——菩萨大悲欲灭六道苦故生六度。'),
        ('问曰：檀波罗蜜有种种相', '檀种种相，何以但说五相？',
         '答：五相摄一切布施——缘佛道、舍烦恼、大悲共众生、回向、无所得。'),
        ('问曰：若尔者，则不须五种相', '若尔则不须五相？',
         '答：众生不知云何应萨婆若心布施——故以四事分别其义。'),
        ('问曰：先言“应萨婆若心”', '应心与回向有何异？',
         '答：应心为起福德因缘；回向但求佛道不求余报。'),
        ('问曰：尸罗波罗蜜则总一切戒法', '十善何以摄众戒？',
         '答：十善为总相戒——酒食入不贪、杖加众生入不瞋，初后和合总名不善道。'),
    ], '是经名“般若波罗蜜”'),
    ('无所得之辩', [
        ('问曰：若用有所得集诸善法', '有所得尚难，何况无所得？',
         '答：执无所得反妨善行——草中火易灭，水中火无能灭。'),
        ('问曰：十八空，内空等后', '非常非灭，此义云何？',
         '答：不习空必堕二边——实有堕常、贵空堕断；离二边中道行空。'),
        ('问曰：若十八空已摄诸空', '已摄诸空，何复说四空？',
         '答：初略后广为解义，初广后略为易持——佛前广十八空后略四空。'),
        ('问曰：佛以三相说无为法', '三相说无为，云何无相？',
         '答：破生故言无生——无别实有无生法，如无为空中说。'),
        ('问曰：如、法性、实际', '无为已摄，何复更说？',
         '答：观时分别说五众实相——非空智观故令空，性自尔。'),
        ('问曰：如色，是自法', '何以说过如实际亦空？',
         '答：未断见结者处处生着，谓过如实际更有余法——故说过此亦空。'),
    ], '大智度论卷第四十六'),
]

# 问难（非论主设问）锚点：真「疑难」语气八处标「问难」
NANnan = {
    '问曰：是经名为“般若波罗蜜”', '问曰：如摩诃衍序中说',
    '问曰：檀波罗蜜有种种相', '问曰：若尔者，则不须五种相',
    '问曰：尸罗波罗蜜则总一切戒法', '问曰：若用有所得集诸善法',
    '问曰：佛以三相说无为法', '问曰：如色，是自法',
}

# 本卷无论叙故事（幻师喻为譬喻），留空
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 40 条（①—㊵）

    # ---- 卷内定位（四组【经】/【论】，三品题） ----
    i_title = find(blocks, '大智度论释乘乘品')                # 块0 卷首标题
    i_pin2  = find(blocks, '大智度论释无缚无脱')              # 块15 无缚无脱品品题
    i_pin3  = find(blocks, '大智度论释摩诃衍')                # 块67 摩诃衍品品题
    J, st = [], 0
    for _ in range(4):                                        # 乘乘品／无缚无脱×2／摩诃衍
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_s2 = i_pin2                                             # 贰章自品题起
    i_s4 = i_pin3                                             # 肆章自品题起
    i_s6 = find(blocks, '问曰：若用有所得集诸善法')           # 陆章＝无所得之辩
    i_volend = find(blocks, '大智度论卷第四十六')

    SEC_STARTS = [i_s2, J[2], i_s4, 104, i_s6, i_volend]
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
            # 本卷【经】后有连续多个经文块（十八空逐空问答）：
            # jing_next 持续到【论】分隔条才复位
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
                H.append('<div class="caption">—— 大智度论卷第四十六 终 ——</div>')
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

    # —— 壹 乘乘品 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>乘乘品 · 乘于大乘</h2>
    <span class="meta">八目 · 约{chars(0, i_s2)}千字</span></div>
    <p class="lead">【经】云何「乘于大乘」？——乘檀波罗蜜而<b>不得檀、不得菩萨、不得受者</b>，用无所得故；「菩萨但有名字」；色乃至佛但有名字；具足神通<b>从一佛国至一佛国</b>而无佛国想。【论】乘大乘三阶：大庄严（破我相前）→ 发大庄严（众生空）→ 乘于大乘（入法空不见三事）。</p>''')
    emit_range(0, i_s2 - 1)
    H.append('</section>')

    # —— 贰 无缚无脱品上 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>无缚无脱品上 · 幻师大庄严</h2>
    <span class="meta">七目 · 一辩 · 约{chars(i_s2, J[2])}千字</span></div>
    <p class="lead">【经】须菩提问大庄严——佛说住六度化转轮圣王给食与药而为说法；<b>譬如幻师虽有所施，实无所与</b>；不齐限教化无量阿僧祇众生。【论】须菩提恐富楼那有错，问佛取定；<b>庄严摄法之辩</b>——决定誓愿名大庄严。</p>''')
    emit_range(i_s2, J[2] - 1)
    H.append('</section>')

    # —— 叁 无缚无脱品下 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>无缚无脱品下 · 谁缚谁解</h2>
    <span class="meta">七目 · 约{chars(J[2], i_s4)}千字</span></div>
    <p class="lead">【经】须菩提领解：「<b>无大庄严为大庄严</b>，诸法自相空故」；萨婆若非作法；色无缚无脱——三世善恶无记、世出世漏无漏皆无缚无脱。【论】恐众生闻空退没，说<b>易行易得</b>；非作非不作步步进逼；结归<b>不缚不解菩萨道</b>。</p>''')
    emit_range(J[2], i_s4 - 1)
    H.append('</section>')

    # —— 肆 摩诃衍品经 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>摩诃衍品经 · 六度与十八空</h2>
    <span class="meta">八目 · 约{chars(i_s4, 104)}千字</span></div>
    <p class="lead">【经】摩诃衍六问（何等·发趣·发何处·至何处·住何处·谁乘出）——佛答<b>六波罗蜜是摩诃衍</b>；复次<b>十八空</b>逐空问答：内空外空、空空大空第一义空、有为无为毕竟无始散空、性空自相空诸法空不可得空、无法有法空与四空——每空皆言「非常非灭故，性自尔」。</p>''')
    emit_range(i_s4, 103)
    H.append('</section>')

    # —— 伍 摩诃衍释论上 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>摩诃衍释论上 · 释名与戒</h2>
    <span class="meta">八目 · 一辩八回合 · 约{chars(104, i_s6)}千字</span></div>
    <p class="lead">【论】<b>摩诃衍之辩</b>八回合：般若与摩诃衍一义异名；<b>王来营从喻</b>摄无量经；六度不多不少应六道苦；檀五相摄一切布施；<b>十善为总相戒</b>如大海摄众流。</p>''')
    emit_range(104, i_s6 - 1)
    H.append('</section>')

    # —— 陆 摩诃衍释论下 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>摩诃衍释论下 · 无所得与四空</h2>
    <span class="meta">四目 · 一辩六回合 · 约{chars(i_s6, i_volend + 1)}千字</span></div>
    <p class="lead">【论】<b>无所得之辩</b>六回合：着心修善如<b>草中火</b>易灭，实相大悲如<b>水中生火</b>无能灭；非常非灭离常断二边；初广后略说四空；破生故言无生——<b>过如法性实际亦空</b>，戏论狂人于宝聚中取水精珠。</p>''')
    emit_range(i_s6, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 乘乘品', CHAIN1),
                             ('sec-2', '贰 幻师大庄严', CHAIN2),
                             ('sec-3', '叁 谁缚谁解', CHAIN3),
                             ('sec-4', '肆 六度与十八空', CHAIN4),
                             ('sec-5', '伍 摩诃衍释名与戒', CHAIN5),
                             ('sec-6', '陆 无所得与四空', CHAIN6)]:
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷四十六）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 46  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷四十六</b>（乘乘品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>般若正说「逐品释」地带：本卷三品连讲<b>大乘</b>——乘乘品（乘于大乘）、无缚无脱品（幻师大庄严）、摩诃衍品（六度与十八空）。上卷问「谁配称摩诃萨」，本卷问「这个大乘怎么乘、乘往哪里」。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：幻师喻与十八空</h3>
    <p>「譬如幻师虽有所施，实无所与」——大庄严、教化、成佛转法轮，一一以幻师喻收尾。摩诃衍品<b>十八空逐空问答</b>是全书空义的目录：每空皆言「非常非灭故，性自尔」，为防堕常断二边。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替四组；论中连环问难标「问·难」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章乘大乘三阶（15 分钟）→ ② 贰章幻师喻（15 分钟）→ ③ 叁章谁缚谁解（15 分钟）→ ④ 肆章十八空选读（15 分钟）→ ⑤ 伍陆章摩诃衍之辩与草火水火喻（25 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">乘大乘三阶</div><div class="sub">大庄严 → 发大庄严 → 乘于大乘</div><div class="tap">点击展开</div></div>
    <div class="back">直布施不能破吾我相名大庄严；破我相入众生空未入法空名发大庄严；因众生空入法空、行六度不见施者受者财物——名乘于大乘。菩萨但有名字，色乃至佛但有名字。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">虽有所施，实无所与</div><div class="sub">幻师喻与不缚不解</div><div class="tap">点击展开</div></div>
    <div class="back">菩萨化作转轮圣王给食与药而为说法——如幻师化作大众，实无有与。凡夫法虚诳故非缚，圣人法毕竟空故非解；烦恼不牵堕为不缚，不以无漏破烦恼为不解——不缚不解而常度众生。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">非常非灭，草火水火</div><div class="sub">十八空防堕二边</div><div class="tap">点击展开</div></div>
    <div class="back">不习空者堕二边：诸法实有则无灭义堕常；以空破有复贵空则堕断灭——离二边中道行空。着心修善如草中火遇水则灭；体实相以大悲行众行如水中生火，无能灭者。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="乘六度而不得六度、不得菩萨、不得受者，用无所得故；菩萨但有名字，色乃至佛但有名字；具足神通从一佛国至一佛国而初无佛国想、无众生想。"><b>问一</b>「乘于大乘」怎么乘？</div>
  <div class="qz" data-a="幻师化作大众须食与食而实无有与；菩萨虽住变化不生著相不自高——诸法相如幻故，庄严、教化、转法轮皆如是观。"><b>问二</b>幻师喻在说什么？</div>
  <div class="qz" data-a="不习空者必堕二边：若诸法实有则无灭义堕常（如出一舍入一舍）；以空破有复贵空则堕断灭——离二边以中道行十八空，以大悲为度众生，故每空皆言非常非灭。"><b>问三</b>十八空后为何都说「非常非灭故」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四十七</b>　摩诃衍品（余）：继六度与十八空之后，三三昧与百八三昧次第广说——大乘行门的完整清单将在卷四十七展开。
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
<div class="credits">生成自 split/46.md 双语对勘版与 split/46.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷四十六（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d46-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d46-trans')}catch(e){}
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
<title>大智度论 · 卷四十六 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第四十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">乘乘品·乘于大乘 — 无缚无脱品·幻师大庄严 — 摩诃衍品·六度与十八空</div>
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
