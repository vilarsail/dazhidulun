#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷三十四 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_34.py split/34.md split/34.notes.md study/34.html

数据：
    split/34.md        原文＋白话逐段对照
    split/34.notes.md  ① 术语　释义……（45 条，本卷实际 45 条）
输出：
    study/34.html      单文件自包含教学页（一卷一页）

卷三十四结构（通读 split/34.md 后手工标注；【经】/【论】交替各十八次，
卷首两个【经】标记带「◎」前缀——解析层统一剥除 ◎；卷中换题
「见一切佛世界义第五十一之余」→「信持无三毒义第五十二」）：
    章壹   信持三世佛法——忆持与信持三差异；过未未有云何可闻
           （三昧·神力·比知）
    章贰   光明普照·三宝音声——放光五时；身光业因缘（猪头鬼喻·七缘）；
           起塔梵福德令得正见
    章叁   盲者得视·三恶道得人身——如意珠喻；我力与业因缘之辩；
           三恶道之辩三回合（佛尚不能何况菩萨）
    章肆   五分法身与诸佛威仪——上说声闻法今杂三乘；威仪身四动止
    章伍   象王视·天衣座·金刚地（本卷重心）——威仪四愿逐条；敬附
           不尽之难；天衣轻重；天衣之辩（敷草 vs 天衣）；金刚之辩
    章陆   出家日成佛·即转法轮——三类成佛相；愿与佛力平等之辩
    章柒   无量僧宝——声闻僧有限（弥勒三会）；异时得四道四例；
           菩萨僧与阿鞞跋致
    章捌   寿命与光明——诸佛寿命表；二种寿命；寿命之辩两回合；
           日出三昧化佛（对声部）；水影薪火二喻
    章玖   无三毒世界·法无灭尽——三不善根与邪毒；无三毒之辩；
           法灭之辩（实相无灭）
    章拾   闻名得度·般若为母——二种佛与六喻；提婆达烙足（缘）；
           九类佛；即时之辩；传名之辩；般若为母（五度如盲）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；重复标记用 find_from「自某块起
向后」查找；回合组止点若落【经】分组标记处用「JING@锚点」语法。
标注取舍（宁保守）：
  · 经九第二引号段（「菩萨作是愿……」）无【经】标记，以 jing_extra 集合
    按经声部渲染；
  · 提婆达烙足整段标「缘」；日出三昧后「从三昧起，告阿难曰」按「对」声部；
  · 他宗问难判定：佛尚不能何况菩萨、金刚亦虚诳云何举佛、法相如是一切
    佛法皆应不灭、常放丈光何以不尽敬附、经言即时不言修道、释迦亦是
    法性生身分何以在世有恶——六处标「问难」；其余多为论主设问。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 默认路径 fallback（与卷三十一/三十二同款，供 apply_fix.py 无参调用）
    _here = os.path.dirname(os.path.abspath(__file__))
    _base = os.path.dirname(_here)
    SRC   = os.path.join(_base, 'split', '34.md')
    NOTES = os.path.join(_base, 'split', '34.notes.md')
    OUT   = os.path.join(_base, 'study', '34.html')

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
    lines = [l.replace('◎', '') for l in lines]   # 本卷经标记带 ◎ 前缀（分段工具残留），统一剥除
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

# ---------------- 2. 语义标注层 ◆ 卷三十四（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：信持三世佛法（4 目）——
CHAIN1 = [
    ('问：已说忆持，何以复说信持', '问曰：上已说十方诸佛所说',
     '承卷三十三末「忆持不忘」而再起一问——答案在三点差异。'),
    ('答：三差异（法·世·利）', '答曰：上说欲忆持十方诸佛',
     '上未明何法故今指十二部经与声闻不闻者；上惟恒河沙世界今兼三世；上惟受持今兼自行化他。'),
    ('问：过未未有，云何可闻', '问曰：十方现在佛所说法',
     '现在可受可持；过去已灭、未来未有，云何可闻？'),
    ('答：三昧·神力·比知', '答曰：此义先已答',
     '观三世诸佛三昧悉见三世闻其说法；外道神仙尚能预闻未来；菩萨力不可思议、陀罗尼力、以今比知。'),
]

