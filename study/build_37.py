#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 问答体古文教学页生成模板（以《大智度论》卷一为完整工作样例）

用法：
    python3 build_template.py <原文双语md> <词语注释md> <输出html>
    例：python3 build_template.py split/1.md split/1.notes.md study/1.html

输入格式（双语对勘 markdown）：
    原文段（一段一行；偈颂为多行块）
    （允许空行）
    > 白话译文
    词语注释 md：`① 术语　释义……`（编号与正文中行内角标对应）

每处理一部新文本需要重写的四处（均已用「◆ 每卷重写」标出）：
    1. 语义标注层：CHAIN / ROUND_GROUPS / STORIES / PREF_LEADS / NANnan
    2. 页面文案层：INTRO_HTML / OUTRO_HTML / 副标题等
    3. 全书地图：VOL_TITLES / ZONES / HERE（当前卷号）
    4. main() 中的卷内锚点（章节边界、经文 lemma、小节切分）
机械解析、渲染、CSS、JS 无需改动。

粒度铁律：本模板一次只生成**一卷**的页面。多卷任务 = 逐卷复制本模板、
逐卷生成 study/N.html（语义层可外置为 study/sem_N.json，一卷一个），
最后另写 study/index.html 目录页——绝不把多卷渲染进同一个输出文件。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 默认路径 fallback（与卷三十一/三十二同款，供 apply_fix.py 无参调用）
    _here = os.path.dirname(os.path.abspath(__file__))
    _base = os.path.dirname(_here)
    SRC   = os.path.join(_base, 'split', '37.md')
    NOTES = os.path.join(_base, 'split', '37.notes.md')
    OUT   = os.path.join(_base, 'study', '37.html')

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

# ---------------- 2. 语义标注层 ◆ 卷三十七（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 本卷为〈习相应品〉第三之余下半：【经】/【论】交替各 19 次；
# 逐项排空「与萨婆若合」的戏论（三世·五众·六度·十力·佛与菩提），
# 再说不习二边、不为佛法神通故行，末以五功德果报与「空相应第一」收束。

# —— 壹 链：萨婆若不与三世合（8 目）——
CHAIN1 = [
    ('经：萨婆若不与三世合', '不与过去世合',   # 锚点截于角标③前
     '经：萨婆若不与过去世合、不与未来世合、不与现在世合——三世不可见故。'),
    ('释曰：三世虚妄，实法不合', '释曰：菩萨行般若波罗蜜',
     '过去世虚妄、萨婆若实法；过去世生灭、萨婆若非生灭——求觅不可得，何况说合。'),
    ('复次：以时故有三世', '复次，以时故说有三世',
     '以时假名故说三世；「时」义如卷一「一时」中说。'),
    ('复次：真金不与弊铁同相', '复次，萨婆若是十方三世',
     '萨婆若是诸佛真实智慧，三世从凡夫虚妄生——如真金不与弊铁同相。'),
    ('难：随喜品念诸佛，云何不合', '问曰：如〈随喜品〉中说',
     '难：〈随喜品〉令念过去现在诸佛萨婆若——答：着心取相念萨婆若，不名回向；如杂毒食，初香后损。'),
    ('难：我当得萨婆若，岂非与未来合', '问曰：菩萨亦念',
     '难：自念「我当得萨婆若」岂非与未来合？——答：时节未至因缘未会；如明当服苏今已忆臭；迦栴延弟子「贵家女」之喻。'),
    ('问：余法甚多，何以但说萨婆若', '问曰：余法甚多',
     '答：萨婆若是菩萨所归趣，深心欲得，于三世中求索故。'),
    ('问：何以不于有为无为求', '问曰：何以不于有为',
     '答：后当说一切法中求。'),
]

# —— 贰 链：色受六度皆不合（7 目）——
CHAIN2 = [
    ('经：色受六入不与萨婆若合', '色不与萨婆若合',
     '经：色不与萨婆若合（色不可见故），受想行识、眼乃至意、色尘乃至法尘亦如是。'),
    ('问：何以但说五众十二入', '问曰：何以但说五众',
     '答：应当说，或诵者忘失——众界入缘是「田」，垢净随种皆生；菩萨结使已薄故不说垢。'),
    ('释：萨婆若三世中不可得', '如色等事中不应有萨婆若合',
     '萨婆若三世中不可得，色等事中亦不可得——皆是因缘和合，无有定性。'),
    ('经：檀乃至八圣道不与合', '般若波罗蜜，檀波罗蜜',
     '经：檀波罗蜜乃至般若波罗蜜、四念处乃至八圣道分，皆不与萨婆若合——不可见故。'),
    ('问：六度出世法，云何不合', '问曰：五众等是世间法',
     '答：六度分世间出世间二种——为世间檀说不与合，出世间檀应与合；漏结未尽亦不合；六度空故何况合。'),
    ('问：三十七品趣涅槃，云何不合', '问曰：是六波罗蜜',
     '答：三十七品是二乘法，但为涅槃；菩萨为佛道，是故不合。'),
    ('问：摩诃衍品亦是菩萨道', '问曰：〈摩诃衍品〉中',
     '答：有菩萨以着心行三十七品，多回向涅槃，是故佛说不合。'),
]

