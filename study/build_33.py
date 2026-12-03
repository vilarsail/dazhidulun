#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷三十三 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_33.py split/33.md split/33.notes.md study/33.html

数据：
    split/33.md        原文＋白话逐段对照
    split/33.notes.md  ① 术语　释义……（50 条，本卷实际 50 条）
输出：
    study/33.html      单文件自包含教学页（一卷一页）

卷三十三结构（通读 split/33.md 后手工标注；【经】/【论】交替各十次，
卷中换题「到彼岸义第五十」→「见一切佛世界义第五十一之一」）：
    章壹   到彼岸——释「到有为无为彼岸」；释「三世诸法如·法相·无生际」
           （三世互即、二种如）；无生之辩一回合（《阿毗昙》难：无生际是
           未来法，云何通三世）
    章贰   居二乘前·眷属·净报大施——未得漏尽云何居前（金鹿·酥酪喻）；
           文殊七十二亿作辟支佛；内眷属·大眷属·佛二种身；净报大施
           （入法性不证真际）；无结使云何受生
    章叁   不起六蔽心——悭·破戒·瞋恚·懈怠·散乱·愚痴逐一心破
    章肆   六种福处（本卷最长）——云何名福处；布施以「舍心」为体；净施
           不净施十四相；布施福增长；菩萨本生大施（韦罗摩·须帝拏·尸毗
           王）；声闻布施五例；杀罪相与戒体；修定福先说慈心（慈五利）；
           劝导福·财福·法施五类
    章伍   五眼——肉眼→天眼→慧眼→法眼→佛眼层层递进
    章陆   天眼见佛·天耳闻法·知佛心·闻法不忘——般若无近无远；天眼·
           三昧之辩（日出 vs 夜灯）；二陀罗尼；般若器大如海
    章柒   见诸佛世界——未入深定但观诸佛；清净佛国难见；过未世界凭
           二种三昧；智慧假名为眼；三世一如一法性
    章捌   十二部经——修多罗·祇夜（受记放光相）·优陀那·尼陀那·阿波
           陀那·如是语经（五百释子·师子偈 ★）·本生经（师子猕猴）·
           广经·未曾有经·论议经；声闻不闻之辩；受与持

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；【经】/【论】各十次，重复标记
用 find_from「自某块起向后」查找；回合组止点若落【经】分组标记处，用
「JING@锚点」语法止于其后第一个【经】块。
标注取舍（宁保守）：
  · 贰章金鹿喻、酥酪喻嵌在答曰段内，不另标「缘」；
  · 优陀那（毗舍佉堂自说·比丘问答）、未曾有经（佛诞瑞相）两段定义与
    叙事合写，整段不标「缘」；师子偈与五百释子叙事、本生经两喻整段标「缘」；
  · 他宗问难判定：引《阿毗昙》为据之难（无生际）与声闻立场之难（六通
    罗汉何以不闻）标「问难」；其余多为论主自设之问（含引《般舟经》比较
    二门者，仍作设问）。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 默认路径 fallback（与卷三十一/三十二同款，供 apply_fix.py 无参调用）
    _here = os.path.dirname(os.path.abspath(__file__))
    _base = os.path.dirname(_here)
    SRC   = os.path.join(_base, 'split', '33.md')
    NOTES = os.path.join(_base, 'split', '33.notes.md')
    OUT   = os.path.join(_base, 'study', '33.html')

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
    lines = [l.replace('◎', '') for l in lines]   # 段尾分段工具残留标记，剥除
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

