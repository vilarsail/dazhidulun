#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十 教学页生成脚本（依 dialogue-theater-page skill）

用法：
    python3 study/build_20.py split/20.md split/20.notes.md study/20.html

数据：
    split/20.md        原文＋白话逐段对照
    split/20.notes.md  ① 术语　释义……（39 条）
    split/20.guide.md  导读（结构层次、易混辨析，标注时参考）
输出：
    study/20.html      单文件自包含教学页（一卷一页）

卷二十结构（通读 split/20.md 后手工标注，参考 split/20.guide.md）：
    章壹   涅槃城三门·承上总起——次三十七品后何以说八种法；御马试心；
           得解观实观二种
    章贰   空门·无我我所——男女一异不可得；六种和合六狗喻
    章叁   有分身之辩·无相门无作门——具足有/分分在二难；一异求身不可得
    章肆   三昧与解脱门——狂慧与住定；因中说果；三昧如王；八行；九地十一地
    章伍   二种空义·法空之辩——法空无罪福之难反破；空相无相无作三转；
           摩诃衍一法三门；见多说空爱多说无作
    章陆   四禅分别·空中起禅——净禅无漏禅；阿毗昙四句；如毒治毒
    章柒   四无量心·名义与三缘——囊中宝物喻；慈主名；众生缘法缘无缘贫人喻
    章捌   四无量问答·四回合——乐喜之辩；慈喜次第；舍心之辩；忆想无实事之辩；
           阿育王弟七日为王
    章玖   果报·福极·大悲为母——慈五功德；生梵天随机；明网菩萨经大悲为母；
           福极四天配四心
    章拾   四无色定——有垢生得行得；三种色过灭不念；阿毗昙四句料简；
           摩诃衍与实相共智慧行

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：钻火喻、贫人喻、大力士喻等嵌于答段中不转「缘」；
仅阿育王弟违陀输故事独立成段、整段标「缘」（其起锚仅 4 字「如阿育王」：
段首第 4 字即术语角标㉖，按规则无法取更长锚点，为唯一例外）。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    HERE_DIR = os.path.dirname(os.path.abspath(__file__))
    BASE = os.path.dirname(HERE_DIR)
    SRC = os.path.join(BASE, 'split', '20.md')
    NOTES = os.path.join(BASE, 'split', '20.notes.md')
    OUT = os.path.join(BASE, 'study', '20.html')

# ---------------- 1. 解析正文块（与模板一致） ----------------
PUNCT_TURN = '。？！；：”'

def split_qa_pairs(orig, trans):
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

# ---------------- 2. 语义标注层 ◆ 卷二十（通读原文后手工标注，参考 split/20.guide.md） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：涅槃城三门·承上总起（5 目）——
CHAIN1 = [
    ('道·门·助开门法', '答曰：三十七品是趣涅槃道',
     '三十七品是道，涅槃城有空无相无作三门；已说道次应说到处门——四禅等是助开门法。'),
    ('依禅定试心·御马喻', '复次，三十七品是上妙法',
     '欲界心散乱，当依色无色界诸禅定试心：如御者试马，曲折随意然后入阵。'),
    ('十一切处·青色遍观', '十一切处亦如是',
     '观取少许青色，视一切物皆能使青；黄赤白亦如是。'),
    ('八胜处与四无量', '复次，于八胜处缘中自在',
     '初二背舍观身不净、第三背舍观身还净；慈观皆乐、悲观皆苦、喜观皆喜、舍心无憎爱。'),
    ('得解观与实观', '复次，有二种观：一者、得解观',
     '实观即三十七品，难得故次第先说得解观——得解观中心柔软，易得实观入三涅槃门。'),
]

# —— 章贰链：空门·无我我所（3 目）——
CHAIN2 = [
    ('何等空涅槃门', '答曰：观诸法无我、我所空',
     '观诸法无我我所空，从因缘和合生，无有作者无有受者——是名空门。'),
    ('取相众生：男女一异不可得', '知是无我、我所已',
     '诸法但有相而众生取相着我我所——审谛观之，男女一异相实皆不可得。'),
    ('六种和合·六狗喻', '复次，四大及造色围虚空',
     '四大造色围虚空名身，六种和合中强名为男强名为女——如六狗各各不能生师子，和合亦不能生。'),
]

# —— 章叁链：有分身之辩·无相门无作门（2 目）——
CHAIN3 = [
    ('一异求身不可得', '若一、若异中，求身不可得',
     '一异中求身俱不可得，身无故何处有男女——颠倒心故谓为男女，下接偈颂。'),
    ('无相门·无作门', '如是等诸相，如先所说',
     '男女一异诸相应广说，是名无相门；知无相都无所作，是名无作门。'),
]

# —— 章肆链：三昧与解脱门（7 目）——
CHAIN4 = [
    ('智慧何以名三昧', '答曰：是三种智慧，若不住定中',
     '不住定中则是狂慧，多堕邪疑无所能作；住定中则能破诸烦恼得诸法实相。'),
    ('道异世间·圣定中说', '复次，是道异一切世间',
     '此道与世间相违；诸圣人在定中得实相说，非是狂心语。'),
    ('无三法则还退·偈', '复次，诸禅定中无此三法',
     '禅定中无此三法不名三昧，还退失堕生死故——「能持净戒名比丘，能观空名行定人」。'),
    ('何以名解脱门', '答曰：行是法时得解脱',
     '行是法时得解脱到无余涅槃故；此三法虽非涅槃，涅槃因故名为涅槃——因中说果。'),
    ('三昧如王·智慧如臣', '是空、无相、无作，是定性',
     '三昧如王，智慧如大臣，余法如营从——诸法共生共住共灭共成事。'),
    ('空无相无作八行', '是空三昧二行',
     '空二行（空·无我）、无相四行（尽·灭·妙·出）、无作二行（无常·苦）及因果八行——十六行纲目。'),
    ('九地·十一地', '是三解脱门，在九地中',
     '四禅、未到地、禅中间、三无色九地中无漏性故；一说三三昧或有漏或无漏则在十一地。'),
]

