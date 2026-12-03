#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十二 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_12.py split/12.md split/12.notes.md study/12.html

数据：
    split/12.md        原文＋白话逐段对照
    split/12.notes.md  ① 术语　释义……（39 条）
输出：
    study/12.html      单文件自包含教学页（一卷一页）

卷十二结构（通读 split/12.md 后手工标注）：
    章壹  到彼岸之义——云何名檀波罗蜜满；不到彼岸（舍利弗乞眼退道）、
          复次四说（成办·悭河·有无·魔檀佛檀）、《毒蛇喻经》缚筏渡河
    章贰  二乘何不名波罗蜜——名同实异；尽施不求报、不可尽（金刚涂宝）、
          众生佛法无量故施无量
    章叁  云何名具足满——一切能舍平等心施；初发心至菩提树下；七住雨宝供佛；
          化六道皆令发心；结业生身与法身二种身
    章肆  结业生身檀满与法身檀满——须提拏太子·萨婆达王·月光太子；
          六牙白象；迦频阇罗鸟；一顷化身雨宝
    章伍  三施·三事·福田——物恭敬法三施；信心财物福田三事；
          施物清净从心得福；福田二种（阿输伽王以土上佛）；酒醉璎珞
    章陆  无所舍法·叠之辩——出世间檀无相故无所舍；「有名故有实」十一回合：
          名实→心生→三种有→极微→微尘无分→十方分→分破空→观空→美色喻→十八空
    章柒  无我之辩——施人不可得；云何我不可得（六识）；谁分别谁受罪福之难；
          俱有难·二鬼争尸；四句求我相；神非常自在色相；中阴蜡印喻；
          身见生故谓有神；一灯然一灯·名色受罪福
    章捌  布施生六波罗蜜——檀生檀（下中上三等本生）、施生戒（提婆达蛇偈·
          文殊欢喜丸）、施生忍、施生精进（能施太子入海求如意珠）、
          施生禅（喜见转轮圣王）、施生般若

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅两处卷级适配：
    ① voice_of 中「故事区间内的多行偈颂」仍按偈声部渲染（提婆达蛇偈）；
    ② 术语断言按本卷实际 39 条（模板默认 ≥40）。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    HERE_DIR = os.path.dirname(os.path.abspath(__file__))
    BASE = os.path.dirname(HERE_DIR)
    SRC = os.path.join(BASE, 'split', '12.md')
    NOTES = os.path.join(BASE, 'split', '12.notes.md')
    OUT = os.path.join(BASE, 'study', '12.html')

# ---------------- 1. 解析正文块（与模板一致） ----------------
PUNCT_TURN = '。？！；：”'