# ---------------- 2. 语义标注层 ◆ 卷三十三（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：到彼岸 · 三世如与无生际（5 目）——
CHAIN1 = [
    ('释「彼岸」：尽知有为无为', '彼岸者，于有为、无为法尽',
     '彼岸非别有一处：以大智慧悉知悉尽有为总相别相、无为从须陀洹至佛——即是到边。'),
    ('问：已说如，何以更说', '问曰：上已说“如”',
     '答：上略此广、上说一此说三——三世皆如；法相即法性，无生际即实际。'),
    ('三世互即·二种如', '过去法如，即是过去法相',
     '三世如互相即是；用世间如则三世各异、用出世间如则三世为一——如相非一非异。'),
    ('法相与无生际', '复次，“法相”名诸法业',
     '法相是诸法业与所作力因缘果报（火热爱湿）；推求入无生法中更无过者，名无生际。'),
    ('无生际难：未来法云何通三世', '问曰：如、法相，可分别',
     '《阿毗昙》难：无生际是未来法，云何有过去现在？——答：破生则一切法皆无生；三世一相即无相；无生即涅槃。'),
]

# —— 章贰链：居二乘前 · 眷属 · 净报大施（10 目）——
CHAIN2 = [
    ('问：未得漏尽，云何居二乘前', '问曰：若菩萨未得漏尽',
     '答：初发意已在前，何况积劫——功德智慧大故世世常大：金鹿五百随逐、一升酥不如大海酪。'),
    ('复次：二乘供养多由菩萨', '复次，罗汉、辟支佛四事',
     '《首楞严经》：文殊师利七十二亿作辟支佛令其成道——二乘助道之具多由菩萨得。'),
    ('内眷属：给使与侍从', '“欲为诸佛给使”者',
     '车匿·优陀耶·瞿毗耶·耶输陀（在家）；五人给侍·弥喜·罗陀·阿难·密迹力士（出家）——是名内眷属。'),
    ('大眷属：圣众与补处', '“大眷属”者，舍利弗',
     '舍利弗目连等诸圣人，及弥勒文殊等阿毗跋致一生补处菩萨——是名大眷属。'),
    ('佛二种身：法性生身', '复次，佛有二种身',
     '随世间身眷属如先说；法性生身有无量阿僧祇补处菩萨侍从——八万四千前导，如阴云笼月。'),
    ('菩萨眷属·三等', '“菩萨眷属”者，有佛',
     '纯菩萨、纯声闻、杂三种佛土眷属——但欲得菩萨眷属者当学般若；眷属分上中下三等。'),
    ('净报大施：不证真际故', '“净报大施”者，有人言',
     '有人疑：未除烦恼受施如何净报？——佛言：行般若入法性不证真际，故能净报施福。'),
    ('复次：代苦与久住·父母喻', '复次，菩萨功德广大',
     '发心以来欲代众生受苦、以功德与众生；志愿如虚空久住——父母结使未除尚令子得大福，何况菩萨。'),
    ('收束：但有悲心亦能利', '又复菩萨但有悲心',
     '但有悲心而无般若尚能利益，何况行般若波罗蜜。'),
    ('问：无结使云何受生', '问曰：若菩萨无结使',
     '答：得无生忍得法性生身，处处变化度生庄严世界——虽未得佛，能净报施福。'),
]

# —— 章叁链：不起六蔽心（7 目）——
CHAIN3 = [
    ('悭心：六蔽之首', '是六种心恶故，能障蔽',
     '六种恶心障蔽六波罗蜜门；悭心令布施不清净——身头目髓布施，如施草木。'),
    ('破戒心：戒为万善住处', '诸余人离欲得道故',
     '菩萨行般若不见破戒事；戒如大地万物所依——破戒尚不得余道，何况菩提。'),
    ('瞋恚心：自护其心', '小乘及诸凡夫',
     '身为苦器自作自受，如遭风雨寒热无所瞋——瞋丧大悲志愿，自不得乐何能与人。'),
    ('懈怠心：钻火数息', '懈怠之人，世间胜事',
     '钻火数息无得火期——懈怠者世间胜事尚不成，何况菩提。'),
    ('散乱心：风中然灯', '散乱之心，譬如风中然灯',
     '乱心如风中灯不能照物；欲成智先摄心——狂醉之人不觉自他好丑。'),
    ('愚痴心：无目之人', '愚痴人心，一切成败事',
     '无智如盲人坠沟入非道；无慧眼故受着邪法、不受正见。'),
    ('收束：般若力障六蔽', '菩萨行般若波罗蜜力故',
     '般若力能障六蔽、净六波罗蜜——「欲不起六蔽，当学般若」。'),
]