# —— 章伍链：二种空义·法空之辩（6 目）——
CHAIN5 = [
    ('众生空·法空', '复次，有二种空义',
     '观一切法空有二：众生空（如上说）与法空（诸法自相空）——「色、色相空」。'),
    ('法空难：无罪无福何用学道', '答曰：有法空故有罪福',
     '反将一军：有法空故有罪福——法实有自性则无可坏、性先有故无生，无罪无福者谁学道？'),
    ('法空亦不着·怜愍说', '若众生有真性者',
     '有真性则无能害利、破业果报；法空中亦无法空相——汝得法空心着故生是难。'),
    ('空相生憍慢·应学无相', '如是观空，若取是诸法空相',
     '取空相生憍慢言我能知实相——是时应学无相门，以灭取空相故。'),
    ('无相生戏论·还入无作', '若于无相中生戏论',
     '无相中生戏论取无相相——随空无相行，观无作相灭三毒，还入无作解脱门。'),
    ('摩诃衍一法三门·入门要诀', '是三解脱门，摩诃衍',
     '摩诃衍中是一法，行因缘故说三：城有三门，一人身不得一时从三门入——直入事办，取相则通涂更塞；见多说空、爱多说无作、爱见等说无相。'),
]

# —— 章陆链：四禅分别·空中起禅（6 目）——
CHAIN6 = [
    ('四禅二种：净禅无漏禅', '四禅有二种：一者、净禅',
     '净禅是有漏善五众，无漏禅是无漏五众——身口业色、有漏色界系、无漏不系。'),
    ('禅摄身口业·心心数', '禅摄身业、口业',
     '身口业及心不相应行非心；受想众相应行众是心数法；心意识但心。'),
    ('随心行受相应四句', '四禅或有随心行非受相应',
     '随心行非受相应、受相应非随心行、双是、双非——四句料简第一轮。'),
    ('觉观相应·四缘分别', '是四禅中，三禅非随觉行',
     '三禅非随觉观；初禅觉观四句；四禅六因四缘、次第缘细目——《阿毗昙》分中广分别。'),
    ('禅波罗蜜已广说', '菩萨得禅方便，及禅相、禅支',
     '得禅方便、禅相禅支，禅波罗蜜中已广说——接下答空中起禅之难。'),
    ('空中起禅：如毒治毒', '答曰：菩萨知诸五欲及五盖',
     '五欲五盖从因缘生空无所有故舍之甚易；不以取相爱着行禅，如服药除病不以美——以细微妙虚妄法治粗诳颠倒，譬如有毒能治诸毒。'),
]

# —— 章柒链：四无量心·名义与三缘（9 目）——
CHAIN7 = [
    ('四无量名义·各除一失', '四无量心者，慈、悲、喜、舍',
     '慈爱念众生求安隐乐、悲愍五道身心苦、喜令众生得乐欢喜、舍三种心但念众生——修四心除瞋恼不悦爱憎。'),
    ('囊中宝物·别说之由', '答曰：虽四禅中皆有是法',
     '四禅中已有何以别说？——不别说名字则不知其功德，如囊中宝物不开出则人不知。'),
    ('何机何法', '若欲得大福德者',
     '欲大福德说四无量、厌色如牢狱说四无色、缘中不自在说八胜处、有遮道说八背舍、心不调柔说九次第定、不能遍照说十一切处——八种法各对一机。'),
    ('慈名·以主得名', '若念十方众生令得乐时',
     '念众生令得乐，心数法中生法名慈——以慈为主故慈得名，如业但以思得名，思最有力。'),
    ('慈三种缘', '取众生相故有漏',
     '取众生相故有漏、取相已入实相故无漏——慈有众生缘、法缘、无缘三种。'),
    ('云何行：慈相应心', '答曰：如佛处处经中说',
     '慈相应心无恚无恨无怨无恼广大无量善修——慈如净水珠着浊水中水即清。'),
    ('广大无量三名', '“广”、“大”、“无量”者',
     '一大心分别三名：破瞋恨名广、破怨名大、破恼名无量；持戒心广、禅定心大、智慧心无量。'),
    ('善修·众生缘', '“善修”者，是慈心牢固',
     '非但爱念好益己一方众生中——久行深爱，怨亲中等正等无异，一慈心视十方如父母，是名众生缘。'),
    ('法缘·无缘·贫人喻', '“法缘”者，诸漏尽阿罗汉',
     '漏尽圣人但观空五众是法缘；无缘唯诸佛有——如给贫人或与财物、或与金银、或与如意真珠。'),
]

# —— 章捌链：四无量问答·四回合（7 目）——
CHAIN8 = [
    ('三种众生·钻火喻', '答曰：行者欲学是慈无量心时',
     '先作愿取受乐人相摄心入禅，渐渐增广即见众生皆受乐——如钻火先软草干牛屎，火势转大能烧湿木。'),
    ('乐与喜之异·贫人施宝', '答曰：身乐名乐，心乐名喜',
     '身乐名乐心乐名喜、五识相应乐意识相应喜、粗乐名乐细乐名喜——如先施宝物是乐，教令卖买是喜。'),
    ('舍心易得出离', '复次，如慈、悲、喜心爱深故',
     '慈悲喜爱深故舍众生难；入舍心故易得出离。'),
    ('众生性从痴有·度有多少', '凡夫、声闻行是四无量',
     '菩萨行慈自作福德亦教他作，受果报或作转轮圣王；一佛不度一切众生——度尽则无未来佛断佛种。'),
    ('功德有量·大力士喻', '复次，诸佛从初发心，乃至法尽',
     '佛功德皆作法有限有量，所度亦应有量——如大力士弓势虽大箭远必堕、劫尽大火虽久必灭。'),
    ('无量二种·法印偈', '答曰：“无量”有二种',
     '实无量（虚空涅槃众生性不可量）与可量而力劣者不能量（须弥大海佛能知）；「空拳诳小儿，以度于一切」「不动不依止，是则为法印」。'),
    ('苦不作二分·阿育王弟', '答曰：乐是一切众生所爱重故',
     '乐为众生所爱故作二分，苦不爱念故不分——阿育王弟七日为王，旃陀罗振铃唱死期，不闻不见不觉其乐；针刺一处众乐皆失。'),
]