# —— 叁 链：佛与菩提亦不合（8 目）——
CHAIN3 = [
    ('经：十力十八不共法不与合', '十八不共法不可见故',
     '经：佛十力乃至十八不共法不与萨婆若合——不可见故。'),
    ('释：三种十力——行·忆想·佛心所得', '释曰：是十力乃至十八不共法',
     '十力等有三种：菩萨所行渐渐修习、佛所得而菩萨忆想求之、佛心所得——前二不合，第三未得，是故不合。'),
    ('复次：空故不可见，不可见故不合', '复次，空故不可见',
     '空故不可见，不可见故不合——经中反复言「不可见故」由此。'),
    ('经：佛与菩提亦不与合', '佛不与萨婆若合',
     '经：佛不与萨婆若合、萨婆若不与佛合；菩提不与萨婆若合、萨婆若不与菩提合。'),
    ('问：佛及菩提已证果，云何不合', '问曰：菩萨及菩萨法',
     '答：佛是人萨婆若是法——人是假名、法是因缘；得萨婆若故名佛，和合因缘生，不得言先后。'),
    ('问：菩提无上道，云何不合', '问曰：佛是人故可不与合',
     '答：十力智为菩提、第十一如实智名萨婆若，二智不得一心中生；菩萨所忆想之菩提虚妄未实，云何与合。'),
    ('复次：佛自说不合因缘', '复次，此经中，佛自说',
     '论主指经：佛自说不合之因缘，即下文「佛即是萨婆若」。'),
    ('经：佛即是萨婆若 ★', '“何以故？佛即是萨婆若',
     '经：佛即是萨婆若、萨婆若即是佛；菩提即是萨婆若——本来一体，何须言合。'),
]

# —— 肆 链：不习色有无 · 离二边中道（8 目）——
CHAIN4 = [
    ('经：不习色有无·常无常……', '不习色有、不习色无',
     '经：不习色有无、常无常、苦乐、我无我、寂灭非寂灭、空非空、相无相、作无作——八双不二。'),
    ('经：行不行亦不念', '是菩萨摩诃萨行般若波罗蜜时',
     '经：不作是念「我行、不行、非行非不行般若波罗蜜」。'),
    ('释：世间着二见——有·无', '释曰：若菩萨观五众非有',
     '顺生死流者多著有，逆生死流者多着无；我见多者著有，邪见多者着无——爱多著有见，见多着无见。'),
    ('狭道深水大火喻 ★', '如是等众生著有见、无见',
     '二见破中道：如人行狭道，一边深水一边大火，二边俱死——著有着无，二事俱失。'),
    ('破常：五众常则无罪福', '复次，是五众若常',
     '若五众常则无生灭无罪福，世间如涅槃不坏相——现见死亡啼哭、草木雕落，谁当信者。'),
    ('破断：无常亦不可得', '如是等种种因缘，如是五众',
     '无常破常，不应以无常为是——念念皆灭则六情不能取六尘，因缘果报无从成立。'),
    ('释：五众寂灭', '“五众寂灭”者，因缘生故',
     '因缘生故无性，无性故寂灭如涅槃；三毒炽然、无常火然、分别计相——皆不寂灭。'),
    ('结：行不行亦不着', '若菩萨摩诃萨能如是离二边',
     '离二边行中道，「行般若」亦不着（菩萨与般若俱不可得），「不行」亦不着——二俱过故。'),
]

# —— 伍 链：不为佛法故行般若（3 目）——
CHAIN5 = [
    ('经：不为六度乃至实际故行般若', '不为般若波罗蜜故行般若波罗蜜',
     '经：不为六度、不退转、净佛土、十力四无畏、十八空、如法性实际故行般若——不坏诸法相故。'),
    ('问：不为佛法故行，更行何法', '问曰：六波罗蜜乃至如、法性',
     '答：佛自说「诸法无有破坏者」——不坏诸法相，不分别是檀是悭乃至是三界是实际。'),
    ('复次：对治着心——如梦如幻', '复次，有菩萨于此善法',
     '有菩萨于善法深心系着，系着故能生罪——故说六度乃至实际皆空如梦如幻，莫生着。'),
]