def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段。
    只在对话轮换处切——问曰：/答曰： 须居段首，或紧邻句末标点。"""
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
    # —— 段尾悬「问曰：/答曰：」并入下一段段首，否则切分后产生孤立标记块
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

# ---------------- 2. 语义标注层 ◆ 卷十二（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：到彼岸之义（3 目）——
CHAIN1 = [
    ('到彼岸：渡布施河', '答曰：“檀”义，如上说',
     '「檀」义如上卷已说；波罗（彼岸）蜜（到）——渡布施河得到彼岸。反观「不到彼岸」：舍利弗六十劫行施，乞眼者得眼嫌臭唾弃，遂退失菩萨道。'),
    ('复次四说：成办·悭河·有无·魔佛', '复次，于事成办',
     '于事成办亦名到彼岸（天竺俗法）；此岸名悭贪、彼岸名佛道、檀为河中；有无见名此岸、破见智慧名彼岸；末判魔檀（结使贼夺、忧恼怖畏）与佛檀（清净无怖、直到佛道）。'),
    # （锚点仅 5 字：第 7 字即术语角标⑦，须截在其前）
    ('毒蛇喻结证：三轮清净到彼岸', '此六波罗蜜',
     '《毒蛇喻经》连环比喻——四蛇是四大、五拔刀贼是五众、空聚是六情、大河是爱、筏是八正道；布施若存「我与、彼受、施财」三碍则堕魔境界，三轮清净方到彼岸。'),
]

# —— 章贰链：二乘何不名波罗蜜（4 目）——
CHAIN2 = [
    ('答：名同而实异', '答曰：阿罗汉、辟支佛渡彼岸',
     '二乘以生死为此岸、涅槃为彼岸，却不能渡「檀」之彼岸——不能一切物、一切时、一切种布施，设施亦无大心大悲；菩萨知施不生不灭、为一切众生故施。'),
    ('复次：尽施不求果报', '复次，有人言：一切物',
     '一说：一切物、一切种内外物尽以布施、不求果报，如是布施名檀波罗蜜。'),
    ('不可尽故：金刚涂宝喻', '复次，不可尽故',
     '所施物毕竟空如涅槃相，故施报不可尽——如仙人以金刚磨涂藏宝之石令不可破；菩萨以涅槃实相智慧磨涂布施。'),
    ('众生·佛法无量故施无量', '复次，菩萨为一切众生故布施',
     '众生数不可尽故施不可尽；为佛法故施，佛法无量无边故施亦无量——以此结证二乘不名波罗蜜。'),
]

# —— 章叁链：具足满（5 目）——
CHAIN3 = [
    ('答：一切能舍·平等心施', '答曰：如先说，菩萨能一切布施',
     '内外大小、着不着、用不用一切能舍；不简贵贱人畜、平等心施、施不求报，又得施实相；不择时无昼夜冬夏，乃至头目髓脑施而无吝。'),
    ('复次：初发心至菩提树下', '复次，有人言：菩萨从初发心',
     '又一说：从初发心乃至菩提树下三十四心，中间一切布施皆名具足满。'),
    ('七住菩萨：雨宝供佛', '复次，七住菩萨',
     '七住得诸法实相智慧，分一身作无数身、雨七宝华香幡盖、化作大灯如须弥山，供养十方佛及菩萨僧。'),
    ('化六道皆令发心', '复次，是菩萨于一切十方',
     '饿鬼雨饮食、畜生除怖畏、地狱火灭汤冷、人中贫富各得其欢、欲天施妙宝法乐、色天以禅法娱乐——皆令发阿耨多罗三藐三菩提心，乃至十住。'),
    ('二种身：结业生身与法身', '复次，菩萨有二种身',
     '结业生身与法身，二种身中檀满方名具足——由此开出下章「结业生身」「法身」两问。'),
]

# —— 章肆链：结业生身与法身檀满（2 目）——
CHAIN4 = [
    ('结业生身檀满', '答曰：未得法身',
     '未得法身、结使未尽，能以头目髓脑、国财妻子内外所有尽施而心不动转——须提拏太子施子妻、萨婆达王自缚送新王、月光太子破骨出髓三证。'),
    ('法身檀满：一顷化身雨宝', '复次，法身菩萨，一时之顷',
     '法身菩萨一顷化无数身供佛、化无量财宝给众生、随一切上中下声普为说法，乃至坐菩提树下——前白象与鸟兽二喻即其示现。'),
]

# —— 章伍链：三施·三事·福田（5 目）——
CHAIN5 = [
    ('三种施：物·恭敬·法', '复次，檀有三种',
     '物施（珍宝衣食头目髓脑）、恭敬施（信心礼拜迎送赞绕）、法施（论议讲说除疑授戒）——三施满名檀波罗蜜满。'),
    ('三事生檀：信·财·田', '复次，三事因缘生檀',
     '信心清净、财物、福田三事生檀；心有怜愍、恭敬、怜愍恭敬三种——施贫畜为怜愍、施佛及法身菩萨为恭敬、施老病贫乏阿罗汉为双运。'),
    ('施物清净·从心得福', '施物清净，非盗非劫',
     '非盗非劫、以时施、不求名闻利养；功德或从心、或从田、或从妙物——第一从心：四等心、念佛三昧、以身施虎。'),
    ('福田二种：怜愍·恭敬', '福田有二种',
     '怜愍福田生怜愍心、恭敬福田生恭敬心——如阿输伽王以土上佛。'),
    ('物施一例：酒醉璎珞', '复次，物施中，如一女人',
     '酒醉女人误以七宝璎珞布施迦叶佛塔，以福德故生三十三天——心虽浊乱，施福不失。'),
]

# —— 章陆链：无所舍法（1 目）——
CHAIN6 = [
    ('出世间檀无相故无所舍', '答曰：檀有二种',
     '檀分出世间与不出世间；出世间檀无相故无所舍——财物过未空、现在无定法；舍财不倚功德则憍慢爱结不生；世间人能舍财不能舍施，出世间人财施俱舍。'),
]

# —— 章捌链：布施生六波罗蜜（6 目）——
CHAIN8 = [
    ('檀生檀：下中上三等', '云何布施生檀波罗蜜',
     '饮食粗物软心施为下、衣服宝物为中、头目血肉国财妻子为上——释迦本生：光明王·陶师·长者女（下），长者子衣施起塔·国王宝盖·长者房舍（中），仙人投山·喜见菩萨以身为灯（上）。'),
    ('施生戒：贫为恶源', '云何菩萨布施生尸罗波罗蜜',
     '不布施故贫穷，贫穷故劫盗杀生邪淫妄语——十不善道多以贫起；施则五尘充足无所乏短，能遮破戒。'),
    ('施生忍：受者逆骂', '云何布施生羼提波罗蜜',
     '受者逆骂、大求索、不时索——自念「我自为故，云何生瞋」；不忍则所施不净，如白象浴已还以土坌身。'),
    ('施生精进：能施太子求珠', '云何布施生毗梨耶波罗蜜',
     '初发心功德未大、物不足故勤求财法；下接能施太子入海求如意珠的长篇本生——身施金翅鸟、盲人陀舍引海、龙宫得珠、雨宝充足阎浮提。'),
    ('施生禅：除盖入定', '如是等，名为菩萨布施生精进',
     '布施除悭贪，因此行一心渐除五盖是名为禅（此段兼结上精进）；喜见转轮圣王七宝殿中金楼银床次第入四禅、行慈悲喜舍三昧。'),
    ('施生般若：分别因果', '云何菩萨布施生般若波罗蜜',
     '知布施必有果报不疑，破邪见无明；分别持戒破戒瞋慈布施所生龙、金翅、夜叉诸趣果报，及人中施饮食衣舍桥池园林所得——末归三事不可得之实相。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN8)

# 嵌套辩诤回合：三组大辩论
ROUND_GROUPS = [
    ('叠之辩', [
        ('问曰：三事和合，故名为檀', '有名故有实？',
         '难：有名则有叠法，叠有长短粗细、有色有因缘、有作有破有果报——人得之喜、失之忧，云何言施物不可得？（下段续难）'),
        ('答曰：汝言有名故有', '名有二种：实与不实',
         '答：朱利草不盗不劫而名为贼、兔角龟毛但有其名——叠如林、军、木人，因缘会故有，不应求叠真实。'),
        ('心生有二因缘', '从不实亦能生心',
         '梦、水月、夜见杌树谓为人——缘不定，不应「心生故便是有」。'),
        ('复次，“有”，有三种', '相待有·假名有·法有',
         '长短彼此相待有名无实；酪四事合故假名有酪——叠亦如是。'),
        # （锚点截在角标㉕前：「有极微」后即 ㉕）
        ('复次，有极微', '毛分垒成叠',
         '极微→毛分→毛→毳→缕→叠→衣：因缘层层垒成，散则层层俱无。'),
        ('问曰：亦不必一切物', '微尘无分，云何可破？',
         '难：微尘至细无分、无分故无和合。答：至微无实强为之名——粗细相待，细复有细。'),
        ('复次，若有极微色，则有十方分', '有分则非极微',
         '有十方分不名极微、无十方分不名为色；有虚空分齐亦可分——极微不成。'),
        ('复次，若有极微，是中有色', '分破空',
         '推求微尘不可得；经言色粗细内外总观无常无我，不言有微尘。'),
        ('复有观空', '观空：随心而转',
         '坐禅人观叠或作地水火风（十一切入观）；佛于水上敷尼师坛坐——水中有地分故即成实地。'),
        ('复次，如一美色', '美丑在心，外无定',
         '淫人见净、不净观人见秽、妒妇憎恶、行人得道——好丑在心；观空亦如是。'),
        # （锚点截在角标㉘前：「十八空」后即 ㉘）
        ('复次，是叠中有十八空', '十八空·决定不可得',
         '叠具十八空相故观之便空——种种因缘，财物空决定不可得。'),
    ], '云何施人不可得'),
    ('无我之辩', [
        ('问曰：若施者不可得', '无施者，何有行檀？',
         '难：施者既不可得，云何有菩萨行檀波罗蜜？答：如屋如车，名字故有。'),
        ('问曰：云何我不可得', '六识之外无我',
         '答：六识所缘皆空无我、生灭不自在；无为法中亦不计我——若强有我，应有第七识识我，而今不尔。'),
        ('问曰：何以识无我', '谁分别？谁受罪福？',
         '难：各于自身生计我；识念念灭谁分别青黄赤白；罪福谁随谁受、谁解脱？（下段续难：故知有我）'),
        ('答曰：此俱有难', '习气故计我·兔角马角',
         '答：于他身生计我者亦可反难；五众缘生计我是习气故；神有无未了何问彼我——如问兔角答似马角。'),
        ('复次，有时于他身生我', '二鬼争尸，全身尽换',
         '二鬼争尸尽换其身——「我今定有身耶？为无身耶？」诸比丘言：此人自知无我，易可得度。'),
    ], '复次，是我实性'),
    ('神相之辩', [
        ('复次，是我实性', '四句求我相皆不可得',
         '常无常、自在不自在、作不作、色非色——若有相则有法，我今无相则知无我。'),
        ('问曰：我虽常故不可杀', '杀身有罪否？',
         '难：灵魂杀不死，杀身则有罪。答：毗尼自杀无杀罪——罪福从恼他益他生。'),
        ('若神常者，不应死', '常则无死生',
         '死名此处失、生名彼处出；神常遍满五道，云何有死生？'),
        ('若神常者，亦应不受苦乐', '常则如虚空',
         '苦来则忧、乐至则喜，为忧喜所变则非常；常应如虚空雨不能湿、热不能干。'),
        ('如是等种种因缘，可知神非常相', '非常亦非断',
         '若神无常，二事俱灭堕断灭边——无受罪福者、不须断结：故神非无常。'),
        ('若神自在相、作相者', '自在则应随欲皆得',
         '所欲更不得、不欲更得；谁当好乐而更得苦——神不自在、不自作。'),
        ('若神不自在、不自作者', '我即六识，更无异事',
         '是为无神相；言我者即是六识。'),
        ('复次，若不作者', '阎罗问罪：非不自作？',
         '阎罗王问「谁使汝作此罪」，答「是我自作」——故知非不自作。'),
        ('若神色相者', '神在心中如芥子？',
         '外道谓神如芥子麦豆、半寸一寸——一切色四大所造故无常，神若色亦无常。'),
        ('问曰：身有二种', '细身是神？',
         '难：粗身无常、细身是神世世入五道。答：细身不可得——五藏四体一一处求皆不可得。'),
        ('问曰：此细身微细', '神通见细身？',
         '难：细身唯神通圣人得见。答：与无无异——中阴如蜡印印泥，成坏一时无前后。'),
        ('佛言：“一切色众', '神非色相亦非无色',
         '佛言一切色皆悉无常；四众及无为亦不计神——神非无色相。'),
        ('如是天地间', '结：身见生故谓有神',
         '十二入和合生六识，三事和合名触；无明力故身见生，身见生故谓有神——见苦谛时即断。'),
        ('汝先言：“若内无神', '答二难：念力·灯谷',
         '色识念念灭能分别青黄——念力利故能知；罪福谁受——如一灯然一灯、谷子地水三缘，结使断故得解脱。'),
        ('复次，是名色和合', '名色受罪福',
         '名色和合假名为人；如车载物，一一推之竟无车实，然车受载物之名。'),
        ('如是种种因缘，神不可得', '总结：三事俱不可得',
         '神即是施者，受者亦如是——财物、施人、受人三事俱不可得。'),
    ], '如是种种因缘，神不可得'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：三事和合，故名为檀',   # 叠之辩起难（说一切有部立场）
    '问曰：亦不必一切物',         # 微尘无分之难
    '问曰：若施者不可得',         # 空则无行之难
    '问曰：何以识无我',           # 神我论者之难
    '问曰：我虽常故不可杀',       # 神常者之难
    '问曰：身有二种',             # 细身是神之难
    '问曰：此细身微细',           # 神通见细身之难
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如《佛说毒蛇喻经》中', '以是故名到彼岸'),                   # 毒蛇喻（含对照释）
    ('复次，有时于他身生我', '不可以有彼此故谓有我'),             # 二鬼争尸
    ('复有观空', '观空亦如是'),                                   # 观空·水上敷坐·美色四观
    ('如须提拏太子', '是为结业生身行檀波罗蜜满'),                 # 三太子本生
    ('云何法身菩萨行檀波罗蜜满', '当知此为法身菩萨'),             # 六牙白象
    ('有时阎浮提人，不知礼敬', '当知是为法身菩萨'),               # 迦频阇罗鸟
    ('如释迦牟尼佛初发心时', '是为菩萨上布施'),                   # 下中上三等本生
    ('如提婆达', '虾蟆终不到汝边'),                               # 蛇·虾蟆·龟（含偈）
    ('如文殊师利', '是为布施生尸罗波罗蜜'),                       # 文殊欢喜丸
    ('如释迦文尼佛本身，作大医王', '常尔不绝'),                   # 能施太子入海求珠
    ('如说喜见转轮圣王', '是为菩萨布施生禅波罗蜜'),               # 喜见转轮圣王
]
CUES = ()

# 卷十二无序言，无序内插注
PREF_LEADS = {}

# 手工问卡（节开篇之问；回合内「问曰」起头的回合首块自动成卡）
QCARD_ANCHORS = ['问曰：若施于诸法']

# ---------------- 3. 定位（与模板一致） ----------------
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

# ---------------- 4. 渲染（与模板一致） ----------------
def mark_inline(t):
    t = re.sub(r'^(复次，|又如|更有人言，?)', r'<span class="fu">\1</span>', t, count=1)
    def _mk(m):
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
    kind = ' nan' if is_nan else ''          # kind 自带前导空格，勿拼成 v-qnan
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
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card_html(b):
    inner = termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 39, f'注释解析异常: {len(TERMS)}'   # 卷十二注释 39 条（模板默认 40）

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论释初品中檀波罗蜜')   # ①前截断
    i_bigq1  = find(blocks, '问曰：云何名檀波罗蜜满')     # 章壹大问
    i_bigq2  = find(blocks, '问曰：阿罗汉、辟支佛')       # 章贰大问
    i_bigq3  = find(blocks, '问曰：云何名“具足满”')       # 章叁大问
    i_bigq4  = find(blocks, '问曰：檀名舍财')             # 章陆大问
    i_sec4   = find(blocks, '问曰：云何名结业生身檀波罗蜜满')  # 章肆起点
    i_sec5   = find(blocks, '复次，檀有三种')             # 章伍起点
    i_sec7   = find(blocks, '云何施人不可得')             # 章柒起点（叠之辩组末）
    i_sec8   = find(blocks, '复次，若菩萨行檀波罗蜜，能生六波罗蜜')  # 章捌起点
    i_volend = find(blocks, '大智度论卷第十二')

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN8:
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
            round_spans.append((s, en, gname, lab, lead, k + 1))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'      # 故事区间内的偈颂仍按偈声部（蛇偈）
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or chain_map
        lr = [r for r in round_spans if s <= r[0] <= e]
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False
        open_stack = []   # 已开启回合的 lr 索引（关闭检查针对已开回合本身）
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
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_next = False
                continue
            if i == i_title or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第十二':
                H.append('<div class="caption">—— 大智度论卷第十二 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b))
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

    def bigq_html(qb):
        qtxt = qb['orig'].replace('问曰：', '', 1)
        qtr = qb['trans'] or ''
        return (f'<div class="bigq"><span class="bq-tag">问</span>'
                f'<p>{termify(html.escape(qtxt), TERMS)}</p>'
                f'<p class="trans">{html.escape(qtr)}</p></div>')

    # —— 壹 到彼岸之义 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>到彼岸之义 · 渡布施河</h2>
    <span class="meta">三目 · 约{chars(0, i_bigq2 - 1)}千字</span></div>
    <p class="lead">承上卷法施之余，先问「<b>云何名檀波罗蜜满</b>」——渡布施河得到彼岸。再问「不到彼岸」：舍利弗六十劫行施，乞眼者得眼嫌臭唾弃，遂退失菩萨道。复次四说（成办·悭河·有无·魔檀佛檀），末以《毒蛇喻经》<b>缚筏渡河</b>的连环比喻收束：布施存「我与、彼受、施财」三碍则堕魔境界，三轮清净方到彼岸。</p>''')
    emit_range(0, i_bigq1 - 1)
    H.append(bigq_html(blocks[i_bigq1]))
    emit_range(i_bigq1 + 1, i_bigq2 - 1)
    H.append('</section>')

    # —— 贰 二乘何不名波罗蜜 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>二乘何不名波罗蜜</h2>
    <span class="meta">四目 · 约{chars(i_bigq2, i_bigq3 - 1)}千字</span></div>
    <p class="lead">阿罗汉、辟支佛也能到彼岸，何以不名波罗蜜？——答曰<b>名同而实异</b>：不能一切物、一切时、一切种布施，设施无大心大悲。复次三说铺开：尽施不求果报；所施毕竟空故<b>不可尽</b>（金刚涂宝喻）；众生、佛法无量故施亦无量——末句结证二乘不名。</p>''')
    H.append(bigq_html(blocks[i_bigq2]))
    emit_range(i_bigq2 + 1, i_bigq3 - 1)
    H.append('</section>')

    # —— 叁 云何名具足满 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>云何名「具足满」</h2>
    <span class="meta">五目 · 约{chars(i_bigq3, i_sec4 - 1)}千字</span></div>
    <p class="lead">具足满的标准：<b>一切能舍、平等心施、施不求报、又得施实相</b>；不择时、无吝悔，乃至头目髓脑。复次诸说铺开——从初发心到菩提树下三十四心；七住菩萨分身雨宝供佛；化六道（饿鬼·畜生·地狱·人·欲天·色天）皆令发心；末以<b>「结业生身与法身」二种身</b>分出下章两问。</p>''')
    H.append(bigq_html(blocks[i_bigq3]))
    emit_range(i_bigq3 + 1, i_sec4 - 1)
    H.append('</section>')

    # —— 肆 结业生身与法身檀满 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>结业生身檀满与法身檀满</h2>
    <span class="meta">二目 · 约{chars(i_sec4, i_sec5 - 1)}千字</span></div>
    <p class="lead">结业生身檀满：<b>头目髓脑、国财妻子尽施而心不动转</b>——须提拏太子施子及妻、萨婆达王自缚送新王、月光太子破骨出髓三证。法身檀满：六牙白象忍猎者拔牙、迦频阇罗鸟定长幼化禽兽——「虽曰象身，用心如是」；一顷化无数身、雨宝供佛、普为说法。</p>''')
    emit_range(i_sec4, i_sec5 - 1)
    H.append('</section>')

    # —— 伍 三施 · 三事 · 福田 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>三施 · 三事 · 福田</h2>
    <span class="meta">五目 · 约{chars(i_sec5, i_bigq4 - 1)}千字</span></div>
    <p class="lead">檀的三分法：<b>物施·恭敬施·法施</b>；生檀的三事：<b>信心清净·财物·福田</b>；心三种（怜愍·恭敬·双运）、福田二种（怜愍·恭敬）——阿输伽王以土上佛；末以酒醉女人误施璎珞生三十三天作结：心虽浊乱，施福不失。</p>''')
    emit_range(i_sec5, i_bigq4 - 1)
    H.append('</section>')

    # —— 陆 无所舍法 · 叠之辩 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>无所舍法 · 叠之辩</h2>
    <span class="meta">十一回合 · 约{chars(i_bigq4, i_sec7 - 1)}千字</span></div>
    <p class="lead">经言「以无所舍法具足檀波罗蜜」——檀名舍财，何言无所舍？答：<b>出世间檀无相故无所舍</b>。于是引出全书著名的「叠（布）之辩」：难者以<b>「有名故有实」</b>层层设防（名实→心生→三种有→极微→微尘无分），论主以<b>分破空、观空、美色喻、十八空</b>层层破之——财物空，决定不可得。</p>''')
    H.append(bigq_html(blocks[i_bigq4]))
    emit_range(i_bigq4 + 1, i_sec7 - 1)
    H.append('</section>')

    # —— 柒 无我之辩 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>无我之辩 · 施者受者俱不可得</h2>
    <span class="meta">二十一回合 · 约{chars(i_sec7, i_sec8 - 1)}千字</span></div>
    <p class="lead">物既不可得，施者、受者可得乎？——「云何施人不可得」起，答曰<b>名字故有</b>；再彻究「我不可得」：六识缘法皆空无我。难者连问（谁分别青黄？谁受罪福？），论主以俱有难、<b>二鬼争尸</b>、四句求相、常·自在·色相一一破之，结归「<b>身见生故谓有神</b>」；末答「谁受苦乐」——如一灯然一灯、名色受罪福而人受其名。三事俱不可得，是名檀波罗蜜具足满。</p>''')
    emit_range(i_sec7, i_sec8 - 1)
    H.append('</section>')

    # —— 捌 布施生六波罗蜜 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>布施生六波罗蜜</h2>
    <span class="meta">六目 · 约{chars(i_sec8, i_volend)}千字</span></div>
    <p class="lead">最后一层：行檀能生六度——<b>檀生檀</b>（下中上三等本生）、<b>施生戒</b>（贫为恶源：蛇虾蟆龟偈·文殊欢喜丸）、<b>施生忍</b>（受者逆骂）、<b>施生精进</b>（能施太子入海求如意珠的长篇本生）、<b>施生禅</b>（喜见转轮圣王四禅四三昧）、<b>施生般若</b>（分别布施因果）。本卷故事最密处，可当「本生选读」。</p>''')
    emit_range(i_sec8, i_volend - 1)
    H.append('</section>')

    emit_range(i_volend, len(blocks) - 1)

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 到彼岸·渡布施河', CHAIN1),
                             ('sec-2', '贰 二乘何不名波罗蜜', CHAIN2),
                             ('sec-3', '叁 具足满', CHAIN3),
                             ('sec-4', '肆 结业生身与法身檀满', CHAIN4),
                             ('sec-5', '伍 三施·三事·福田', CHAIN5),
                             ('sec-6', '陆 无所舍法·叠之辩（十一回合）', CHAIN6),
                             ('sec-7', '柒 无我之辩（二十一回合）', []),
                             ('sec-8', '捌 布施生六波罗蜜', CHAIN8)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷十二已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十二）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 12  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十二</b>（檀波罗蜜法施之余 · 施生六度）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷十一出「檀波罗蜜」四品（义·赞·相·法施），本卷是<b>「法施之余」的续释</b>——专答三问：<b>云何名檀波罗蜜满？</b>二乘到彼岸何以不名？<b>云何名具足满？</b>末尾「布施生六波罗蜜」为下文尸罗等五度开路。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：两场大辩论 + 密集本生</h3>
    <p><b>叠之辩</b>（「有名故有实」？布是实有吗——相待有·假名有·法有三种有）与<b>无我之辩</b>（谁分别青黄？谁受罪福？）是全书论辩最密集的段落之一；六牙白象、二鬼争尸、能施太子入海求如意珠、喜见转轮圣王——本卷故事密度居全书前茅。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷故事极多：<b>绿色「缘」段可当本生故事读</b>，紫色「偈」段是蛇虾蟆龟的四句偈。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰叁快读（15 分钟）→ ② 肆本生故事精读（15 分钟，白象必读）→ ③ 陆叠之辩精读（20 分钟）→ ④ 柒无我之辩选读（<b>二鬼争尸</b>必读）→ ⑤ 捌施生六度选读（能施太子）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">三碍堕魔境，三轮清净到彼岸</div><div class="sub">毒蛇喻 · 魔檀与佛檀</div><div class="tap">点击展开</div></div>
    <div class="back">渡布施河得到彼岸；此岸名悭贪、彼岸名佛道、檀为河中。布施若存「我与、彼受、所施财」三碍，堕魔境界、未离众难；三种清净无此三碍，得到彼岸，为诸佛所赞——是名檀波罗蜜。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三事不可得</div><div class="sub">财物 · 施者 · 受者</div><div class="tap">点击展开</div></div>
    <div class="back">叠由因缘和合故有，如林、如军、如车载物——分分推之毕竟空；「有」有三种：相待有、假名有、法有，叠是假名有。佛说三事不可得，为破凡夫妄见，实无所破——诸法从本已来毕竟空故。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无我而罪福不失</div><div class="sub">如一灯更然一灯</div><div class="tap">点击展开</div></div>
    <div class="back">死时从此五阴相续生五阴，如一灯更然一灯；身、业不可断，结使可断——结使断故虽有无常识，亦名得解脱。无明故缚、智慧故解，「我」无所用；如车载物，名色受罪福而人受其名。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="乞眼者得眼后嫌臭唾弃、以脚蹋之，舍利弗思惟「如此弊人等难可度也！不如自调早脱生死」，于菩萨道退、回向小乘——如渡河未到而还，名为不到彼岸。"><b>问一</b>舍利弗六十劫行檀，何以名「不到彼岸」？</div>
  <div class="qz" data-a="名有实有不实（朱利草非贼、兔角龟毛但有名）；「有」有三种——相待有（长短彼此）、假名有（酪四事合故）、法有；叠是假名有，因缘会故有、散故无。"><b>问二</b>论主以哪三种「有」破「叠实有」？叠属于哪一种？</div>
  <div class="qz" data-a="名同而实异：二乘不能一切物、一切时、一切种布施，设施无大心大悲；菩萨所施毕竟空不可尽、为众生为佛法故施无量——故二乘虽到彼岸不名波罗蜜。"><b>问三</b>阿罗汉、辟支佛亦能到彼岸，何以不名波罗蜜？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十三</b>　「尸罗波罗蜜义第二十一」——经云「罪、不罪不可得故，应具足尸罗波罗蜜」。尸罗（秦言性善）：好行善道、不自放逸，受戒不受戒行善皆名尸罗；戒之大、戒之相、戒之美，下卷依次铺开。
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
<div class="credits">生成自 split/12.md 双语对勘版与 split/12.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十二（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d12-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d12-trans')}catch(e){}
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
<title>大智度论 · 卷十二 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十二：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">到彼岸之义 — 二乘不名波罗蜜 — 具足满 — 结业生身与法身 — 三施福田 — 叠之辩 — 无我之辩 — 布施生六度</div>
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