# —— 章玖链：果报·福极·大悲为母（8 目）——
CHAIN9 = [
    ('慈三昧五功德', '答曰：佛说入是慈三昧',
     '入火不烧、中毒不死、兵刃不伤、终不横死、善神拥护——利益无量众生故得无量福德，生清净处色界。'),
    ('慈报生梵天之由', '答曰：以梵天众生所尊贵',
     '梵天众生所尊贵皆闻皆识；天竺婆罗门法尽愿生梵天——随应度者如是说；断淫欲皆名梵，说梵则摄色界。'),
    ('悲喜舍何不说功德', '答曰：如上譬喻，说一则摄三事',
     '如不妄语摄三事，说慈则已说悲喜舍。'),
    ('慈如王余三如民', '复次，慈是真无量',
     '先慈欲令得乐，见有不得者生悲；欲令离苦得法乐生喜；三事中无憎爱生舍——慈如王，余三如人民。'),
    ('大悲：般若之母诸佛祖母', '复次，慈以乐与众生故',
     '《明网菩萨经》：大悲是一切诸佛菩萨功德之根本，是般若波罗蜜之母、诸佛之祖母——得大悲故得般若，得般若故得作佛。'),
    ('福极之辩：四定配四心', '答曰：诸佛法不可思议',
     '随应度者如是说；又从慈定起向三禅易、悲向虚空处、喜入识处、舍入无所有处——故福极遍净·虚空·识·无所有处。'),
    ('但圣人所得·钝根错说', '如是四无量，但圣人所得',
     '佛知未来弟子钝根错说「但缘欲界无色界无」——为断妄见说四无量在无色界中。'),
    ('收束', '如是种种，略说四无量心',
     '四无量心义略说至此。'),
]