# —— 陆 链：不为神通故行般若（7 目）——
CHAIN6 = [
    ('经：不为五神通故行般若', '不为如意神通',
     '经：不为如意神通、天耳、他心、宿命、天眼、漏尽故行般若——尚不见般若，何况神通。'),
    ('问：禅波罗蜜已说，何以重说', '问曰：先说“禅波罗蜜”中',
     '答：彼总相说此别相说；五神通广能利生——无通如鸟无两翼、健人无器杖、树无华果、枯渠无水。'),
    ('问：佛何以言莫为神通故行', '问曰：若尔者，佛何以言',
     '答：多有无方便菩萨得五神通便轻余菩萨心生憍高——于般若诸佛之母尚不着，何况神通。'),
    ('经：不作是念我以神通供养诸佛', '行般若波罗蜜，不作是念',
     '经：不作「我以如意通飞到东方供养恒河沙诸佛」等念，亦能度无量阿僧祇众生。'),
    ('释：先说其名，今说功用', '释曰：先虽说五神通名',
     '先虽说五神通名，今此中说其功用与应持之心。'),
    ('问：何以不作供养十方诸佛之念', '问曰：菩萨何以故不作是念',
     '答：已拔我见根本、摧破憍慢山、善修三解脱门——佛身虽妙如热金丸不可手触；断法爱故无咎。'),
    ('往生品预告：化度三恶趣', '菩萨得是五神通，为供养',
     '得五神通为供养诸佛故变无量身，于十方三恶趣中度无量众生——如〈往生品〉中说。'),
]

# —— 柒 链：五功德果报（12 目）——
CHAIN7 = [
    ('经：恶魔不得便·诸佛拥护·五利', '恶魔不能得其便',
     '经：恶魔不得其便、世间众事随意、恒河沙诸佛拥护不堕二乘、诸天拥护无碍、重罪现世轻受——用普慈加众生故。'),
    ('问：魔是欲界主，云何不得便', '问曰：魔是欲界主',
     '答：诸佛大天拥护；毕竟自相空故一切法不着——如人身不疮，卧毒屑中毒亦不入。'),
    ('世间众事如意：治生作井造塔', '世间众事者，资生所须',
     '治生谐偶、种莳果树、旷路作井、安立客舍，乃至造塔大施说法——皆得如意。'),
    ('问：佛心平等，何以偏念', '问曰：十方诸佛心等',
     '答：智慧功德大故法应念之，以劝进余人；入空无相无作以佛念故不堕——如鱼子，母念故得生。'),
    ('诸大天拥护·不乐世乐', '“诸大天拥护”者，不欲令失',
     '诸天效佛念故拥护；又见菩萨不乐世乐、唯为教化住世间，知其尊贵故念。'),
    ('重罪现世轻受：重囚·王子·铁器浮沉 ★', '“所有重罪”者，先世重罪',
     '应入地狱之重罪现世轻受——如重囚得护受鞭杖而已、王子轻罚、铁器中空故在水能浮。'),
    ('问：般若力与慈力', '问曰：先言“行般若波罗蜜故',
     '答：恶魔不得便、佛念、重罪轻受是般若力；众事如意、诸天拥护是大慈力——缘众生是慈，缘法是般若。'),
    ('经：疾得陀罗尼·常值诸佛', '疾得诸陀罗尼门',
     '经：疾得诸陀罗尼门诸三昧门，在所生处常值诸佛，乃至菩提初不离见佛。'),
    ('释：心柔软·智慧利故疾得', '释曰：“陀罗尼、三昧门”',
     '福德故心柔软、深般若故智慧心利——故疾得；除佛母般若外一切不爱着，故生处常值佛。'),
    ('业果例：斗诤淫欲瞋痴所感', '如人常喜斗诤',
     '常喜斗诤生还活地狱、淫欲多常受胞胎、瞋恚多生毒兽、愚痴如灯蛾赴火——爱敬佛与般若者常值诸佛。'),
    ('毗婆尸佛王师恶口，九十一劫堕畜生 ★', '复次，如先“菩萨愿见诸佛”中说',
     '王师婆罗门虽见佛僧而恶口毁呰——经九十一劫堕畜生中：一世见佛，更不复值。'),
    ('问：果报事，云何说相应', '问曰：此是果报事',
     '答：般若相应故值佛，或时果中说因；相应有二——心相应与应菩萨行（生好处值佛常闻法）。'),
]

# —— 捌 链：合等戏论皆舍（5 目）——
CHAIN8 = [
    ('经：不作是念合不合等不等', '若合若不合、若等若不等',
     '经：不作是念「有法与法若合若不合、若等若不等」——不见是法与余法有合不等。'),
    ('释：二指四方喻——不合多故', '释曰：一切法，无有法与法共合',
     '诸法无少分合——譬如二指有四方，一方合三方不合；不合多故，何以不名为不合。'),
    ('问：有合处故名合，云何不合', '问曰：以有合处故名为合',
     '答：合处是「指分」非指，二指相近假名为合；色香味触中但触有合力；性异不名合。'),
    ('释：等——一相；不等——别相', '“等”者，一切法一相故名',
     '皆是空无我相、不生不灭相故名「等」；各各别相故名「不等」——菩萨俱不见，自性空故。'),
    ('问：不说相应竟，何以赞叹', '问曰：何以不说相应竟',
     '答：听者厌懈，故佛赞叹果报功德，闻者心得悦乐。'),
]