# —— 章肆链：六种福处（18 目，本卷最长）——
CHAIN4 = [
    ('问：云何名为福处', '问曰：云何名为',
     '《阿毗昙》：福是善有漏身口意业；又言不隐没无记是——善业果报亦名福。'),
    ('福略三种·何等是布施', '是福略说三种',
     '布施、持戒、修定三种；布施者以衣服卧具饮食花香璎珞与人。'),
    ('问：饮食等物便是布施？', '问曰：饮食等物，便是布施',
     '答：物非布施——与时心中生「舍」，与悭心相违，是名布施福；毘昙析法：或有漏无漏、心数法相应随行。'),
    ('异解：思是业', '有人言：是舍法相应思',
     '另一解：舍法相应「思」名布施福——思即是业，身口从业生故得名业。'),
    ('净施与不净施', '此布施有二种',
     '不净：畏失财、恶诃骂、求势、求名、憍慢等十四种今世事故施；净：治心、庄严意、求第一利——新花喻、天宫殿光喻、券要喻。'),
    ('问：布施福云何增长', '问曰：此布施福云何增长',
     '答：应时施故增长——饥饿时施、险道中施、常施不断；六念中念舍；施佛施好人、施受俱净等。'),
    ('菩萨本生大施 ★', '如是布施，唯有菩萨能以深心',
     '韦罗摩十二年大施、须帝拏施子施妻眼、萨婆达多自缚其身、尸毗王代鸽、兔王自炙——唯有菩萨能以深心行施。'),
    ('声闻布施五例', '复有声闻人布施',
     '须弥陀尼建精舍、一瓶酪施僧、末利夫人供须菩提、尸婆供迦旃延、郁伽陀供五百罗汉——今世果报；布施论议说不可尽。'),
    ('持戒福：杀罪之问', '“持戒福处”者，佛说五戒',
     '持戒福即五戒福；问：云何杀罪相？'),
    ('答：杀罪五相', '知是众生，故夺命',
     '故心夺命、安隐快心、夺命非作疮、死已非未死、身业身作——止不作是初戒善相。'),
    ('戒体异说', '或有人言：谓是不隐没',
     '毘昙戒体析法：不隐没无记、非心非心数法、或共心生……离欲时断知，凡圣共有；余戒随义分别。'),
    ('修定福：先说慈心', '“修定福处”者，虽经中说',
     '能生果报的有漏定总名修定福；欲界多瞋多乱故先说慈——方便慈欲界系、真慈或色界系。'),
    ('慈三名义：亲爱·无量·梵行', '慈应言“亲爱”',
     '无怨无诤名亲爱、缘无量众生名无量、能利益离欲名梵行。'),
    ('问：何以但说慈心', '问曰：修定福中，佛何以但说',
     '答：四无量中慈心能生大福德；慈有五利——刀不伤、毒不害、火不烧、水不没、瞋怒恶害众生中见皆欢喜。'),
    ('劝导福处', '“劝导福处”者，若比丘',
     '不能坐禅诵经则教化劝导修立福德；见僧衣食乏少力能引致；出家人自求财于戒有失。'),
    ('问：财福与布施福何异', '问曰：上言“布施福处”',
     '答：布施总摄财施、法施、俗施、道施——今欲分别法施与财施。'),
    ('法施五类', '法施者，如佛以大慈故',
     '佛初转法轮、大菩萨以二种神通开度、辟支佛飞腾说偈、未得道弟子坐禅诵经教化——皆名法施。'),
    ('收束：六种施福', '以是故说“菩萨欲立众生',
     '经语收束：欲立众生于六种施福者，当学般若波罗蜜。'),
]