# —— 章贰链：光明普照 · 三宝音声（4 目）——
CHAIN2 = [
    ('放光五时：降神·生·成道·转轮·涅槃', '菩萨从兜率天',
     '降神母胎、出生、初成道、转法轮、般涅槃皆放大光明遍照幽冥——说般若时亦尔。'),
    ('问：此是佛力，何以言菩萨', '问曰：此是佛力',
     '答：诸大菩萨能有是力——遍吉、观音、得大势等身出无量光；阿弥陀佛国菩萨常光照十万由旬。'),
    ('问：身光以何业因缘得', '问曰：菩萨身光如是',
     '身业清净故身得庄严——下举七种业因缘。'),
    ('身光七缘：持戒·慈心·念佛', '如《经》说：“有一鬼头似猪',
     '猪头鬼喻：恶口故臭虫从口出、持戒故身有金光；心清净优劣分少光大光光音；然灯施明、慈心、念佛三昧、火一切入、智慧教化——皆身光因缘。'),
]

# —— 章叁链：盲者得视 · 三恶道得人身（5 目）——
CHAIN3 = [
    ('见者如愿：如意珠喻', '菩萨行无碍般若波罗蜜',
     '无碍解脱成佛、或法性生身菩萨（文殊等十住）——众生见者皆得如愿，如如意珠。'),
    ('复次：治眼病·以眼布施', '复次，菩萨从初发意',
     '无量劫治九十六种眼病、以眼布施、智慧破邪见黑闇——云何见菩萨身而不得眼。'),
    ('问：自业得身，何以言我力', '问曰：自以善业因缘',
     '答：不言菩萨业因缘令得，但言菩萨恩力——神通变化说法令修善；发起正见二因缘：外闻正法、内有正念，如种子雨泽。'),
    ('难：佛尚不能尽度，何况菩萨', '问曰：云何能令三恶道',
     '答：心愿欲尔则无过咎，多得解脱故言一切——光中化身入三恶道：狱火灭汤冷、饿鬼饱满、畜生离怖。'),
    ('问：何以但说皆得人身', '问曰：如余经说',
     '答：人中得修大功德亦受福乐，天上多着乐不能修道；菩萨不愿众生但受福乐——愿令得人身趣涅槃。'),
]

# —— 章肆链：五分法身与诸佛威仪（2 目）——
CHAIN4 = [
    ('问：先已说五众道果，何以更说', '问曰：先已说此五众',
     '答：上说但是声闻法（须陀洹至无余涅槃）；今杂说三乘乃至菩提。'),
    ('问：何等是诸佛威仪', '问曰：何等是诸佛威仪',
     '答：威仪名身四动止——象王回身、足离四指轮迹现、举右手安慰、食不着味、言辞柔渜；法身佛一步过恒沙世界。'),
]

# —— 章伍链：象王视 · 天衣座 · 金刚地（10 目，本卷重心）——
CHAIN5 = [
    ('如象王视：举身俱转', '“如象王视”者',
     '身心专一故观则俱转——师子搏撮不改壮势；世世破憍慢不轻众生：佛摩除粪人头顶教令出家。'),
    ('足离地四指：不飞不蹈', '“足离地四指”者',
     '常飞则众生疑怪不归附，足到地则不生敬心——四指不到而轮迹现。'),
    ('难：常放丈光，何以不尽敬附', '问曰：如佛常放丈光',
     '答：积罪无明故生疑——谓是幻师、谓生性自尔、罪重不见佛相；如重病者视名药美食皆谓臭秽。'),
    ('诸天围绕至菩提树：破二魔', '“共四天王，乃至阿迦尼吒',
     '是诸佛常法：欲破结使魔与自在天子魔；诸天世世佐助——逾城时令宫人淳惛而卧捧马足。'),
    ('难：何以但说诸天侍送', '问曰：何以不说刹利',
     '答五义：深林非人行处、人无天眼他心、天贵于人、天能隐身不妨闲静、五比丘舍菩萨而去。'),
    ('天衣为座：草座与天衣', '问曰：如经说：佛敷草',
     '声闻经说敷草，摩诃衍随众生福德所见不同；生身佛把草、法性生身佛天衣为座——林中人奉草，龙神天各以妙衣为座。'),
    ('天衣轻重：从二两到三铢', '四天王衣重二两',
     '六欲天衣递轻至三铢，色界天衣无重相；欲界天衣从树边生如薄冰明净——宝衣敷座坐上成佛。'),
    ('难：何以不说菩萨敷座', '问曰：何以但说诸天敷衣',
     '答：般若有二种说——与声闻菩萨诸天共说、但为十住具足菩萨说；此中合声闻说，故不说菩萨敷座。'),
    ('金刚地：三种解', '问曰：何以故佛四威仪',
     '有人言：实相智慧身地不能举（地是虚诳业报）；有人言：金刚际如莲台直上持坐处；有人言：成道后四威仪处悉金刚。'),
    ('难：金刚亦虚诳，云何举佛', '问曰：金刚亦是众生虚诳',
     '答：金刚于地最坚固无胜，龙王奉献；佛能变金刚四大为虚空——虚空不诳佛智不诳，二事同故能举。'),
]