# —— 玖 链：法性五义（16 目）——
CHAIN9 = [
    ('经：我当疾得法性？非得相故', '我当疾得法性',
     '经：不作是念「我当疾得法性若不得」——法性非得相故；亦无迟无久。'),
    ('释：法性——正观故解', '释曰：“法性”者，诸法实相',
     '除无明结使以清净实观得诸法本性名法性——众生邪观故缚，正观故解。'),
    ('经：不见有法出法性', '不见有法出法性',
     '经：不见有法出法性者——如是习应，是名与般若相应。'),
    ('释：阴云覆虚空，除则现', '释曰：无明等诸烦恼',
     '无明入一切法故失自性；圣人除却无明，实性还现——如阴云覆虚空，除云则净性现。'),
    ('经：不作是念法性分别诸法', '法性分别诸法',
     '经：不作是念「法性分别诸法」。'),
    ('问：云何着法性·法性空云何分别', '问曰：何以故不作是念',
     '答：着法性贵法性便生结使故不作是念；证法性灭烦恼后心清净——随法性者善，不随者不善。'),
    ('答：婆蹉梵志——三善三恶·十善十恶 ★', '答曰：得是法性，灭无明',
     '婆蹉问天地间有善恶否——佛言有：贪欲是恶除贪是善乃至邪见是恶除邪见是善；能如实分别是入法性得道。'),
    ('经：不作是念是法能得法性', '是法能得法性',
     '经：不作是念「是法能得法性若不得」——不见有法可作获取法性之工具。'),
    ('释：行八圣道得涅槃名得法性', '释曰：云何“得法性”',
     '行八圣道得诸法实相（涅槃）名得法性；般若与法性二法无异，皆毕竟空——云何以空得空。'),
    ('经：法性不与空合', '法性不与空合',
     '经：法性不与空合，空不与法性合——如是习应，是名与般若相应。'),
    ('释：行空得法性，缘法性得空', '释曰：菩萨不观法性是空',
     '行空得法性、缘法性得空，二者无异——是二毕竟空故。'),
    ('经：十八界不与空合——第一相应', '眼界不与空合',
     '经：眼界乃至意识界不与空合——是空相应名为第一相应。'),
    ('释：眼是有，空是无', '释曰：眼界不与空合、空不与眼界合者',
     '眼是有空是无，空有云何合；散灭是眼眼则空，空无眼名——空亦不分别眼空非眼空。'),
    ('问：何以但说十八界', '问曰：此中何以不说五众',
     '答：应说或诵写者忘失；说十八界则摄一切法——应闻十八界得度者但说十八界。'),
    ('问：何以名为第一相应', '问曰：何以名为第一相应',
     '答：空是十方诸佛深奥之藏，唯一涅槃门更无余门，能破诸邪见戏论——不可坏故名第一。'),
    ('复次：佛自说第一因缘', '复次，佛自说第一因缘',
     '论主引出下文经文：佛自说「第一」之因缘。'),
]