# —— 章伍链：五眼（1 目）——
CHAIN5 = [
    ('五眼：从肉眼到佛眼', '何等五？肉眼',
     '肉眼碍而求天眼，天眼见假名不见实相而求慧眼，慧眼无分别不能度生而求法眼，法眼不遍知方便而求佛眼——层层递进。'),
]

# —— 章陆链：天眼见佛 · 闻法不忘（6 目）——
CHAIN6 = [
    ('般若力见十方诸佛', '天眼法所见，不过三千',
     '天眼法见不过三千大千世界；般若中无近无远无挂碍——故见十方恒河沙诸佛。'),
    ('辩：般舟三昧与天眼何异', '问曰：如《般舟经》说',
     '般舟未得天眼能见佛：离欲未离欲俱得、忆想分别常修常习；天眼唯离欲人得、修神通造色——天眼功易如日出，三昧功难如夜然灯。'),
    ('知诸佛心：佛神力令知', '“知诸佛心”者，问曰',
     '上地钝根不知下地利根心，一佛心尚不应知？——佛以神力令知；佛心如菩萨心如，一如无异。'),
    ('复次：般若无碍·希有难事', '复次，般若波罗蜜无碍相',
     '般若无碍相，粗细深浅愚圣无差别；希有难事不应知而知——故言当学般若。'),
    ('问：闻法何以能不忘', '问曰：一佛所说，犹尚难持',
     '答：闻持陀罗尼力故能受，坚忆念陀罗尼力故不忘。'),
    ('般若器大：海纳众流', '复次，此中说：以般若',
     '般若毕竟清净如大海受众流；劫烧后大雨唯虚空能受——法雨唯行般若菩萨能受。'),
]

# —— 章柒链：见诸佛世界（6 目）——
CHAIN7 = [
    ('问：已见佛，何以更见世界', '问曰：若见十方佛',
     '答：未入深定见山河则散乱，故但观诸佛；得禅定力已随意广观。'),
    ('复次：清净佛国难见', '复次，诸清净佛国难见',
     '一佛有无量百千世界，严净不严净杂；毕竟清净难见——天子听正殿外人可见，内殿深宫无能见。'),
    ('问：过未世界云何得见', '问曰：十方现在世界可见',
     '答：见过去未来三昧入已，如梦中所见；不灭际三昧入已，不见诸佛有灭。'),
    ('问：非眼云何见', '问曰：此二法非眼',
     '答：此是智慧假名为眼——如转法轮中于四谛得眼智明觉。'),
    ('复次：诸佛功德同', '复次，菩萨见十方现在佛世界',
     '见现在定知过未亦尔——一切诸佛功德同故。'),
    ('复次：一如一法性', '复次，是般若波罗蜜中',
     '般若中三世等无异，一如一法性故——不应难。'),
]