# —— 章陆链：出家日成佛 · 即转法轮（3 目）——
CHAIN6 = [
    ('三类成佛相：苦行·迟成·不即说法', '或有菩萨，于恶世邪见',
     '释迦食一麻一米六年勤苦；大通惠趺坐十小劫乃成佛；然灯十二年但放光、须扇多留化佛一劫、释迦五十七日不说——皆菩萨发愿之缘。'),
    ('度生有限：憍陈如一人得初道', '有佛度众生有限数',
     '释迦初转法轮憍陈如得初道、八万诸天得法眼净，而无一人得阿罗汉及菩萨道——故愿座上尽得。'),
    ('难：诸佛力等，何以作此愿', '问曰：若一切佛神力',
     '答：菩萨未闻诸佛力等故作愿求极致；然诸佛神力功德平等无异。'),
]

# —— 章柒链：无量僧宝（4 目）——
CHAIN7 = [
    ('声闻为僧：有限有数', '有佛以声闻为僧',
     '释迦千二百五十比丘；弥勒三会九十九亿、九十六亿、九十三亿——故愿无量阿僧祇声闻为僧。'),
    ('异时得四道：四例', '有佛为众生说法',
     '五比丘异日、舍利弗半月、迦叶八日、阿难二十五年至佛涅槃后——皆不一时得四道，故愿一说即得。'),
    ('菩萨为僧：无别菩萨僧', '菩萨所以作此愿者',
     '诸佛多以声闻为僧，弥勒文殊入声闻僧次第坐；有佛纯菩萨僧、有杂（阿弥陀佛国菩萨多声闻少）。'),
    ('初转无得阿鞞跋致者', '有佛初转法轮时',
     '有佛初转法轮无人得不退转——故愿一说法无量人得阿鞞跋致。'),
]

# —— 章捌链：寿命与光明（7 目）——
CHAIN8 = [
    ('诸佛寿命长短表', '诸佛寿命，有长、有短',
     '鞞婆尸八万四千岁、释迦百岁、弥勒八万四千；常光一丈与十里——寿命光明各有长短。'),
    ('二种寿命：真实与为众生', '诸佛寿命、光明，各有二种',
     '隐藏显现、真实为众生；实佛寿不应短——长寿业因缘具足：宿世救一聚落得无量寿，梵天因此生「唯我常住」邪见被破。'),
    ('复次：不杀戒·实相智·佛寿第一', '又不杀生戒，是长寿业因缘',
     '大慈爱彻骨髓常为众生死；实相智真实不诳；一切寿命中佛寿应第一——人生以寿为贵。'),
    ('难：短寿一日能具佛事，何用长为', '问曰：佛虽有长寿业因缘',
     '答：此间阎浮提恶故佛寿应短；余处好故佛寿应长。'),
    ('难：阎浮提是实佛，余处变化乎', '问曰：若然者，菩萨于此',
     '答：此言非也——余处亦言我国是实佛；彼寿一劫者视百岁如一日必起轻慢；《首楞严经》：神通遍照佛与释迦互说是身。'),
    ('日出三昧：化佛作佛事 ★', '汝言：“释迦文佛，以神通力',
     '阿难疑佛短寿不能具足佛事——世尊入日出三昧化无量佛遍十方作佛事；阿难言假令寿一日亦能度尽，何况百岁。'),
    ('水影·薪火二喻', '譬如日出，影现于水',
     '影随水大小久速，琉璃珠山影久住；火燃多少久速异——不可以灭处无火谓多然处亦无；光明长短义亦如是。'),
]

# —— 章玖链：无三毒世界 · 法无灭尽（8 目）——
CHAIN9 = [
    ('问：无三毒世界，佛为何出世', '问曰：若世界无三毒',
     '答：三毒是欲界系不善根；或为纯欲界众生、或清净佛国唯有余习——故愿无三毒及三毒之名。'),
    ('难：愿不必实，无三毒何用佛', '若有人言：如菩萨愿言',
     '难：如度生不尽，无三毒亦应实有三毒不尽；地无大闇则不须日照——答在下文「知三毒实相即是涅槃」。'),
    ('问：众生得何等智慧', '问曰：一切众生得如是智慧',
     '答：世间正见——信布施罪福、今世后世、阿罗汉；正见是无漏智慧根本。'),
    ('邪毒与易度：三毒各二种', '贪欲有二种',
     '贪瞋痴各有邪毒与普通二种——三种邪毒众生难可化度；「无三毒名」指无邪三毒之名。'),
    ('问：法王尚灭度，法云何不灭', '问曰：佛为法王尚自灭度',
     '答：愿事不必实；有为法从因缘生——佛如日明法如余光，但久住无能见灭者，故名不灭。'),
    ('复次：法住长短·薪火相传', '复次，是菩萨见诸佛法住',
     '迦叶佛法住七日、释迦法住千岁——愿令法如得薪之火相传不绝。'),
    ('复次：实相无灭', '复次，诸法实相名为佛法',
     '实法相不生不灭、不断不常、不一不异——如涅槃相，云何有灭。'),
    ('难：法相如是，一切佛法皆应不灭', '问曰：法相如是者',
     '答：实相本无灭；忆想分别取相坏实法相、用二法说故有灭——仰射虚空箭虽不见要必当堕。'),
]