# —— 章拾链：四无色定（6 目）——
CHAIN10 = [
    ('四无色三种：有垢生得行得', '是四无色有三种：一者，有垢',
     '有垢者三十一结所摄；生得者业报生无色界得不隐没无记四众；行得者观色如重病痈疮毒刺，过色相入无边虚空处。'),
    ('云何灭三相·三种色', '答曰：是三种相皆从因缘和合生',
     '三相因缘生故无自性易灭；佛说三种色：可见有对、不可见有对、不可见无对——过色相、灭有对相、不念异相各对一种。'),
    ('阿毗昙分别·四句料简', '是四无色，一常有漏，三当分别',
     '有漏无漏、有报无报、可修不可修、四句料简、见谛断思惟断、身见因、四缘——如《阿毗昙》分中说。'),
    ('摩诃衍四无色', '答曰：与诸法实相共智慧行',
     '与诸法实相共智慧行，是摩诃衍中四无色——下接三问答。'),
    ('何等诸法实相', '答曰：诸法诸法自性空',
     '诸法自性空，即是诸法实相。'),
    ('无色云何空·收束', '答曰：色是眼见、耳闻粗事',
     '色粗事尚能令空，何况不可见无对不觉苦乐——色法分别乃至微尘散灭归空；心心数法一念中不可得，是名四无色定义。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)+len(CHAIN8)+len(CHAIN9)+len(CHAIN10)

# 嵌套辩诤回合：有分身之辩、法空之辩、四无量之辩（共 7 回合）
ROUND_GROUPS = [
    ('有分身之辩', [
        ('问曰：何以故无男女？', '神无别，身有男女异？',
         '答：神已先破身相亦坏——有分身在各分中具足有则头中应有脚；分分在诸分中则身与分无异。'),
        ('问曰：若足等身分，与有分异', '身分与有分不异则无咎？',
         '答：不异则头即是足、不应多作一一作多；因果一故失因果——一异求身不可得，何况男女。'),
    ], '若有男女，为即是身'),
    ('法空之辩', [
        ('问曰：众生空，法不空，是可信', '法自相空则无罪无福，何用学道？',
         '答：反是——有法空故有罪福；实有自性则无可坏、性先有故无生，无罪无福者正堕此过。'),
    ], '若众生有真性者'),
    ('四无量之辩', [
        ('问曰：若尔者，何以不和合二心', '乐喜何以分为二无量？',
         '答：初心未摄未能深爱众生故但与乐；摄心深爱众生故与喜——先乐而后喜。'),
        ('问曰：若尔者，何以不慈、喜次第', '何以慈悲喜舍如此排序？',
         '答：出慈三昧见众生苦，发深爱心怜愍故与深乐——如父母爱子病急爱心转重，故悲在中。'),
        ('问曰：若如是深爱众生', '深爱众生，何以复行舍心？',
         '答：常不舍众生，但舍三心之着——三心忆想无实事；欲令得实乐当发心作佛行六波罗蜜。'),
        ('问曰：菩萨行六波罗蜜', '六度亦不能度尽，何以责三心无实事？',
         '答：作佛时从大愿得大福德果报能大饶益；一佛不度一切——度尽则断佛种；第一义中无众生亦无度，世俗中求第一义如瓦石中求珍宝。'),
    ], '复次，诸法因缘和合生故'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：何以故无男女？',           # 护男女相：即身分别有男女之异
    '问曰：若足等身分，与有分异',     # 护身分与有分不异
    '问曰：众生空，法不空，是可信',   # 难法自相空无罪无福
    '问曰：如经说涅槃一门',           # 引经「涅槃一门」难今说三
    '问曰：是般若波罗蜜论议中',       # 难：但说诸法相空，云何空中起禅
    '问曰：有三种众生：有受乐',       # 难：云何慈观皆乐观悲皆苦
    '问曰：是三种心中，应有福德',     # 难：舍心于众生有何饶益
    '问曰：菩萨行六波罗蜜',           # 引六度难「三心忆想无实事」
    '问曰：若空不可得尽度者',         # 难：少亦俱空何以度少
    '问曰：汝自言“光明变化作无量身',  # 汝自言：光明无量何言所度有量
    '问曰：佛说：“四无量功德',        # 引佛语「福极遍净天」难「慈报生梵天」
    '问曰：色法和合分别因缘故空',     # 难：无色之法云何空
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如阿育王', '不闻、不见'),       # 阿育王弟违陀输七日为王（起锚仅4字：段首第4字即角标㉖，无法再长）
]
CUES = ()

PREF_LEADS = {}

# 节开篇问（升级为问卡）
QCARD_ANCHORS = [
    '问曰：是四无量心云何行',         # 章柒「云何行」小问
    '问曰：摩诃衍中，四无色云何',     # 章拾摩诃衍部分开篇
]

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
    kind = ' nan' if is_nan else ''          # 独立 class，勿拼成 v-qnan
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷实有 49 条，≥40 断言成立

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论释初品中般若波罗蜜')      # 卷首标题（①前截断）
    i_sec30  = find(blocks, '大智度论释般若相义第三十')        # 卷中小节题
    i_volend = find(blocks, '大智度论卷第十八')

    chain_map, n = {}, 0
    for lab, anc, lead in (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN7+CHAIN8):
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
        if '\n' in o: return 'verse'      # 故事区间内的偈颂仍按偈声部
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
        open_stack = []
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
            if i == i_title or i == i_sec30 or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 卷第十八 终 ——</div>')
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
        n = sum(len(blocks[k]['orig']) for k in range(a, b))
        return f'约{n}字' if n < 1000 else f'约{n // 1000}千字'

    # —— 壹 释般若波罗蜜·总定义 ——
    q = blocks[5]
    qtxt = q['orig'].replace('问曰：', '', 1)
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>释般若波罗蜜 · 总定义</h2>
    <span class="meta">五目 · {chars(0, 15)}</span></div>
    <p class="lead">经文一句<b>「于一切法不着故，应具足般若波罗蜜」</b>开卷。龙树连问立义：般若是菩萨知诸法实相之慧；何以名波罗蜜——<b>因中说果</b>；菩萨慧眼未净云何得实相——<b>入海喻</b>与<b>暗室二灯喻</b>；末以〈赞般若波罗蜜偈〉四十句总赞：般若如大火焰四边不可取。</p>''')
    emit_range(0, 4)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(q['trans'])}</p></div>''')
    emit_range(6, 14)
    H.append('</section>')

    # —— 贰 般若相义·摩诃与三乘智慧 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>般若相义 · 摩诃与三乘智慧</h2>
    <span class="meta">九目 · {chars(15, 30)}</span></div>
    <p class="lead">「摩诃」（大）何以独归般若？——<b>佛、菩萨、辟支佛、声闻四大人皆从般若生</b>。智慧分学、无学、非学非无学三种；声闻辟支佛佛三乘智尽到其边故名到彼岸。牛乳攒则成酥、驴乳攒则成尿——外道语初闻似好，久则不妙。</p>''')
    emit_range(15, 29)
    H.append('</section>')

    # —— 叁 破外道 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>破外道 · 戒定慧与空观</h2>
    <span class="meta">八目 · {chars(30, 44)}</span></div>
    <p class="lead">外道戒定慧逐一检破：着我见则无罪福可言；以我心逐禅；<b>观空而取空相</b>；无想定强令心灭；非想处细微有想——<b>尺蠖喻</b>：上无所复依，恐惧失我。外道经听杀盗淫妄，对照佛法慈心等视——生烦恼处与灭烦恼处，有若天地。</p>''')
    emit_range(30, 43)
    H.append('</section>')

    # —— 肆 入佛法三门 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>入佛法三门 · 蜫勒·阿毗昙·空</h2>
    <span class="meta">九目 · {chars(44, 62)}</span></div>
    <p class="lead">佛语种种异说何以不相违背？——智者入<b>三门</b>：蜫勒门（随相门、对治门）、阿毗昙门、空门（生空法空）。随相门如「诸恶莫作」偈——说自净其意则诸心数法已说；对治门如说病知药——四倒摄四念处，三毒摄一切结使。</p>''')
    emit_range(44, 61)
    H.append('</section>')

    # —— 伍 空门攻防 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>空门攻防 · 无常与邪见之辩</h2>
    <span class="meta">九目 + 五回合 · {chars(62, 89)}</span></div>
    <p class="lead">全卷攻防最密集处：<b>无常之辩</b>——「世间无常」何以也是邪见（对治悉檀非第一义）；<b>论力梵志</b>夜撰五百难，佛指身后摇扇的鹿头比丘；摩诃衍空门与邪见的<b>五重拣别</b>——不破不坏、不取空相、从慈爱生、有空空三昧、先修功德；末以<b>田舍人盐喻</b>收尾。</p>''')
    emit_range(62, 88)
    H.append('</section>')

    # —— 陆 一相与种种相 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>一相与种种相 · 地相之辩</h2>
    <span class="meta">十二目 + 四回合 · {chars(89, 121)}</span></div>
    <p class="lead"><b>虽知一相亦知种种相，是名般若。</b>地相之辩四回合：地不在四法中、亦不离四法；「无相即是相」之难以<b>前火木喻</b>破——无相破诸相亦自灭。末以百二法门至一百七十八沙门果的列举，见「种种相」之广。</p>''')
    emit_range(89, 120)
    H.append('</section>')

    # —— 柒 实相独名 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>实相独名 · 何以偏指般若</h2>
    <span class="meta">二回合 + 一目 · {chars(121, 127)}</span></div>
    <p class="lead">世俗经书、外道九十六种、声闻三藏皆说实相，何以独名般若波罗蜜？——世俗非实、外道堕邪见、声闻智慧不具足不利；菩萨<b>舍净不净常无常诸观</b>，直观众缘实相，不着不得。</p>''')
    emit_range(121, 126)
    H.append('</section>')

    # —— 捌 行者云何得般若 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>行者云何得般若 · 五度与无所得</h2>
    <span class="meta">十目 + 二回合 · {chars(127, 151)}</span></div>
    <p class="lead">般若无相无得，云何能得？——<b>佛以方便说法</b>：如绝崖险道假梯能上、深水因船得渡。五度次第开善门；一度或多度皆得（相应随行、随时别行）；末归于<b>无所得</b>：诸佛怜愍众生随俗说行，非第一义。</p>''')
    emit_range(127, 150)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 释般若波罗蜜·总定义', CHAIN1), ('sec-2', '贰 摩诃与三乘智慧', CHAIN2),
                             ('sec-3', '叁 破外道·戒定慧与空观', CHAIN3), ('sec-4', '肆 入佛法三门', CHAIN4),
                             ('sec-5', '伍 空门攻防', CHAIN5), ('sec-6', '陆 一相与种种相', CHAIN6),
                             ('sec-7', '柒 实相独名', CHAIN7), ('sec-8', '捌 行者云何得般若', CHAIN8)]:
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

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论释初品中三十七品')      # 卷首标题（①前截断）
    i_volend = find(blocks, '大智度论卷第十九')

    chain_map, n = {}, 0
    for lab, anc, lead in (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN7+CHAIN8
                           +CHAIN9+CHAIN10+CHAIN11+CHAIN12+CHAIN13+CHAIN14):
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
        if '\n' in o: return 'verse'      # 故事区间内的偈颂仍按偈声部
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
        open_stack = []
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
            if i == i_title or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 卷第十九 终 ——</div>')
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
        n = sum(len(blocks[k]['orig']) for k in range(a, b))
        return f'约{n}字' if n < 1000 else f'约{n // 1000}千字'

    # —— 壹 三十七品通三乘 ——
    q = blocks[5]
    qtxt = q['orig'].replace('问曰：', '', 1)
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>三十七品通三乘</h2>
    <span class="meta">八目 · {chars(0, 17)}</span></div>
    <p class="lead">开卷一问直指要害：三十七品明明是声闻辟支佛道，<b>何以在菩萨道中讲？</b>——菩萨应学一切道，九地学而不取证、佛地亦学亦证；龙王降雨普雨天下，雨无差别，根大者多受；末以<b>「世间即是涅槃」</b>立菩萨别义：般若箭射三解脱门，方便箭射般若箭令不堕。</p>''')
    emit_range(0, 4)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(q['trans'])}</p></div>''')
    emit_range(6, 16)
    H.append('</section>')

    # —— 贰 何以说三十七 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>何以说三十七</h2>
    <span class="meta">六目 · {chars(17, 25)}</span></div>
    <p class="lead">四念处即能得道，何以啰嗦出三十七？——众生心种种、结使种种、所乐所解种种：<b>如药师不得以一药治众病</b>；「非汝物莫取」一语可度一比丘，亦可信力大故一时总说三十七。<b>十法为根本</b>：信戒思惟精进念定慧除喜舍。</p>''')
    emit_range(17, 24)
    H.append('</section>')

    # —— 叁 三十七品次第 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>三十七品次第 · 如入道之行进</h2>
    <span class="meta">四目 + 一回合 · {chars(25, 31)}</span></div>
    <p class="lead">排序何以念处在前、道在后？——<b>不颠倒</b>：三十七品正是初欲入道的行进图：念处持法→正勤发功→如意足调心→五根生→五力转→七觉调→<b>入涅槃无为城，是时名为道</b>。</p>''')
    emit_range(25, 30)
    H.append('</section>')

    # —— 肆 四念处·身念处 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>四念处 · 身念处</h2>
    <span class="meta">十一目 · {chars(31, 53)}</span></div>
    <p class="lead">四观正对四颠倒：<b>观身不净、观受是苦、观心无常、观法无我</b>——不少不多。身念处以五种不净铺开（生处·种子·自性·自相·究竟，各配一偈）：「倾海洗此身，不能令香洁」「如漏囊盛物」；末以身<b>不自在故无我</b>收束。</p>''')
    emit_range(31, 52)
    H.append('</section>')

    # —— 伍 受念处 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>受念处</h2>
    <span class="meta">六目 + 二回合 · {chars(53, 64)}</span></div>
    <p class="lead">众生贪身只为乐受——而<b>乐受皆从颠倒生</b>：一斗蜜投之大河则失气味；<b>无漏乐之辩</b>两回合：无常即苦为有漏法说、<b>羊近于虎</b>得好草美水不能肥。</p>''')
    emit_range(53, 63)
    H.append('</section>')

    # —— 陆 心念处 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>心念处</h2>
    <span class="meta">五目 · {chars(64, 71)}</span></div>
    <p class="lead">谁在受乐？——心；而心<b>一念不住</b>：过去已灭、未来不生、现在疾逝。如新衣初着日若不故、十岁应常新——<b>与新俱有，微故不觉</b>。心无常最易得，是名心念处。</p>''')
    emit_range(64, 70)
    H.append('</section>')

    # —— 柒 法念处·无我之辩 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>法念处 · 无我之辩</h2>
    <span class="meta">二目 + 二回合 · {chars(71, 79)}</span></div>
    <p class="lead">心属谁？谁使心？——观已<b>不见有主</b>。「应有我使心」之难起<b>神我之辩</b>：更有使我者则无穷、则有两神；神无相故无——如火性能烧物，不假于人。</p>''')
    emit_range(71, 78)
    H.append('</section>')

    # —— 捌 三种念处·阿毗昙分别 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>三种念处 · 阿毗昙分别</h2>
    <span class="meta">五目 · {chars(79, 96)}</span></div>
    <p class="lead">四念处三种：<b>性</b>（唯智慧自性）、<b>共</b>（因缘生道）、<b>缘</b>（以所缘分）——随后是全卷最细密的阿毗昙分别：色非色、有漏无漏、三世摄、四句料简，「如《千难》中广说」。</p>''')
    emit_range(79, 95)
    H.append('</section>')

    # —— 玖 内外之辩 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>内外之辩</h2>
    <span class="meta">二目 + 四回合 · {chars(96, 108)}</span></div>
    <p class="lead">内外已摄尽，何以复说内外观？——<b>四问四答</b>：内自身外他身；身受外心受内；缘外法名外心；缘外法及无为名外法。别相总相了不可得，所观已竟。</p>''')
    emit_range(96, 107)
    H.append('</section>')

    # —— 拾 四正勤·四如意足 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>四正勤 · 四如意足</h2>
    <span class="meta">六目 · {chars(108, 118)}</span></div>
    <p class="lead">四种精进何以独称「正勤」？——<b>心勇发动，畏错误故</b>。如意足如<b>美食得盐</b>、<b>二足得好马好车</b>——智定力等，所愿皆得；欲、精进、心、思惟四种为主得定。</p>''')
    emit_range(108, 117)
    H.append('</section>')

    # —— 拾壹 五根五力·七觉·八道（声闻分别） ——
    H.append(f'''<section class="chapter" id="sec-11">
    <div class="ch-head"><span class="num">拾壹</span><h2>五根五力 · 七觉 · 八道（声闻分别）</h2>
    <span class="meta">八目 · {chars(118, 133)}</span></div>
    <p class="lead">五根五力与心常共相应；七觉以阿毗昙法重说；八道分<b>戒定慧三分</b>；<b>五种邪命</b>——诈现异相、自说功德、占相吉凶、高声现威、称说供养。三十七品配诸地：初禅全具，有顶欲界二十二。</p>''')
    emit_range(118, 132)
    H.append('</section>')

    # —— 拾贰 摩诃衍·菩萨四念处 ——
    H.append(f'''<section class="chapter" id="sec-12">
    <div class="ch-head"><span class="num">拾贰</span><h2>摩诃衍 · 菩萨四念处</h2>
    <span class="meta">七目 · {chars(133, 148)}</span></div>
    <p class="lead">同是四念处，菩萨云何观？——观身如<b>行厕</b>、身车<b>识牛所牵</b>；不应惜身命，空故无相、无相故无作得入<b>无作智门</b>；心性本净客尘所染；法如虚空如幻，<b>性净不相污染</b>。</p>''')
    emit_range(133, 147)
    H.append('</section>')

    # —— 拾叁 菩萨五根五力 ——
    H.append(f'''<section class="chapter" id="sec-13">
    <div class="ch-head"><span class="num">拾叁</span><h2>菩萨五根五力</h2>
    <span class="meta">七目 · {chars(148, 157)}</span></div>
    <p class="lead">信根信一切法<b>如旋火轮、如空拳诳小儿</b>；精进得等精进直进不转；定根游戏诸禅定出入无碍；慧根<b>于世间无忧、于涅槃无喜</b>——末以善知众生诸根、天魔外道不能沮坏收五力。</p>''')
    emit_range(148, 156)
    H.append('</section>')

    # —— 拾肆 菩萨七觉分·八圣道 ——
    H.append(f'''<section class="chapter" id="sec-14">
    <div class="ch-head"><span class="num">拾肆</span><h2>菩萨七觉分 · 八圣道</h2>
    <span class="meta">八目 + 四回合 · {chars(157, 176)}</span></div>
    <p class="lead">七觉以空观重讲：真喜非实、<b>戏论尽舍</b>；正思惟<b>断一切思惟分别</b>——乃至思惟佛亦是邪。<b>去业之辩</b>四回合：已过、未至、今去处求去业不可得——一切业空，是名正业。</p>''')
    emit_range(157, 175)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 三十七品通三乘', CHAIN1), ('sec-2', '贰 何以说三十七', CHAIN2),
                             ('sec-3', '叁 三十七品次第', CHAIN3), ('sec-4', '肆 四念处·身念处', CHAIN4),
                             ('sec-5', '伍 受念处', CHAIN5), ('sec-6', '陆 心念处', CHAIN6),
                             ('sec-7', '柒 法念处·无我之辩', CHAIN7), ('sec-8', '捌 三种念处·阿毗昙分别', CHAIN8),
                             ('sec-9', '玖 内外之辩', CHAIN9), ('sec-10', '拾 四正勤·四如意足', CHAIN10),
                             ('sec-11', '拾壹 五根五力·七觉·八道', CHAIN11), ('sec-12', '拾贰 摩诃衍·菩萨四念处', CHAIN12),
                             ('sec-13', '拾叁 菩萨五根五力', CHAIN13), ('sec-14', '拾肆 菩萨七觉分·八圣道', CHAIN14)]:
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

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 39, f'注释解析异常: {len(TERMS)}'   # 本卷 notes 实有 39 条（①—㊴），按实际放宽断言

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论释初品中三三昧')          # 卷首标题（①前截断）
    i_sec33  = find(blocks, '大智度论释初品中四无量义第三十三')  # 卷中小节题
    i_volend = find(blocks, '大智度论卷第二十')

    chain_map, n = {}, 0
    for lab, anc, lead in (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN7+CHAIN8+CHAIN9+CHAIN10):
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
        if '\n' in o: return 'verse'      # 故事区间内的偈颂仍按偈声部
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
        open_stack = []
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
            if i == i_title or i == i_sec33 or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第二十 终 ——</div>')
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
        n = sum(len(blocks[k]['orig']) for k in range(a, b))
        return f'约{n}字' if n < 1000 else f'约{n // 1000}千字'

    # —— 壹 涅槃城三门 ——
    q = blocks[6]
    qtxt = q['orig'].replace('问曰：', '', 1)
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>涅槃城三门 · 承上总起</h2>
    <span class="meta">五目 · {chars(0, 12)}</span></div>
    <p class="lead">三十七品是趣涅槃道，涅槃城有<b>空、无相、无作</b>三门；四禅等八种法是<b>助开门法</b>——如御者试马，曲折随意然后入阵。实观难得，先说得解观：得解观中心柔软，易得实观。</p>''')
    emit_range(0, 5)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(q['trans'])}</p></div>''')
    emit_range(7, 11)
    H.append('</section>')

    # —— 贰 空门·无我我所 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>空门 · 无我我所</h2>
    <span class="meta">三目 · {chars(12, 17)}</span></div>
    <p class="lead">观诸法<b>无我我所空</b>，无有作者无有受者，是名空门。男女一异之相审谛观之都不可得——六种和合中强名为男强名为女：<b>如六狗各各不能生师子，和合亦不能生</b>。</p>''')
    emit_range(12, 16)
    H.append('</section>')

    # —— 叁 有分身之辩·无相门无作门 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>有分身之辩 · 无相门无作门</h2>
    <span class="meta">二目 + 二回合 · {chars(17, 29)}</span></div>
    <p class="lead">「即身分别有男女之异」之难起<b>有分身之辩</b>：各分中具足有则头中有脚，分分在诸分中则身与分无异；一异求身不可得——<b>骨锁相连皮肉覆，机关动作如木人</b>。如是诸相是无相门，知无相都无所作是无作门。</p>''')
    emit_range(17, 28)
    H.append('</section>')

    # —— 肆 三昧与解脱门 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>三昧与解脱门</h2>
    <span class="meta">七目 · {chars(29, 49)}</span></div>
    <p class="lead">智慧何以名三昧？——不住定中则是<b>狂慧</b>；住定则破烦恼得实相。三解脱门亦名解脱门：行是法时得解脱到无余涅槃。<b>三昧如王，智慧如大臣</b>；空二行、无相四行、无作二行；在九地中无漏性故。</p>''')
    emit_range(29, 48)
    H.append('</section>')

    # —— 伍 二种空义·法空之辩 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>二种空义 · 法空之辩</h2>
    <span class="meta">六目 + 一回合 · {chars(49, 70)}</span></div>
    <p class="lead">众生空、法空二种空义。「法自相空则无罪无福何用学道」之难：<b>反是——有法空故有罪福</b>，实有自性则无可坏。空中取相生憍慢则学无相，无相生戏论则入无作；<b>城有三门，一人身不得一时从三门入</b>——见多说空、爱多说无作、爱见等说无相。</p>''')
    emit_range(49, 69)
    H.append('</section>')

    # —— 陆 四禅分别·空中起禅 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>四禅分别 · 空中起禅</h2>
    <span class="meta">六目 · {chars(70, 83)}</span></div>
    <p class="lead">四禅分<b>净禅、无漏禅</b>；阿毗昙分别心心数法、觉观相应、四缘次第。般若论中但说诸法相空，菩萨云何于空中起禅？——五欲五盖从因缘生故<b>舍之甚易</b>；不以取相爱着行禅，如服药除病不以美——<b>譬如有毒，能治诸毒</b>。</p>''')
    emit_range(70, 82)
    H.append('</section>')

    # —— 柒 四无量心·名义与三缘 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>四无量心 · 名义与三缘</h2>
    <span class="meta">九目 · {chars(83, 109)}</span></div>
    <p class="lead">慈悲喜舍各除一失（瞋恼不悦爱憎）。四禅中已有何以别说？——<b>如囊中宝物，不开出则人不知</b>。慈以主得名，如业但以思得名；<b>慈有三种缘：众生缘、法缘、无缘</b>——如给贫人或与财物、或与金银、或与如意真珠。</p>''')
    emit_range(83, 108)
    H.append('</section>')

    # —— 捌 四无量问答·四回合 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>四无量问答 · 乐喜舍之辩</h2>
    <span class="meta">七目 + 四回合 · {chars(109, 144)}</span></div>
    <p class="lead">慈观皆乐、悲观皆苦何以反实情？——<b>取相摄心入禅，渐渐增广</b>，如钻火先软草后湿木。乐喜之辩、舍心之辩、忆想无实事之辩<b>四回合</b>；<b>阿育王弟七日为王不见不闻</b>——苦力多乐力弱，针刺一处众乐皆失。</p>''')
    emit_range(109, 143)
    H.append('</section>')

    # —— 玖 果报·福极·大悲为母 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>果报 · 福极 · 大悲为母</h2>
    <span class="meta">八目 · {chars(144, 166)}</span></div>
    <p class="lead">慈三昧现在<b>五功德</b>（入火不烧、中毒不死、兵刃不伤、终不横死、善神拥护）；慈报生梵天随婆罗门机说；<b>大悲是般若波罗蜜之母、诸佛之祖母</b>；四无量福极遍净·虚空·识·无所有处。</p>''')
    emit_range(144, 165)
    H.append('</section>')

    # —— 拾 四无色定 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>四无色定</h2>
    <span class="meta">六目 · {chars(166, 202)}</span></div>
    <p class="lead">有垢·生得·<b>行得</b>三种；过色相、灭有对相、不念异相得<b>无边虚空处</b>。阿毗昙四句料简之后，摩诃衍四无色<b>与诸法实相共智慧行</b>——色粗事尚能空，何况不可见无对不觉苦乐；微尘散灭归空，一念中不可得。</p>''')
    emit_range(166, 201)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 涅槃城三门', CHAIN1), ('sec-2', '贰 空门·无我我所', CHAIN2),
                             ('sec-3', '叁 有分身之辩·无相无作', CHAIN3), ('sec-4', '肆 三昧与解脱门', CHAIN4),
                             ('sec-5', '伍 二种空义·法空之辩', CHAIN5), ('sec-6', '陆 四禅分别·空中起禅', CHAIN6),
                             ('sec-7', '柒 四无量·名义与三缘', CHAIN7), ('sec-8', '捌 四无量问答·四回合', CHAIN8),
                             ('sec-9', '玖 果报·福极·大悲为母', CHAIN9), ('sec-10', '拾 四无色定', CHAIN10)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷十八已重写；CSS/JS 沿用模板） ----------------
VOL_TITLES = ['序·缘起义','如是我闻总说','住王舍城','菩萨义','摩诃萨埵','十喻','佛土愿','放光','放光(余)','十方菩萨来',
 '舍利弗因缘','檀·法施(余)','尸罗波罗蜜','尸罗(余)','羼提·忍辱','毗梨耶·精进','禅波罗蜜','般若波罗蜜','三十七品','三三昧·四无量·四无色',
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 20  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十</b>（三三昧·四无量·四无色）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>承卷十九三十七品：道已说，次说<b>涅槃城三门</b>——空、无相、无作（三三昧）；四禅、四无量、四无色等是<b>助开门、试心之方便</b>（如御者试马）。八背舍、八胜处、九次第定、十一切处在下卷展开。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：三门与四心</h3>
    <p>三三昧与三解脱门<b>同体二名</b>；摩诃衍中是一法——空中取相则塞，除相从无相门入。四无量心各有对治（瞋恼不悦爱憎）；慈有<b>众生缘、法缘、无缘</b>三品；大悲是<b>般若之母、诸佛之祖母</b>。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷阿毗昙式四句料简密集（章陆、章拾），可选读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹承上总起（10 分钟）→ ② 贰叁空门与有分身之辩（15 分钟）→ ③ 肆三昧与解脱门（10 分钟）→ ④ <b>伍二种空义·法空之辩</b>精读（15 分钟）→ ⑤ <b>柒捌玖四无量</b>精读（25 分钟，含四回合与阿育王弟故事）→ ⑥ 拾四无色选读（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">三门是一法</div><div class="sub">空·无相·无作三转</div><div class="tap">点击展开</div></div>
    <div class="back">摩诃衍中三解脱门是一法：观诸法空是空；于空中不可取相，空转名无相；无相中不为三界生作，无相转名无作。城有三门，一人身不得一时从三门入——直入事办，取相则通涂更塞。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">大悲是般若之母</div><div class="sub">诸佛之祖母</div><div class="tap">点击展开</div></div>
    <div class="back">《明网菩萨经》：大悲是一切诸佛菩萨功德之根本，是般若波罗蜜之母、诸佛之祖母——菩萨以大悲心故得般若波罗蜜，得般若波罗蜜故得作佛。慈如王，悲喜舍如人民随从。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不动不依止是法印</div><div class="sub">空拳诳小儿，以度一切</div><div class="tap">点击展开</div></div>
    <div class="back">「我坐道场时，智慧不可得，空拳诳小儿，以度于一切」——常念常空相是人非行道；若分别忆想则是魔罗网；不动不依止，是则为法印。佛度众生亦然：实无量与可量而力劣者不能量，二种无量。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="不住定中则是狂慧，多堕邪疑无所能作；住定中则能破诸烦恼得诸法实相。禅定中无此三法则还退失堕生死——故三解脱门佛说名为三昧，亦名解脱门（行是法时得解脱故）。"><b>问一</b>智慧观空，何以名三昧？</div>
  <div class="qz" data-a="反是：有法空故有罪福。若法实有自性则无可坏，性先有故无生，无生灭则无罪福——那才真正无人学道。且法空中亦无法空相，得法空心着故生此难。"><b>问二</b>「法自相空则无罪无福，何用学道」如何破？</div>
  <div class="qz" data-a="梵天众生所尊贵，皆闻皆识；佛在天竺，婆罗门法所有福德尽愿生梵天——随应度者如是说。又断淫欲天皆名为梵，说梵则摄四禅四无色定。"><b>问三</b>佛说福极遍净天，何以又说慈报生梵天？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十一</b>　<b>八背舍</b>——初二背舍观内外身不净、第三净背舍身作证，后五为四无色定及灭受想定；八胜处、九次第定、十一切处次第展开，禅观地图继续向细处走。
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
<div class="credits">生成自 split/20.md 双语对勘版与 split/20.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十八（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d20-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d20-trans')}catch(e){}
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
<title>大智度论 · 卷二十 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第二十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">涅槃城三门 — 空门男女之辩 — 三昧解脱 — 二种空义 — 空中起禅 — 四无量心 — 乐喜舍之辩 — 大悲为母 — 四无色定</div>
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