# —— 拾 链：空相应第一 · 不受记（18 目）——
CHAIN10 = [
    ('经：空行菩萨不堕二乘地', '空行菩萨摩诃萨',
     '经：空行菩萨不堕声闻辟支佛地，能净佛土成就众生疾得菩提；诸相应中般若相应最第一。'),
    ('经：不作是念我当受记', '是菩萨摩诃萨，亦不作是念',
     '经：不作「我与般若相应，诸佛当授我记、我当净佛土、得菩提转法轮」之念。'),
    ('经：不见众生故行般若', '菩萨摩诃萨不见众生故',
     '经：不见众生故行般若——众生不受、空、不可得、离故；习空能生大慈大悲，不生六恶心。'),
    ('释：但空堕二乘，不可得空不堕', '释曰：“不堕声闻、辟支佛地”者',
     '空有二种：但空堕二乘地，不可得空无处可堕；无方便空堕、有方便空不堕；本有深悲心入空则不堕。'),
    ('净佛世界：众生行善，佛土庄严', '“能净佛世界、成就众生”者',
     '菩萨住空相应中教化众生行十善道——不杀故寿命长、不盗故佛土丰乐：众生行善则佛土庄严。'),
    ('问：教化即净土，何以别说', '问曰：教化众生则佛土净',
     '答：众生行善要须菩萨行愿回向方便力——如牛力挽车，要须御者乃到所至处。'),
    ('问：空·般若·无相无作三相应差别', '问曰：先说“空相应”',
     '答：般若空与非般若空——先言空相应恐堕「一切空」，故说般若波罗蜜空；空则无相、无相则无作，一体三名。'),
    ('答：最尊·最胜·最妙', '答曰：有二种空：一者、般若空',
     '最上故言「尊」，破有故言「胜」，得此不复乐余名「妙」——如众生中佛无上、法中涅槃无上。'),
    ('问：如受记无异，云何不受记', '问曰：若能行如是空相应',
     '答：新行道菩萨肉身未得无生法忍、未得般舟三昧，但以智慧力深入空——佛赞故言「如受记无异」。'),
    ('问：第一无上，云何不与受记', '问曰：如此说相应，第一无上',
     '答：余功德方便禅定未集；恐闻现前受记或生憍慢——赞叹以劝进其心；利根如受记，钝根近受记。'),
    ('利益：离苦与乐·三乐·三乘', '令众生常安隐、得涅槃',
     '利益有二种离苦与乐、三种天乐人乐涅槃乐、离三界入三乘——无量阿僧祇利益众生。'),
    ('不求功报：如地利物而不求', '世人有大功勋，则生憍心',
     '世人立功求报则为不净；菩萨无我心无憍慢——如地虽利物功重，不求其报。'),
    ('问：何等法出法性', '问曰：何等法出法性',
     '答：佛说「行般若波罗蜜者」——行者即菩萨、知者见者即众生，法性中众生变为法性。'),
    ('释：不受神·众生空·不可得·离', '菩萨“不受众生”者，不受神',
     '不受神但有虚妄计我；众生法无所有故空；实智求索不可得；一切法自相离——如火离热相。'),
    ('忆本愿故生大慈大悲', '菩萨行是众生空、法空',
     '深入空相应忆本愿度生；见众生于空事中种种生着——「我虽知是事，余者不知」，故生大慈大悲。'),
    ('不破六波罗蜜：拔六恶根本', '亦能常不生破六波罗蜜法',
     '初发心以六恶杂行故六度不增长；知诸法相拔六恶根本——着我着受者取相着财物，虽施不清净。'),
    ('问：不见檀，云何行布施', '问曰：若不见我，不见世间乐',
     '难：不见我亦应不见檀，云何行施？——答：以清净空心布施，众生须故施与。'),
    ('答：小儿土金银喻 ★', '答曰：是菩萨虽不见布施',
     '如小儿以土为金银，长者知非真而随意与，竟无所与——余五度亦如是；破悭而不破檀。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6 + CHAIN7 + CHAIN8 + CHAIN9 + CHAIN10
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('随喜之难', [
        ('问曰：如〈随喜品〉中说', '随喜品令念诸佛，云何不合？',
         '答：着心取相念萨婆若不名回向——如杂毒食，初虽香美后不便身。'),
        ('问曰：菩萨亦念', '自念我当得萨婆若，岂非与未来合？',
         '答：时节未至因缘未会——如明当服苏今已忆臭；贵家女之喻不如法。'),
    ], '问曰：余法甚多'),
    ('六度之辩', [
        ('问曰：五众等是世间法', '六度出世法，云何不合？',
         '答：六度分世间出世间——为世间檀说不与合；漏结未尽不合；六度空故何况合。'),
        ('问曰：是六波罗蜜', '三十七品趣涅槃，云何不合？',
         '答：三十七品是二乘法但为涅槃；菩萨为佛道，是故不合。'),
        ('问曰：〈摩诃衍品〉中', '摩诃衍品亦是菩萨道，云何不合？',
         '答：有菩萨以着心行三十七品多回向涅槃——故佛说不合。'),
    ], '十八不共法不可见故'),
    ('佛菩提之辩', [
        ('问曰：菩萨及菩萨法', '佛及菩提已证果位，云何不合？',
         '答：佛是假名、法是因缘；得萨婆若故名佛——和合因缘生，不得言先后。'),
        ('问曰：佛是人故可不与合', '菩提无上道，云何不合？',
         '答：十力智为菩提、如实智名萨婆若，二智不一心生；忆想之菩提虚妄未实。'),
    ], '复次，此经中，佛自说'),
    ('神通之辩', [
        ('问曰：先说“禅波罗蜜”中', '禅波罗蜜已说，何以重说？',
         '答：彼总相此别相；无通如鸟无两翼、健人无器杖、树无华果、枯渠无水。'),
        ('问曰：若尔者，佛何以言', '佛何以言莫为神通故行？',
         '答：无方便者得通憍高轻余菩萨——于佛母般若尚不着，何况神通。'),
    ], 'JING@答曰：多有无方便菩萨'),
    ('神通功用之辩', [
        ('问曰：菩萨何以故不作是念', '供养诸佛是大功德，何以不作是念？',
         '答：已拔我见摧破憍慢山——佛身虽妙如热金丸不可手触；断法爱故无咎。'),
    ], '菩萨得是五神通，为供养'),
    ('五利之辩', [
        ('问曰：魔是欲界主', '魔是欲界主，云何不得便？',
         '答：佛天拥护；毕竟自相空故不着——身不疮者卧毒屑中毒亦不入。'),
        ('问曰：十方诸佛心等', '佛心平等，何以偏念是菩萨？',
         '答：法应念之以劝进余人；入三解脱门以佛念故不堕——鱼子，母念故得生。'),
        ('问曰：先言“行般若波罗蜜故', '既言般若力，何以又言普慈？',
         '答：魔不得便、佛念、重罪轻受是般若力；众事如意、天拥护是大慈力。'),
    ], 'JING@答曰：能生无量福'),
    ('指合之辩', [
        ('问曰：以有合处故名为合', '有合处故名合，云何说不合？',
         '答：合处是指分非指，二指相近假名为合；色香味触但触有合；性异不名合。'),
    ], '“等”者，一切法一相故名'),
    ('法性之辩', [
        ('问曰：何以故不作是念', '着法性贵法性，有何不可？',
         '答：着法性故生诸结使——故不作「法性分别诸法」之念。'),
        ('问曰：若法性空，一相无相', '法性空无相，云何分别诸法？',
         '答：证法性灭烦恼心清净——随法性者善不随者不善；婆蹉梵志三善三恶之问。'),
    ], 'JING@答曰：得是法性，灭无明'),
    ('十八界之辩', [
        ('问曰：此中何以不说五众', '何以但说十八界？',
         '答：应说或诵写者忘失；说十八界则摄一切法——应机得度故。'),
        ('问曰：何以名为第一相应', '何以名为第一相应？',
         '答：空是诸佛深奥之藏、唯一涅槃门，能破邪见戏论不可坏——故名第一。'),
    ], '复次，佛自说第一因缘'),
    ('净土之辩', [
        ('问曰：教化众生则佛土净', '教化即净土，何以别说？',
         '答：要须菩萨行愿回向方便力——如牛力挽车，要须御者。'),
    ], '问曰：先说“空相应”'),
    ('受记之辩', [
        ('问曰：若能行如是空相应', '如受记无异，云何不受记？',
         '答：新行道未得无生法忍般舟三昧，但以智慧力深入空——三种受记：得·如·近。'),
        ('问曰：如此说相应，第一无上', '第一无上，云何不与受记？',
         '答：余功德方便禅定未集；恐生憍慢——赞叹以劝进其心。'),
    ], '令众生常安隐、得涅槃'),
    ('行施之辩', [
        ('问曰：若不见我，不见世间乐', '不见檀，云何行布施？',
         '答：以清净空心布施——小儿以土为金银，长者随意与，竟无所与。'),
    ], '以是故，虽同空，破悭而不破檀'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）——本卷问曰多为论主自设，仅五处真为难词
NANnan = {
    '问曰：如〈随喜品〉中说',       # 难：引〈随喜品〉念诸佛功德回向，反难「不与三世合」
    '问曰：菩萨亦念',               # 难：自念「我当得萨婆若」岂非与未来合
    '问曰：以有合处故名为合',       # 指「有合处」反攻论主：有合处何以说不合
    '问曰：若法性空，一相无相',     # 以「法性空云何分别」逼出矛盾
    '问曰：若不见我，不见世间乐',   # 归谬：不见檀云何行布施
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('复次，如先“菩萨愿见诸佛”中说', '九十一劫堕畜生中'),   # 毗婆尸佛王师恶口堕畜生
]
CUES = ()

PREF_LEADS = {}   # 本卷无序文

QCARD_ANCHORS = []   # 本卷经文皆为断言非问；问卡全部由回合首问自动生成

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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 47 条（①—㊻）

    # ---- 卷内定位 ----
    i_volend = find(blocks, '大智度论卷第三十七')
    # 非紧跟【经】标记的经文续块（前块已消费 jing_next）→ 经声部
    jing_extra = {find(blocks, a) for a in (
        '不习色有、不习色无',
        '是菩萨摩诃萨行般若波罗蜜时',
        '“如是习应，是名与般若波罗蜜相应',
        '是菩萨摩诃萨，亦不作是念',
        '菩萨摩诃萨不见众生故')}

    chain_map, n = {}, 0
    for lab, anc, lead in ALL_CHAINS:
        n += 1
        chain_map[find(blocks, anc)] = (n, lab, lead)
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        if gend.startswith('JING@'):
            a = find(blocks, gend[5:])
            e = find_from(blocks, '【经】', a + 1)
        else:
            e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s2 = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            assert en > s2, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s2, en, gname, lab, lead, k + 1))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s2, e2 = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s2, e2 + 1):
            story_set.add(x)

    # 小问卡：回合首问（本卷无经问大问卡）
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    caption_set = {0, 1, 2}   # 卷题·造论者·译者

    def voice_of(i, b):
        o = b['orig']
        if i in jing_extra: return 'jing'
        if o.startswith(CUES): return 'cue'
        if i in story_set: return 'story'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s2, e2, cmap=None):
        cmap = cmap or chain_map
        lr = [r for r in round_spans if s2 <= r[0] <= e2]
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False
        open_stack = []
        for i in range(s2, e2 + 1):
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
            if i in qcard_set:
                H.append(qcard_html(b, cmap.get(i)))
                jing_next = False
                continue
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            if jing_next:
                jing_next = False
                if i in cmap:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                    continue
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    H.append(seg_html(b, 'jing'))
                continue
            if i in caption_set:
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第三十七 终 ——</div>')
                continue
            v = voice_of(i, b)
            no, lab, note = cmap.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    def chars(a, b2):
        return sum(len(blocks[k]['orig']) for k in range(a, b2)) // 1000

    SEC_STARTS = [find(blocks, '不与过去世合') - 1,                   # 壹（截于角标③前）
                  find(blocks, '色不与萨婆若合') - 1,                # 贰
                  find(blocks, '十八不共法不可见故') - 1,            # 叁
                  find(blocks, '不习色有、不习色无'),                # 肆
                  find(blocks, '不为般若波罗蜜故行般若波罗蜜') - 1,  # 伍
                  find(blocks, '不为如意神通') - 1,                  # 陆
                  find(blocks, '恶魔不能得其便') - 1,                # 柒
                  find(blocks, '若合若不合、若等若不等') - 1,      # 捌
                  find(blocks, '我当疾得法性') - 1,                  # 玖
                  find(blocks, '空行菩萨摩诃萨') - 1]                # 拾
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'大节起点非单调: {a} >= {b2}（节界锚点撞到前文，请改锚）'
    SEC_ENDS = SEC_STARTS[1:] + [i_volend + 1]   # 排他端点（emit_range 内 -1）

    SECTIONS = [
        ('sec-1', '壹', '萨婆若不与三世合', CHAIN1,
         '【经】萨婆若不与过去、未来、现在世合——<b>三世不可见故</b>。【论】三世虚妄如真金不与弊铁同相；<b>随喜之难</b>二回合（着心取相如杂毒食／「我当得萨婆若」——明当服苏今已忆臭、贵家女喻）。'),
        ('sec-2', '贰', '色受六度皆不合', CHAIN2,
         '【经】色不与萨婆若合（不可见故）、檀乃至八圣道不与合。【论】事·垢·净之辨（田定能生物随种皆生）；<b>六度之辩</b>三回合——六度分世间出世间、三十七品是二乘法但为涅槃、着心回向涅槃故不合。'),
        ('sec-3', '叁', '佛与菩提亦不合', CHAIN3,
         '【经】十力十八不共法不与合；佛与菩提亦不与合。【论】三种十力（菩萨所行·忆想分别·佛心所得）；佛是假名、法是因缘；菩提与萨婆若<b>二智不一心生</b>；经结——<b>佛即是萨婆若</b>，一体何须言合。'),
        ('sec-4', '肆', '不习色有无 · 离二边中道', CHAIN4,
         '【经】不习色有无、常无常、苦乐、我无我乃至作无作——八双不二；行不行亦不念。【论】二见破中道——<b>狭道深水大火喻</b>，二边俱死；破常亦破断（念念灭则六情不取六尘）；行不行亦不着。'),
        ('sec-5', '伍', '不为佛法故行般若', CHAIN5,
         '【经】不为六度、不退转、净佛土、十力四无畏、十八空、如法性实际故行般若。【论】<b>不坏诸法相</b>故，不分别是檀是悭乃至是实际；对治深心系着——如梦如幻，莫生着。'),
        ('sec-6', '陆', '不为神通故行般若', CHAIN6,
         '【经】不为五神通故行般若；不作「我以神通供养诸佛」之念。【论】<b>神通之辩</b>——重说之由（鸟翼·器杖·华果·枯渠四喻）、无方便得通憍高；<b>热金丸不可手触</b>——已拔我见、善修三解脱门。'),
        ('sec-7', '柒', '五功德果报', CHAIN7,
         '【经】恶魔不得便、世间众事随意、诸佛拥护、诸天拥护、重罪现世轻受；疾得陀罗尼、生处常值诸佛。【论】<b>五利之辩</b>三回合——不疮喻、鱼子喻（母念故得生）、重囚王子铁器浮沉喻；般若力与慈力之分；<b>毗婆尸佛王师恶口九十一劫堕畜生</b>。'),
        ('sec-8', '捌', '合等戏论皆舍', CHAIN8,
         '【经】不作是念「有法与法若合若不合、若等若不等」。【论】<b>指合之辩</b>——二指四方，一方合三方不合，不合多故；等者一切法一相，不等者各各别相；赞叹果报为悦乐听众。'),
        ('sec-9', '玖', '法性五义', CHAIN9,
         '【经】法性非得相、无有法出法性、法性不分别诸法、不见是法能得法性、法性不与空合；十八界不与空合——<b>第一相应</b>。【论】阴云覆虚空喻；<b>婆蹉梵志</b>三善三恶十善十恶；空是诸佛深奥之藏、唯一涅槃门。'),
        ('sec-10', '拾', '空相应第一 · 不受记', CHAIN10,
         '【经】空行菩萨不堕二乘、不念受记、不见众生故行般若。【论】<b>但空堕二乘、不可得空不堕</b>；牛力挽车要须御者；三种受记（得·如·近）；不求功报如地；<b>小儿土金银喻</b>——破悭而不破檀。'),
    ]
    emit_range(0, SEC_STARTS[0] - 1)   # 卷题·造论者·译者
    for (sid, num, title, chs, lead), st, en in zip(SECTIONS, SEC_STARTS, SEC_ENDS):
        nch = len(chs)
        H.append(f'''<section class="chapter" id="{sid}">
    <div class="ch-head"><span class="num">{num}</span><h2>{title}</h2>
    <span class="meta">{nch} 目 · 约{chars(st, en)}千字</span></div>
    <p class="lead">{lead}</p>''')
        emit_range(st, en - 1)
        H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for (sid, num, title, chs, lead) in SECTIONS:
        sec_links += f'<a class="ol-sec" href="#{sid}">{num} {title}</a>'
        if chs:
            sec_links += chain_links(chs, off)
            off += len(chs)
    sec_links += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    assert off == CHAIN_TOTAL, '侧栏链条数与 CHAIN_TOTAL 不符'
    H.append(FOOT_HTML.replace('OL_SECS', sec_links))
    html_out = ''.join(H)
    open(OUT, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

# ---------------- 5. 页面模板（文案 ◆ 每卷重写；CSS/JS 保持不动） ----------------
VOL_TITLES = ['序·缘起义','如是我闻总说','住王舍城','菩萨义','摩诃萨埵','十喻','佛土愿','放光','放光(余)','十方菩萨来',
 '舍利弗因缘','檀·法施(余)','尸罗波罗蜜','尸罗(余)','羼提·忍辱','毗梨耶·精进','禅波罗蜜','般若波罗蜜','三十七品','三十七品(余)',
 '八背舍','八念(余)','十想','十力','四无所畏','十八不共法','大慈大悲','六神通','布施随喜','善根供养',
 '十八空','四缘','到彼岸','见一切佛世界','报应品','习相应品(余)','习相应品(余二)','往生品(上)','往生品(中)',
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷三十七）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 37  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十七</b>（习相应品第三之余·萨婆若不合）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷三十七续释<b>〈习相应品〉第三之余</b>：上卷说「色不与空合」，本卷把「不合」推到极致——<b>萨婆若（一切智）不与三世合</b>，五众、六度、十力、佛与菩提皆不与合；再说不习二边、不为佛法神通故行般若；末以五功德果报与<b>空相应第一</b>收束。</p>
  </div>
  <div class="icard">
    <h3>本卷怎么读？</h3>
    <p>本卷几乎全由「<b>经一句断言＋论多轮问答</b>」构成：问题多是龙树自设——替读者问出「为什么不」。九场小辩论：随喜之难、六度之辩、佛菩提之辩、神通之辩、五利之辩、指合之辩、法性之辩、十八界之辩、受记之辩。问卡密集处不必逐字读，先看领读抓结论。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替各 19 次。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章三世不合（10 分钟）→ ② 贰叁章排空清单速读（10 分钟）→ ③ <b>肆章离二边精读</b>（狭道喻，15 分钟）→ ④ 陆柒章神通与五功德（15 分钟）→ ⑤ 玖章法性五义（15 分钟）→ ⑥ <b>拾章空相应第一精读</b>（20 分钟，全卷收束）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">萨婆若过三界，出三世</div><div class="sub">三世不可见故不合</div><div class="tap">点击展开</div></div>
    <div class="back">三世从凡夫虚妄生，萨婆若是诸佛真实智慧——如真金不与弊铁同相。忆想分别「我当得萨婆若」，如明当服苏今已忆臭；时节未至、因缘未会、都无处所，云何当与合。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不习色有无——狭道二边俱死</div><div class="sub">八双不二，行不行亦不着</div><div class="tap">点击展开</div></div>
    <div class="back">一切世间着二见：顺生死者着有，逆生死者着无。如人行狭道，一边深水一边大火，二边俱死。破常亦不可执断灭的无常——念念皆灭则六情不能取六尘；行般若、不行般若亦俱不着。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">空相应为第一</div><div class="sub">但空堕二乘，不可得空不堕</div><div class="tap">点击展开</div></div>
    <div class="back">空是十方诸佛深奥之藏，唯一涅槃门，能破诸邪见戏论——不可坏故名第一。但行空堕声闻地；行不可得空，空亦不可得，则无处可堕；无大悲心则堕，本有深悲入空则不堕。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="佛是假名的人，萨婆若是因缘的法；得萨婆若故名佛——和合因缘生，不得言先后。经自说「佛即是萨婆若」：本来一体，说「合」已落两物，故双遮合与不合。"><b>问一</b>经说「佛即是萨婆若」，何以又说「佛不与萨婆若合」？</div>
  <div class="qz" data-a="不为六度、十力、神通乃至如法性实际故行般若——不坏诸法相故；对治着心的菩萨说「皆空如梦如幻莫生着」，对心无所著者则为是故行（如后品所说）。"><b>问二</b>连六度、十力、神通都不为，那菩萨修般若为了什么？</div>
  <div class="qz" data-a="以清净空心行布施：「布施空无所有，众生须故施与」——如小儿以土为金银，长者知非真而随意与，竟无所与。是故虽同空，破悭而不破檀。"><b>问三</b>不见我、也不见檀，云何还行布施？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十八</b>　往生品第四之上：「能如是习相应者，从何处终来生此间？」——他方佛国来、兜率天来、人中来的三种菩萨；一生补处不失六度，陀罗尼三昧疾现在前。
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
<div class="credits">生成自 split/37.md 双语对勘版与 split/37.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十七（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d37-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d37-trans')}catch(e){}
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
<title>大智度论 · 卷三十七 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第三十七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">萨婆若不与三世合 — 不习色有无 — 不为神通故行 — 五功德果报 — 法性五义 — 空相应为第一</div>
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