# —— 章拾链：闻名得度 · 般若为母（8 目）——
CHAIN10 = [
    ('难：生值佛世或堕地狱，云何闻名得度', '问曰：有人生值佛世',
     '答：二种佛——为法性生身佛说乃至闻名得度；为化身佛说共佛住亦随业堕狱；如意珠、喜见药、轮王、帝释、梵王、观音六喻。'),
    ('难：佛在世何有五逆饥馑', '问曰：释迦文佛亦是法性生身分',
     '答：佛本誓出恶世以道法度生不为世乐；众生福薄罪重；说涅槃尚遭讥谤——下接提婆达烙足故事。'),
    ('九类佛：草木声·毛孔香·闻名', '复次，佛身无量阿僧祇',
     '或说法、或放光、或神通指心、或现色身、或毛孔出香、或以食与、或但念、或草木声作佛事、或闻名——皆得道。'),
    ('闻名是因缘，非即是得道', '复次，闻名，不但以名',
     '须达长者闻名惊喜诣佛得道；贳夷罗婆罗门直诣佛所——闻名是得道因缘，闻已修道方得度。'),
    ('难：经言「即时」得道', '问曰：此经言“闻诸佛名',
     '答：「即时」非一心中——更无异法闻之；如修慈即修七觉意；熟痈自溃、熟果自落、白㲲易染——福德淳熟者闻名即得。'),
    ('问：谁传此名令彼得闻', '问曰：过如恒河沙等世界',
     '答：佛毛孔放光、光中宝华华上坐佛说法扬名；大菩萨本愿往无佛法处称扬；虚空、诸天、树木、梦中皆得闻——萨陀波仑。'),
    ('问：众行所成，何以但说般若', '问曰：上欲得诸功德',
     '答：经名般若故品品赞般若；般若是诸佛母、般舟三昧为父——母功最重。'),
    ('复次：五度如盲，般若如眼', '复次，如《般若》后品中说',
     '无般若则余五不名波罗蜜：画彩无胶不中用；五度如盲般若如眼、如坏瓶/熟瓶、如无翼/有翼之鸟——般若能成大事。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6 + CHAIN7 + CHAIN8 + CHAIN9 + CHAIN10
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('信持之辩', [
        ('问曰：上已说十方诸佛所说', '已说忆持，何以复说信持？',
         '答：法有指明（十二部经）、时兼三世、利益具足（自行化他）——三点皆进。'),
    ], 'JING@答曰：上说欲忆持十方诸佛'),
    ('过未之辩', [
        ('问曰：十方现在佛所说法', '过已灭未未有，云何可闻？',
         '答：观三世诸佛三昧；外道神仙尚能预闻；陀罗尼力、以今比知。'),
    ], 'JING@答曰：此义先已答'),
    ('身光之辩', [
        ('问曰：此是佛力', '放光是佛力，何以言菩萨？',
         '答：诸大菩萨能有是力——遍吉观音等身出无量光；弥陀国菩萨常光照十万由旬。'),
        ('问曰：菩萨身光如是', '身光本以何业因缘得？',
         '答：身业清净故身得庄严——下举持戒、然灯、慈心、念佛等七缘。'),
    ], 'JING@如《经》说：“有一鬼头似猪'),
    ('三恶道之辩', [
        ('问曰：自以善业因缘', '自业得身，何以言「以我力」？',
         '答：不言菩萨业因缘令得，但言菩萨恩力——神通说法令修善；如种子雨泽，无菩萨无由发起。'),
        ('问曰：云何能令三恶道', '佛尚不能尽度，何况菩萨？',
         '答：心愿欲尔则无过咎；多得解脱故言「一切」——光中化身入三恶道。'),
        ('问曰：如余经说', '余经说生天人中，何以但说得人身？',
         '答：人中得修大功德，天上多着乐不能修道——愿令得人身趣涅槃。'),
    ], 'JING@答曰：于人中得修大功德'),
    ('五众之辩', [
        ('问曰：先已说此五众', '先已说五众道果，何以更说？',
         '答：上说但是声闻法；今杂说三乘乃至阿耨多罗三藐三菩提。'),
    ], 'JING@答曰：上说但是声闻法'),
    ('威仪之辩', [
        ('问曰：何等是诸佛威仪', '何等是诸佛威仪？',
         '答：威仪名身四动止——象王回身、足离四指、举右手安慰、食不着味；法身佛一步过恒沙世界。'),
    ], 'JING@答曰：威仪名“身四动止”'),
    ('天衣之辩', [
        ('问曰：如经说：佛敷草', '经说敷草，云何愿天衣为座？',
         '答：声闻经说敷草，摩诃衍随众生福德所见不同；生身佛把草、法性生身佛天衣为座。'),
        ('问曰：何以但说诸天敷衣', '何以不说菩萨为佛敷座？',
         '答：菩萨无漏福德生故诸天不见；此中般若合声闻说——故不说菩萨敷座。'),
    ], 'JING@答曰：般若波罗蜜有二种'),
    ('金刚之辩', [
        ('问曰：何以故佛四威仪', '四威仪地何以悉为金刚？',
         '答集三解：实相智慧身地不能举／金刚际如莲台直上持坐处／成道后四威仪处悉金刚。'),
        ('问曰：金刚亦是众生虚诳', '金刚亦虚诳，云何能举佛？',
         '答：金刚于地最坚固无胜，龙王奉献；佛变金刚四大为虚空——虚空不诳佛智不诳，二事同故能举。'),
    ], 'JING@又复佛变金刚及四大令为虚空'),
    ('愿力之辩', [
        ('问曰：若一切佛神力', '诸佛力等，何以更作此愿？',
         '答：菩萨未闻诸佛力等故作愿求极致；然诸佛神力功德平等无异。'),
    ], 'JING@答曰：一佛能变作无量阿僧祇身'),
    ('寿命之辩', [
        ('问曰：佛虽有长寿业因缘', '短寿一日能具佛事，何用长为？',
         '答：此间阎浮提恶故佛寿应短；余处好故佛寿应长。'),
        ('问曰：若然者，菩萨于此', '阎浮提是实佛，余处变化乎？',
         '答：此言非也——余处亦言我国是实佛；《首楞严经》：神通遍照佛与释迦互说是身。'),
    ], '汝言：“释迦文佛，以神通力'),
    ('无三毒之辩', [
        ('问曰：若世界无三毒', '无三毒世界，佛为何出世？',
         '答：三毒是欲界系不善根；为纯欲众生、或清净佛国唯有余习——故愿无三毒之名。'),
        ('若有人言：如菩萨愿言', '难：愿不必实，无三毒何用佛？',
         '如度生不尽，无三毒亦应实有不尽；地无大闇不须日照——答在下文：愿众生知三毒实相即涅槃。'),
    ], '复次，有世界，众生分别诸法'),
    ('法灭之辩', [
        ('问曰：佛为法王尚自灭度', '法王尚灭度，法云何不灭？',
         '答：有为法从因缘生——佛如日明法如余光；但久住无能见灭者，故名不灭。'),
        ('问曰：法相如是者', '法相如是，一切佛法皆应不灭？',
         '答：实相本无灭；忆想分别坏实法相、用二法说故有灭——仰射虚空要必当堕。'),
    ], 'JING@答曰：如所言，诸法实相无有灭者'),
    ('闻名之辩', [
        ('问曰：有人生值佛世', '生值佛世尚堕狱，云何闻名得度？',
         '答：二种佛——为法性生身佛说乃至闻名得度；为化身佛说共佛住亦随业堕狱。'),
        ('问曰：释迦文佛亦是法性生身分', '佛在世何有五逆饥馑？',
         '答：本誓出恶世不为世乐；众生福薄罪重；说涅槃尚遭讥谤——下接提婆达烙足。'),
    ], '复次，佛身无量阿僧祇'),
    ('即时之辩', [
        ('问曰：此经言“闻诸佛名', '经言「即时」得道，不言修道？',
         '答：即时非一心中——更无异法闻之；熟痈自溃、熟果自落、白㲲易染。'),
    ], '问曰：过如恒河沙等世界'),
    ('传名之辩', [
        ('问曰：过如恒河沙等世界', '谁传此名令彼得闻？',
         '答：毛孔放光、光中华上坐佛扬名；大菩萨本愿称扬；虚空诸天树木梦中皆得闻。'),
    ], '又如菩萨作愿誓度一切众生'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：云何能令三恶道',             # 难：佛尚不能尽度，何况菩萨
    '问曰：如佛常放丈光',               # 难：神迹显赫，何以不尽敬附
    '问曰：金刚亦是众生虚诳',           # 难：金刚亦虚诳业所成，云何举佛
    '问曰：若世界无三毒',               # 难：无三毒佛为何出世（护世之难）
    '问曰：法相如是者',                 # 难：法相如是，一切佛法皆应不灭
    '问曰：有人生值佛世',               # 难：生值佛世尚堕狱，云何闻名得度（引提婆达等）
    '问曰：释迦文佛亦是法性生身分',     # 难：佛在世何有五逆饥馑
    '问曰：此经言“闻诸佛名',           # 难：经言即时不言修道
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('如提婆达欲令足下有千辐相轮', '云何可度？'),   # 提婆达烙足：佛以至诚言灭其痛，彼反讥讽
]
CUES = ('从三昧起，告阿难曰：',)   # 日出三昧后的阿难对话

PREF_LEADS = {}   # 本卷无序文

QCARD_ANCHORS = []   # 节开篇之问均为回合首问，自动升为问卡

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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 45 条

    # ---- 卷内定位 ----
    i_cap52  = find(blocks, '大智度论释初品中信持无三毒义第五十二')   # 卷中换题
    i_volend = find(blocks, '大智度论卷第三十四')                     # 卷尾
    J = []                                                            # 十八段【经】块
    st = 0
    for _ in range(18):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1

    # 经九第二引号段无【经】标记，按经声部渲染
    jing_extra = {find(blocks, '“菩萨作是愿：')}

    chain_map, n = {}, 0
    for lab, anc, lead in ALL_CHAINS:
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

    caption_set = {i_cap52}

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'      # 偈颂按偈声部
        if o.startswith(CUES): return 'cue'   # 对话引文优先于缘
        if i in story_set: return 'story'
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
        jing_next = False   # 上一块是否为【经】标记（其后的短经文渲染为经文卡）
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
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_next = False; continue
            if i in jing_extra:
                no, lab, note = cmap.get(i, (None, None, ''))
                H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if i in caption_set:
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第三十四 终 ——</div>')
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

    # 卷首题名三行：品题 · 造论者 · 译者（与卷三十六/三十八同款，修复前仅卷中换题入页）
    assert (blocks[0]['orig'].startswith('大智度论释')
            and blocks[1]['orig'].startswith('圣者龙树')
            and blocks[2]['orig'].startswith('后秦龟兹国')), '卷首三行结构异常'
    for k in range(3):
        H.append(f'<div class="caption">{termify(html.escape(blocks[k]["orig"]), TERMS)}</div>')

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 信持三世佛法 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>信持三世佛法</h2>
    <span class="meta">二经 · 四目 · 约{chars(J[0], J[2])}千字</span></div>
    <p class="lead">【经】两句：信持十方三世佛法、闻过未佛法自利利他。【论】承上卷「忆持」再起一问——<b>法有指明、时兼三世、利益具足</b>三点皆进；过去已灭未来未有云何可闻？<b>观三世诸佛三昧</b>、陀罗尼力、以今比知。</p>''')
    emit_range(J[0], J[2] - 1)
    H.append('</section>')

    # —— 贰 光明普照 · 三宝音声 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>光明普照 · 三宝音声</h2>
    <span class="meta">二经 · 四目 · 约{chars(J[2], J[4])}千字</span></div>
    <p class="lead">【经】两句：闇处持光明普照、令无三宝处众生得正见。【论】放光五时（降神·生·成道·转轮·涅槃）；<b>身光七种业因缘</b>——猪头鬼喻：持戒故身光、恶口故臭虫从口出；于无佛法处起塔得梵福德。</p>''')
    emit_range(J[2], J[4] - 1)
    H.append('</section>')

    # —— 叁 盲者得视 · 三恶道得人身 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>盲者得视 · 三恶道得人身</h2>
    <span class="meta">二经 · 五目 · 约{chars(J[4], J[6])}千字</span></div>
    <p class="lead">【经】两句：盲聋狂裸饥渴以我力得愈、三恶趣以我力得人身。【论】见法性生身佛菩萨如<b>如意珠</b>；「以我力」与「自业」之辩——<b>外闻正法、内有正念</b>如种子雨泽；三恶道之辩三回合收于「愿令得人身趣涅槃」。</p>''')
    emit_range(J[4], J[6] - 1)
    H.append('</section>')

    # —— 肆 五分法身与诸佛威仪 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>五分法身与诸佛威仪</h2>
    <span class="meta">二经 · 二目 · 约{chars(J[6], J[8])}千字</span></div>
    <p class="lead">【经】两句：立众生于戒定慧解脱解脱知见、学诸佛威仪。【论】上说声闻法今<b>杂说三乘</b>；威仪名<b>身四动止</b>——象王回身、足离四指轮迹现、举右手安慰、食不着味；法身佛一步过恒沙世界。</p>''')
    emit_range(J[6], J[8] - 1)
    H.append('</section>')

    # —— 伍 象王视 · 天衣座 · 金刚地 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>象王视 · 天衣座 · 金刚地</h2>
    <span class="meta">三经 · 十目 · 约{chars(J[8], J[11])}千字</span></div>
    <p class="lead">【经】三愿：象王视观、足离四指诸天围绕、天衣为座、行住坐卧悉为金刚。【论】威仪四愿逐条释；<b>天衣之辩</b>（声闻经敷草 vs 摩诃衍随众生所见）、<b>天衣轻重</b>从二两到三铢；<b>金刚之辩</b>三解——地是虚诳业报，实相智慧身地不能举。</p>''')
    emit_range(J[8], J[11] - 1)
    H.append('</section>')

    # —— 陆 出家日成佛 · 即转法轮 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>出家日成佛 · 即转法轮</h2>
    <span class="meta">一经 · 三目 · 约{chars(J[11], J[12])}千字</span></div>
    <p class="lead">【经】一愿：出家日即成佛、即日转法轮、座上无量众生得道。【论】三类成佛相——释迦六年<b>食一麻一米</b>、大通惠十小劫、然灯十二年但放光、须扇多留化佛一劫、释迦五十七日不说；<b>愿力之辩</b>：菩萨未闻诸佛力等故作愿，然诸佛功德平等无异。</p>''')
    emit_range(J[11], J[12] - 1)
    H.append('</section>')

    # —— 柒 无量僧宝 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>无量僧宝</h2>
    <span class="meta">二经 · 四目 · 约{chars(J[12], J[14])}千字</span></div>
    <p class="lead">【经】两愿：无量声闻为僧一说尽得阿罗汉、无量菩萨为僧一说得阿鞞跋致。【论】释迦<b>千二百五十比丘</b>、弥勒三会九十九亿；四例「不一时得四道」（五比丘·舍利弗半月·迦叶八日·阿难二十五年）；诸佛多无别<b>菩萨僧</b>。</p>''')
    emit_range(J[12], J[14] - 1)
    H.append('</section>')

    # —— 捌 寿命与光明 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>寿命与光明</h2>
    <span class="meta">一经 · 七目 · 约{chars(J[14], i_cap52)}千字</span></div>
    <p class="lead">【经】一愿：寿命无量光明具足。【论】诸佛寿命表（释迦百岁·弥勒八万四千）；二种寿命——真实与为众生；<b>寿命之辩</b>两回合收于《首楞严经》「神通遍照佛与释迦互说是身」；<b>日出三昧</b>化佛作佛事（阿难对话）；水影薪火二喻。</p>''')
    emit_range(J[14], i_cap52 - 1)
    H.append('</section>')

    # —— 玖 无三毒世界 · 法无灭尽 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>无三毒世界 · 法无灭尽</h2>
    <span class="meta">二经 · 八目 · 约{chars(i_cap52, J[16])}千字</span></div>
    <p class="lead">【经】两愿：世界中无三毒亦无三毒之名、般涅槃后法无灭尽。【论】三不善根是欲界系法，清净佛国唯有余习；<b>无三毒之辩</b>（无三毒何用佛？——知三毒实相即涅槃）；<b>法灭之辩</b>——迦叶法住七日释迦千岁，实相不生不灭，久住无能见灭者故名不灭。</p>''')
    emit_range(i_cap52, J[16] - 1)
    H.append('</section>')

    # —— 拾 闻名得度 · 般若为母 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>闻名得度 · 般若为母</h2>
    <span class="meta">一经 · 八目 · 约{chars(J[16], i_volend)}千字</span></div>
    <p class="lead">【经】一愿：闻名者必得菩提。【论】<b>二种佛</b>——法性生身佛乃至闻名得度，化身佛前共住亦堕狱（提婆达烙足故事）；九类佛度生；<b>「即时」二义</b>；谁传此名——毛孔放光、宝华坐佛；末答<b>般若是诸佛母</b>：五度如盲，般若如眼。</p>''')
    emit_range(J[16], i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 信持三世佛法', CHAIN1),
                             ('sec-2', '贰 光明普照·三宝音声', CHAIN2),
                             ('sec-3', '叁 盲者得视·三恶道得人身', CHAIN3),
                             ('sec-4', '肆 五分法身与诸佛威仪', CHAIN4),
                             ('sec-5', '伍 象王视·天衣座·金刚地', CHAIN5),
                             ('sec-6', '陆 出家日成佛·即转法轮', CHAIN6),
                             ('sec-7', '柒 无量僧宝', CHAIN7),
                             ('sec-8', '捌 寿命与光明', CHAIN8),
                             ('sec-9', '玖 无三毒世界·法无灭尽', CHAIN9),
                             ('sec-10', '拾 闻名得度·般若为母', CHAIN10)]:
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷三十四·初品终）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 34  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十四</b>（见一切佛世界义之余）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷三十三「见一切佛世界义」之余，也是<b>初品释论的收尾</b>（下卷转入逐品释）。经文像一份「成佛愿望清单」：信持三世佛法、光明普照、令得正见、盲聋得愈、三恶道得人身、学佛威仪（象王视·天衣座·金刚地）、出家即成佛、无量僧宝、寿命无量、无三毒世界、法不灭尽、<b>闻名得度</b>——共十八愿。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：愿与难的对答</h3>
    <p>几乎每一愿都有一难：「佛尚不能度尽，何况菩萨」「佛尚灭度，法云何不灭」「金刚亦虚诳，云何举佛」「闻名即得道，谁传此名」——论主的关键武器是<b>二种佛</b>（法性生身／随众生现化）与「<b>愿事不必实</b>」：愿取其极以导行，诸佛功德实平等。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替各十八次，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰速读（10 分钟）→ ② 叁章三恶道之辩（10 分钟）→ ③ <b>伍章威仪四愿＋天衣金刚之辩</b>（20 分钟，本卷重心）→ ④ 陆柒愿力之辩（10 分钟）→ ⑤ 捌章寿命之辩＋日出三昧（15 分钟）→ ⑥ 玖拾：法不灭与闻名得度（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">二种佛，两种得度</div><div class="sub">法性生身 · 随众生现化</div><div class="tap">点击展开</div></div>
    <div class="back">法性生身佛无事不济、无愿不满，故乃至闻名得度；随众生根机示现的化身佛前，共佛住也随业堕狱（提婆达多）。读「闻名得道」要先分清说的是哪种佛——闻名是得道因缘，闻已修道方得度。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">愿事不必实</div><div class="sub">愿取其极，以愿导行</div><div class="tap">点击展开</div></div>
    <div class="back">出家日成佛、一说尽得阿罗汉、法无灭尽：皆是菩萨「愿取其极」。诸佛神力功德平等无异，愿力导行不碍实相；如佛如日明、法如余光——久住无能见灭者，故名不灭。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若是诸佛之母</div><div class="sub">五度如盲，般若如眼</div><div class="tap">点击展开</div></div>
    <div class="back">无般若则五度不名波罗蜜：五度如盲般若如眼、如坏瓶／熟瓶、如无翼／有翼之鸟；般舟三昧为父唯摄持乱心，般若遍观诸法实相——功德大故名为母。本卷收束初品「当学般若波罗蜜」的所以然。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="不言以菩萨业因缘令得，但言菩萨恩力——神通变化说法力令众生修善得人身。发起正见二因缘：一外闻正法、二内有正念；如草木内有种子外有雨泽，若无菩萨，众生虽有业因缘无由发起。"><b>问一</b>众生自以善业得人身，为什么经说「以我力故」？</div>
  <div class="qz" data-a="声闻经中说敷草；摩诃衍经随众生福德多少所见不同（或见敷草、或见天綩綖）；生身佛把草树下、法性生身佛以天衣为座——林中人见则奉草，时诸龙神天各以妙衣为座。"><b>问二</b>佛敷草成道，何以愿「天衣为座」？</div>
  <div class="qz" data-a="「即时」非一心中，而是更无异法闻之——如修慈即修七觉意（从慈起已即修，中间不杂余法）。福德淳熟者如熟痈自溃、熟果自落、新净白㲲易受色，闻名即得道；且闻名是得道因缘，闻已修道方得度。"><b>问三</b>「闻佛名即时得道」的「即时」是什么意思？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十五</b>　初品释论至此收束，转入逐品释：释<b>报应品</b>第二与<b>习相应品</b>第三之一——「菩萨但有字，不见故不着」，业报与习应般若的开场。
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
<div class="credits">生成自 split/34.md 双语对勘版与 split/34.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十四（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d34-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d34-trans')}catch(e){}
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
<title>大智度论 · 卷三十四 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第三十四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">信持三世佛法 — 光明普照 — 三恶道得人身 — 诸佛威仪 — 天衣座·金刚地 — 出家日成佛 — 无量僧宝 — 寿命光明 — 无三毒世界 — 闻名得度</div>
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