# —— 章捌链：十二部经（15 目）——
CHAIN8 = [
    ('总起：所说法即十二部经', '先说尽欲闻十方诸佛',
     '上「尽欲闻十方诸佛所说法」即指十二部经；直说者名修多罗——四阿含、摩诃衍、二百五十戒。'),
    ('祇夜与受记放光', '诸经中偈，名祇夜',
     '偈名祇夜；受记先微笑放光——上二牙光照三恶道说无常无我，下二牙上照人天；记何道光从何入。'),
    ('优陀那：无问自说', '优陀那者，名有法佛',
     '佛必应说而无问者——毗舍佉堂自说「无我无我所是事善哉」；天子赞须菩提；涅槃后抄集要偈皆名优陀那。'),
    ('尼陀那：说本起因缘', '尼陀那者，说诸佛法',
     '经中有人问故说、毗尼中有人犯故结戒——一切佛语缘起事名尼陀那。'),
    ('阿波陀那：譬喻', '阿波陀那者，与世间相似',
     '与世间相似柔软浅语——长阿波陀那、亿耳、二十亿、欲阿波陀那等。'),
    ('如是语经二种·目多迦', '如是语经者，有二种',
     '一者结句言先许今已说竟；二者出三藏摩诃衍外，名一目多迦。'),
    ('师子偈：夜长道长生死长 ★', '如佛说：净饭王强令出家',
     '五百释子还国觉夜长道长；师子礼佛，佛说偈「不寐夜长，疲惓道长，愚生死长，莫知正法」——九十一劫畜生报，今心清净当得解脱。'),
    ('本生经：师子猕猴·赤鱼', '本生经者，昔者菩萨曾为师子',
     '师子割胁肉贸猕猴二子、赤鱼施肉救病、鸟解水罥——无量本生多有所济。'),
    ('广经：摩诃衍', '广经者，名摩诃衍',
     '般若、六度、华首、法华、本起、云经等无量阿僧祇——为得菩提故说。'),
    ('未曾有经：佛诞瑞相', '毗佛略(吕夜反',
     '佛放光照三千世界及幽闇处；生时行七步足迹生莲华——「我是度一切众生老病死者」；地动雨花树出音声。'),
    ('论议经：优波提舍', '论议经者，答诸问者',
     '答诸问者释其所以——四谛问答层层推进；摩诃衍六波罗蜜具足（与般若和合）不具足。'),
    ('复次：优波提舍通摄', '复次，佛所说论议经',
     '佛所说论议、迦旃延所解修多罗、像法凡夫人如法说——亦名优波提舍。'),
    ('声闻所不闻', '声闻所不闻者，佛独与菩萨',
     '独与菩萨说、化身遍至十方一乘世界、为欲色天说——无弟子故不闻。'),
    ('难：六通罗汉何以不闻', '问曰：诸六通阿罗汉',
     '天耳天眼宿命通何以不闻？——声闻神通力所不及；舍利弗目连在佛左右而不得闻（不种大乘闻法因缘）；如入一切处定余人不见。'),
    ('收束：受与持', '“尽欲受持”者，闻而奉行',
     '闻而奉行为「受」，久久不失为「持」——本卷尽欲受持义竟。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6 + CHAIN7 + CHAIN8
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('无生之辩', [
        ('问曰：如、法相，可分别有三世', '无生际是未来法，云何通三世？',
         '难（《阿毗昙》）——答：先已破生法，一切法皆无生；三世一相即无相；无生即涅槃，故一切法皆是无生际。'),
    ], 'JING@答曰：如先种种说破生法'),
    ('天眼·三昧之辩', [
        ('问曰：如《般舟经》说', '般舟见佛与天眼见佛何异？',
         '答：天眼不隐没无记、唯离欲人得、修神通得造色；般舟离欲未离欲俱得、忆想分别常修常习——天眼功易如日出，三昧功难如夜然灯。'),
    ], '“知诸佛心”者，问曰'),
    ('见世界之辩', [
        ('问曰：十方现在世界可见', '过未诸佛世界云何得见？',
         '答：见过去未来三昧入已如梦中所见；不灭际三昧入已不见诸佛有灭。'),
        ('问曰：此二法非眼', '非眼云何言「见」？',
         '答：此是智慧假名为眼——如转法轮中于四谛得眼智明觉。'),
    ], '复次，菩萨见十方现在佛世界'),
    ('闻法受持之辩', [
        ('问曰：一佛所说，犹尚难持', '一佛难持，何况无量诸佛？',
         '答：闻持陀罗尼力故能受、坚忆念陀罗尼力故不忘；般若器大如海受众流。'),
    ], '复次，此中说：以般若'),
    ('声闻不闻之辩', [
        ('问曰：诸六通阿罗汉', '六通罗汉何以不闻？',
         '答：声闻神通力所不及处故不闻；舍利弗目连在佛左右而不得闻——不种大乘闻法因缘；如入一切处定余人不见。'),
    ], '“尽欲受持”者，闻而奉行'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：如、法相，可分别有三世',   # 《阿毗昙》师难：无生际是未来法云何通三世
    '问曰：诸六通阿罗汉',             # 声闻立场难：六通何以不闻大乘说法
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('如是布施，唯有菩萨能以深心', '如是等《菩萨本生经'),      # 韦罗摩·须帝拏·萨婆达多·尸毗王·兔王
    ('复有声闻人布施', '当知布施论议，说不可尽'),              # 声闻布施五例今世果报
    ('诸佛法，欲与众生受记', '若欲受记，先现此相'),            # 受记放光叙事：四牙放光·光从何入
    ('如佛说：净饭王强令出家', '以愚痴故，自作生死长久'),      # 五百释子还国·师子偈·九十一劫报
    ('本生经者，昔者菩萨曾为师子', '多有所济，是名本生经'),    # 师子猕猴·赤鱼·解罥鸟
]
CUES = ('佛告比丘：',)   # 五百释子因缘中佛解「夜长道长」

PREF_LEADS = {}   # 本卷无序文

# 节开篇之问（升级为问卡；若同时是链条单元则带 rail）
QCARD_ANCHORS = [
    '问曰：若菩萨未得漏尽',   # 贰章开篇之问
    '问曰：云何名为',         # 肆章开篇之问（云何名为福处）
    '问曰：若见十方佛',       # 柒章开篇之问
]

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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 50 条

    # ---- 卷内定位 ----
    i_cap51  = find(blocks, '大智度论释初品中见一切佛世界义')   # 卷中换题：第五十一之一
    i_volend = find(blocks, '大智度论卷第三十三')               # 卷尾
    J = []                                                      # 十段【经】块
    st = 0
    for _ in range(10):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1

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

    caption_set = {i_cap51}

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'      # 偈颂按偈声部（含故事区间内的偈）
        if o.startswith(CUES): return 'cue'   # 对话引文优先于缘（师子偈因缘中的佛语）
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
            if i in caption_set:
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第三十三 终 ——</div>')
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

    # —— 壹 到彼岸 · 三世如与无生际 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>到彼岸 · 三世如与无生际</h2>
    <span class="meta">二经 · 五目 · 约{chars(J[0], J[2])}千字</span></div>
    <p class="lead">【经】两句：到有为无为法彼岸、知三世诸法如与无生际。【论】释「彼岸」——<b>以大智慧悉知悉尽有为总别二相、无为从须陀洹至佛，即是到边</b>；再辨三世互即与二种如；末破《阿毗昙》「无生际是未来法」之难：<b>三世一相即无相，无生即涅槃</b>。</p>''')
    emit_range(J[0], J[2] - 1)
    H.append('</section>')

    # —— 贰 居二乘前 · 眷属 · 净报大施 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>居二乘前 · 眷属 · 净报大施</h2>
    <span class="meta">一经 · 十目 · 约{chars(J[2], J[3])}千字</span></div>
    <p class="lead">【经】一句：居声闻辟支佛前、给侍诸佛、得眷属、净报大施。【论】答「未得漏尽云何居前」——<b>初发意已在前，何况积劫</b>（金鹿五百随逐、一升酥不如大海酪）；分释内眷属、大眷属与佛二种身；净报大施的关键在<b>「入法性而不证真际」</b>。</p>''')
    emit_range(J[2], J[3] - 1)
    H.append('</section>')

    # —— 叁 不起六蔽心 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>不起六蔽心</h2>
    <span class="meta">一经 · 七目 · 约{chars(J[3], J[4])}千字</span></div>
    <p class="lead">【经】一句：不起悭、破戒、瞋恚、懈怠、乱、痴六心。【论】逐一心破——<b>六蔽心障蔽六波罗蜜门</b>：悭令施不净、戒如大地万善所依、瞋丧大悲志愿、懈怠钻火数息、乱心风中然灯、愚痴无目之人。</p>''')
    emit_range(J[3], J[4] - 1)
    H.append('</section>')

    # —— 肆 六种福处 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>六种福处 · 布施论</h2>
    <span class="meta">一经 · 十八目 · 约{chars(J[4], J[5])}千字</span></div>
    <p class="lead">【经】一句：令众生立于六种福处。【论】本卷最长的一节——先答「云何名福处」，析布施以<b>「舍心」为体</b>（物非布施）；分净施不净施十四相；韦罗摩、须帝拏、尸毗王等本生大施；次及杀罪五相、戒体异说、<b>慈心五利</b>、劝导福与法施五类。</p>''')
    emit_range(J[4], J[5] - 1)
    H.append('</section>')

    # —— 伍 五眼 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>五眼</h2>
    <span class="meta">一经 · 一目 · 约{chars(J[5], J[6])}千字</span></div>
    <p class="lead">【经】一句：欲得五眼。【论】五眼层层递进——<b>肉眼碍而求天眼，天眼见假名而求慧眼，慧眼无分别不能度生而求法眼，法眼不遍知方便而求佛眼</b>；广说在后品五眼义。</p>''')
    emit_range(J[5], J[6] - 1)
    H.append('</section>')

    # —— 陆 天眼见佛 · 闻法不忘 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>天眼见佛 · 天耳闻法 · 知佛心</h2>
    <span class="meta">二经 · 六目 · 约{chars(J[6], i_cap51)}千字</span></div>
    <p class="lead">【经】两句半：天眼见十方佛、天耳闻法、知诸佛心、闻法不忘。【论】<b>般若中无近无远，故见恒河沙诸佛</b>；辨般舟三昧与天眼之别（日出 vs 夜灯）；知佛心凭佛神力、佛心如菩萨心如；受持凭二陀罗尼——<b>般若器大如海</b>。</p>''')
    emit_range(J[6], i_cap51 - 1)
    H.append('</section>')

    # —— 柒 见诸佛世界 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>见诸佛世界</h2>
    <span class="meta">一经 · 六目 · 约{chars(i_cap51, J[9])}千字</span></div>
    <p class="lead">【经】一句：见过去未来现在诸佛世界。【论】未入深定<b>但观诸佛</b>；清净佛国难见（天子正殿／内殿喻）；见过未凭二种三昧（如梦所见·不见佛灭）；「眼」是智慧假名——<b>三世一如、一法性</b>。</p>''')
    emit_range(i_cap51, J[9] - 1)
    H.append('</section>')

    # —— 捌 十二部经 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>十二部经 · 尽欲受持</h2>
    <span class="meta">一经 · 十五目 · 约{chars(J[9], i_volend)}千字</span></div>
    <p class="lead">【经】一句：尽欲闻持十二部经。【论】逐一释修多罗、祇夜（<b>受记放光相</b>）、优陀那、尼陀那、阿波陀那、如是语经（五百释子·<b>师子偈</b>「不寐夜长，疲惓道长，愚生死长，莫知正法」）、本生经（师子猕猴）、广经、未曾有经、论议经；末答六通罗汉何以不闻；<b>受是闻而奉行，持是久久不失</b>。</p>''')
    emit_range(J[9], i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 到彼岸·三世如·无生际', CHAIN1),
                             ('sec-2', '贰 居二乘前·眷属·净报大施', CHAIN2),
                             ('sec-3', '叁 不起六蔽心', CHAIN3),
                             ('sec-4', '肆 六种福处·布施论', CHAIN4),
                             ('sec-5', '伍 五眼', CHAIN5),
                             ('sec-6', '陆 天眼见佛·闻法不忘', CHAIN6),
                             ('sec-7', '柒 见诸佛世界', CHAIN7),
                             ('sec-8', '捌 十二部经·尽欲受持', CHAIN8)]:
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷三十三）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 33  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十三</b>（到彼岸义）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>初品释论继续逐句解经。经文像一份「菩萨当学清单」一路开列：<b>到有为无为彼岸 → 知三世如与无生际 → 居二乘前·眷属·净报大施 → 不起六蔽心 → 六种福处 → 五眼 → 见佛闻法知心 → 见诸佛世界 → 尽欲闻持十二部经</b>。龙树逐条释论，是初品释论典型的一卷。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：短问短答＋本生故事</h3>
    <p>问答密度高但每问都短——「上已说如，何以更说」「云何名福处」「般舟三昧与天眼何异」；故事也多：韦罗摩十二年大施、尸毗王代鸽、五百释子还国与师子偈「<b>不寐夜长，疲惓道长，愚生死长，莫知正法</b>」。本卷【经】／【论】交替各十次，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章到彼岸与无生际（10 分钟）→ ② 贰章眷属与净报大施（15 分钟）→ ③ 叁章六蔽心（10 分钟）→ ④ 肆章精读：净施不净施＋慈心五利（20 分钟）→ ⑤ 伍陆柒速读（10 分钟）→ ⑥ 捌章十二部经＋师子偈（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">到彼岸无别处</div><div class="sub">悉知悉尽有为无为</div><div class="tap">点击展开</div></div>
    <div class="back">以大智慧悉知有为法总相别相、无为法从须陀洹至佛，即是到边；无生际即实际——推求诸法相入无生法中更无过者。三世一相即无相，无生即涅槃，故一切法皆是无生际。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若净六蔽</div><div class="sub">悭·破戒·瞋·懈怠·乱·痴</div><div class="tap">点击展开</div></div>
    <div class="back">六蔽心障蔽六波罗蜜门。般若知诸法无我无我所如梦如幻，以身头目髓布施如施草木；戒如大地万善所依——破戒尚不得余道，何况菩提；瞋丧大悲志愿，乱心如风中灯，痴如无目之人。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">布施在舍心不在物</div><div class="sub">净施如新花，果报如券要</div><div class="tap">点击展开</div></div>
    <div class="back">饮食等物非布施——与时心中生「舍」，与悭心相违，是名布施福。不净施十四相皆今世事故；净施治心、庄严意、求第一利。菩萨入法性不证真际，故能净报施福——父母尚令子得福，何况菩萨。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="①初发意已在一众生前，何况积劫修行，功德智慧大故世世常大；②二乘虽有无漏，利益事少——一升酥虽精不如大海水酪；③二乘四事供养助道之具多由菩萨得——文殊师利七十二亿作辟支佛令其成道。"><b>问一</b>菩萨未得漏尽，凭什么居声闻辟支佛之前？</div>
  <div class="qz" data-a="佛言：菩萨行般若诸法皆空不可得，何况结使——入法性中不证真际，故能净报施福。得无生忍得法性生身处处变化度生，虽未得佛亦然；父母结使未除尚令子得大福，何况菩萨住无边世利益众生。"><b>问二</b>「净报大施」凭什么成立？</div>
  <div class="qz" data-a="修多罗（直说）、祇夜（重颂偈）、受记（九道授记先放光）、伽陀（孤起颂）、优陀那（无问自说）、尼陀那（本起因缘）、阿波陀那（譬喻）、如是语、本生、广经（摩诃衍）、未曾有（毗佛略）、论议（优波提舍）。"><b>问三</b>十二部经是哪十二类？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十四</b>　「见一切佛世界义」之余：菩萨信持十方诸佛所说、以光明普照日月不照之处、令众生得正见闻三宝音、盲者得视聋者得听、三恶趣皆得人身、学诸佛威仪（象王视·足离地四指·天众围绕至菩提树下·金刚座）——出家日即成佛转法轮。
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
<div class="credits">生成自 split/33.md 双语对勘版与 split/33.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十三（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d33-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d33-trans')}catch(e){}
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
<title>大智度论 · 卷三十三 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第三十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">到彼岸 — 三世如·无生际 — 眷属·净报大施 — 六蔽心 — 六种福处 — 五眼 — 见佛闻法知心 — 十二部经</div>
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
