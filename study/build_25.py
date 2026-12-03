#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十五（四无所畏释论）教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_25.py split/25.md split/25.notes.md study/25.html

卷二十五结构（通读 split/25.md 后手工标注）：
    章壹   四无畏列名——佛四番诚言：一切正智人、一切漏尽、说障法、
           说尽苦道；若有如实难者「不见是微畏相」，众中师子吼转梵轮
    章贰   说四无畏的因缘——断「一切智」之难；佛未出时外道苦行欺诳
           （萤火喻、孙陀利谤）；四无畏体：初二自功德、后二利众生
    章叁   力与无畏之别——广说是力略说是无畏、能有所作是力堪受问难
           是无畏、转轮圣王七宝喻、良医知方合药喻，层层对举
    章肆   云何知佛无畏——无所畏之定义；将御大众（摄舍苦软）；降伏
           庵跋咤长爪等大论议师；王臣婆罗门皆弟子；鬼神龙王降化·
           菩提树下按地降魔
    章伍   世间五畏佛皆无——弊家生（王种中生）、弊生处（中国生）、
           恶色（金色光润）、无威仪、粗恶语（佛语柔软一味）
    章陆   十力无畏相摄·正遍知——一智在十处，四处出用即四无畏；
           三藐三佛陀；谁敢来难、论何等法（十八大经书·十四难）
    章柒   漏·障道·道·阿梨沙——三漏七漏；障道法通善不善无记；
           诸家道说七家；安立阿梨沙住处（自利利他、三转十二行）
    章捌   众中师子吼——八众；破「屏处说法」议；师子王十八相；
           佛师子喻（三十七品配狮子身相）；吼之效果；佛师子吼与
           师子吼四差别；二十事故名师子吼
    章玖   转梵轮——梵轮转三义；法轮具足（四念处为毂五根五力为辐）；
           佛与转轮圣王相似之辩；佛于王九番殊胜；宝轮法轮对简；
           梵轮五义；梵轮法轮之异
    章拾   空义与摩诃衍·菩萨十力四无畏——无畏性；四无畏次第三番；
           般若空问难（引中论偈）；摩诃衍佛自说尽知遍知；菩萨十力
           与菩萨四无畏列名
    章拾壹 四无碍智——义法辞乐说四无碍（声闻位地分判）；名义离合
           之辩；何以复说无碍；摩诃衍菩萨四无碍（实相不可说、依法
           不依人、一切语言、一字中说一切字）；八万四千治法；
           毛孔说法·工巧技术；结劝

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
本卷无【经】/【论】交替，直接以论释开卷；中论偈一处入偈声部；
卷首「问曰：」独立成行一处、段尾悬「答曰：」一处、段尾「问曰」一处，
均由模板合并/移挂机制处理。标注取舍（宁保守）：萤火·孙陀利谤与
降魔降伏鬼神两块叙事密度最高标「缘」，其余譬如皆嵌论释段不标；
「问曰：是何人」独立短块列入「十力无畏相摄之辩」作第二回合。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 无参运行使用默认路径（与 build_18/19/20/21 一致，供 apply_fix 复验门调用）
    _HERE = os.path.dirname(os.path.abspath(__file__))
    _BASE = os.path.dirname(_HERE)
    SRC = os.path.join(_BASE, 'split', '25.md')
    NOTES = os.path.join(_BASE, 'split', '25.notes.md')
    OUT = os.path.join(_HERE, '25.html')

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

# ---------------- 2. 语义标注层 ◆ 卷二十五（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊴）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：四无畏列名（4 目）——
CHAIN1 = [
    # 段首第 5 字即角标①，锚点截至角标本身（find 按原文匹配，不受 termify 影响；
    # 若只写「四无畏」会先命中卷首标题块「…释初品中四无畏义第四十…」）
    ('第一无畏：一切正智人', '四无所畏①者',
     '佛作诚言「我是一切正智人」，若有沙门婆罗门天魔梵如实难言「是法不知」——不见微畏相，众中师子吼转梵轮，实不能转。'),
    ('第二无畏：一切漏尽', '佛作诚言：“我一切漏尽',
     '若有人如实指「是漏不尽」——不见微畏相；诸众实不能转。'),
    ('第三无畏：说障法', '佛作诚言：“我说障法',
     '若有人辩「受是障法，不障道」——不见微畏相；佛于障道法之说无所畏。'),
    ('第四无畏：说尽苦道', '佛作诚言：“我所说圣道',
     '我所说圣道能出世间、随道能尽诸苦——不见微畏相；四番诚言，即四无畏体。'),
]

# —— 章贰链：说四无畏的因缘（4 目）——
CHAIN2 = [
    ('断「一切智」之难', '答曰：有人言',
     '佛自称一切智，而世间经书技术智巧无量——众生或存此难，佛将无有畏？为断疑妄故说四无所畏。'),
    ('外道苦行·萤火喻·孙陀利谤', '复次，若佛未出',
     '佛未出时外道以苦行（食果菜草根牛屎、卧棘、五热炙身）欺诳求道人——如萤火照世；日出则明灭，失供养故谤佛（孙陀利经）。'),
    ('灭谤故自说实功德', '佛欲灭如是等诽谤故',
     '为灭诽谤，佛自说实功德四无所畏——四番「无有能如实言，我不畏是事」。'),
    ('四无畏体：智断具足', '略说是四无所畏体',
     '正知一切法、尽一切漏习、说一切障道法、说尽苦道；初二自功德具足，后二利益众生；一三四说智、二说断——智断具足，所为事毕。'),
]

# —— 章叁链：力与无畏之别（2 目）——
CHAIN3 = [
    ('力与无畏之别（上）', '答曰：广说佛诸功德',
     '广说是力，略说是无畏；能有所作是力、堪受问难是无畏——如转轮圣王七宝是力、降伏四天下是无畏，如良医知方是力、合药与人是无畏。'),
    ('力与无畏之别（下）', '无能沮坏是名力',
     '十八不共法是力、显发于外是无畏；遍通达法性是力、即时能答是无畏；破魔众是力、破外道论议师是无畏——种种因缘分别力无畏。'),
]

# —— 章肆链：云何知佛无畏（4 目）——
CHAIN4 = [
    ('无所畏的定义', '答曰：得无所疑',
     '得无所疑、无所忌难，智慧不却不没，衣毛不竖，在在法中如说即作——是无畏。'),
    ('将御大众·摄舍苦软', '答曰：若有所畏',
     '若有畏不能将御大众——佛能摄能舍、能苦切治能软语教；如一时驱遣舍利弗目连，还复怜愍心受。'),
    ('降伏大论议师', '若有所忌难者',
     '庵跋咤、长爪、萨遮祇尼揵、蜫卢坻等住憍慢山顶的狂论师，如狂象无所护惜——佛皆降伏；若有畏则不能尔。'),
    ('王臣鬼神皆弟子·按地降魔', '及憍陈如等五出家人',
     '五比丘千仙人百千释子、诸大国王、婆罗门师仰、大鬼神大龙王鸯掘魔罗皆降化；菩提树下魔王军众担山吐火——佛以手指按地，眴息之顷即皆消灭。'),
]

# —— 章伍链：世间五畏佛皆无（5 目）——
CHAIN5 = [
    ('所畏法：五种世间畏', '复次，且置是佛功德',
     '世间所畏者：弊家生、弊生处、恶色、无威仪、粗恶语——佛于所畏法一切已拔根本。'),
    ('王种中生', '弊家生者，如首陀罗',
     '首陀罗担死人除粪养鸡猪，在大众中多怖畏；佛从顶生王快见王等转轮圣王种中生——是故无所畏。'),
    ('中国生·金色身', '弊生处者，安陀罗',
     '边国（裸国、小月氏、安息、大秦）生者多怖畏，佛在迦毗罗婆中国生；身色枯瘦人不喜见，佛金色光润如火照赤金山。'),
    ('威仪具足', '无威仪者，进止行步坐起',
     '行住坐卧无有人仪则有怖畏——佛无是事。'),
    ('佛语柔软·一味', '粗恶语者，有人恶音声',
     '恶音蹇吃无次第则多怖畏；佛语真实柔软、次第易了、胜迦陵频伽音，随他心、随解脱，久久皆入涅槃故一味——佛于语中无所畏。'),
]

# —— 章陆链：十力无畏相摄·正遍知（3 目）——
CHAIN6 = [
    ('一智在十处', '答曰：一智在十处',
     '十力中已含无畏？一智在十处名十力，如一人知十事随事受名；十力四处出用即四无畏——是处非处力、漏尽力即初二无畏，余八力是三、四无畏。'),
    ('正遍知：三藐三佛陀', '正遍知者，知一切法不颠倒',
     '知一切法不颠倒、正不邪，如余过去诸佛；世间天人所不能知，佛能遍知故名三藐三佛陀。'),
    ('谁敢来难·论何等法', '答曰：是中佛说',
     '难者是谁？沙门婆罗门天魔梵、乃至欲与佛论者；论何等法？外道十八大经书、须弥山斤两、十四难、异法种种因缘——皆「如实」难。'),
]

# —— 章柒链：漏·障道·道·阿梨沙（4 目）——
CHAIN7 = [
    ('漏：三漏七漏', '何等是漏？漏名三漏',
     '漏名三漏（欲漏有漏无明漏），复次六情中出垢心相应心数法，《一切漏障经》分别说七漏。'),
    ('障道法：通善不善无记', '障道法，名诸有漏业',
     '有漏业烦恼恶道报障；为世间故布施持戒、味禅——凡能障涅槃者，不论善不善无记皆名障道法。'),
    ('道：诸家异说', '有人言：“道名二法',
     '道是圣定慧二法？三聚道？四圣谛？五根？六出性？七觉意？八圣道？论议师言一切无漏道达到涅槃。'),
    ('安立阿梨沙住处', '答曰：自功德具足',
     '何以至诚言安住圣主处？自功德具足亦令众生得安乐——自利利他俱足；灭二恶、三转十二行四圣谛、除一切疑难，名安立阿梨沙住处。'),
]

# —— 章捌链：众中师子吼（6 目）——
CHAIN8 = [
    ('八众', '“众中师子吼”者',
     '众名八众：沙门婆罗门刹利天四天王三十三天魔梵；闻佛音声者尽皆是众，故经言「若复余众」。'),
    ('破「屏处说法」之议', '复次，有人言：“佛独屏处',
     '有人妄议佛独屏处说法——佛于大众中至诚言我有十力四无所畏，又昭示「有疑不信者悉来，我当解释」。'),
    ('师子王十八相', '“师子吼”者，如师子王',
     '清净种生、深山大谷住、方颊大骨、齿密齐利、髦发光润……十八相庄严的兽中之王。'),
    ('佛师子喻：功德配身相', '佛师子亦如是',
     '佛师子从六度古四圣种中生、寂灭禅定谷中住：一切种智为头、无漏正见为目、四无畏为牙、三十七品为齿、十八不共法为鬃毛、十力为身——本卷最美的比喻。'),
    ('师子吼的效果', '依是十力广度众生',
     '示晨朝相、威外道、觉众生四谛中睡、开异学邪见道——行邪者怖、信正者喜；闻四谛师子吼皆生厌心，厌故得离，离故入涅槃。'),
    ('佛师子吼与师子吼四差别', '复次，佛师子吼及师子吼有差别',
     '师子吼令众兽若死若近死苦，佛师子吼得免死畏；声粗恶与柔软、闻者怖与喜；二十事故（依止十力、破魔钩、说法不空……）名佛语师子吼。'),
]

# —— 章玖链：转梵轮（5 目）——
CHAIN9 = [
    ('梵·轮·转三义', '“转梵轮”者',
     '清净故名梵；佛智慧及智慧相应法名轮；佛之所说、受者随法行，是名转。'),
    ('法轮具足：三十七品为轮', '是轮以具足四念处为毂',
     '四念处为毂、五根五力为辐、四如意足为辋、三解脱为榍、七觉意为璎珞——能怖魔轮、破十二因缘节解轮、坏生死轮。'),
    ('佛与转轮圣王相似', '答曰：如王清净不杂种',
     '复次，佛转法轮，如转轮圣王转宝轮。——香汤灌顶转宝轮与智慧甘露灌智首转法轮；宝藏军容与法藏八万四千法聚军；主兵大臣与舍利弗弥勒大将——本卷最长的一组对喻。'),
    ('佛于王殊胜·宝轮法轮对简', '复次，佛于转轮圣王有殊胜',
     '王不离烦恼佛永离、王没老死泥佛已出、王四天下佛无量世界、王财宝自在佛心宝自在；宝轮欺诳法轮坚实、宝轮有漏法轮无漏、王死后轮不转佛灭度后法轮犹转。'),
    ('梵轮五义·梵轮法轮异', '复次，“梵”名广',
     '梵名广、四梵行心说、梵天请转、憍陈如得道声彻梵天、贵梵者欢喜——五义名梵轮；梵轮现四无量心示四禅，法轮示四谛三十七品。'),
]

# —— 章拾链：空义与摩诃衍·菩萨十力四无畏（5 目）——
CHAIN10 = [
    ('无畏性', '答曰：佛初得道时',
     '何法是无畏性？佛初得道时得一切佛法，未来世得四无所畏智相应法名无所畏——如布施时思相应舍法生。'),
    ('四无畏次第', '答曰：初无畏中',
     '示人知一切法→知法故我漏尽→漏尽故知障法→断障故说道；如示药师一切药草、一切病灭、禁忌、所应食。'),
    ('般若空与分别说·中论偈', '答曰：佛法中不可得空',
     '般若说五众十力皆空，云何分别说相？——不可得空于诸法无所碍，因空说一切佛法，如虚空无所有而万物依以长成；如药草但为差病不为求药相。'),
    ('摩诃衍：佛自说尽知遍知', '答曰：是十力、四无所畏中',
     '摩诃衍以尽知遍知说十力四无畏；声闻亦说尽知——然论议师代佛说，摩诃衍中佛自说；声闻合四谛十二因缘，摩诃衍合大悲实相不生不灭。'),
    ('菩萨十力·菩萨四无畏', '答曰：有。何者是',
     '菩萨亦有十力：发一切智心力、不舍众生力、大悲力、大精进力、禅定力、智慧力、不厌生死力、无生法忍力、解脱力、无碍智力；四无畏由闻持陀罗尼、知法药知根、无难相、恣问皆答。'),
]

# —— 章拾壹链：四无碍智（10 目）——
CHAIN11 = [
    ('四无碍总标', '“四无碍智”者',
     '义无碍、法无碍、辞无碍、乐说无碍四种智——庄严四无畏、庄严十力。'),
    ('义无碍：总别相分别', '“义无碍智”者，用名字',
     '坚相地是义、地名字是法、言语说地是辞、三智中乐说自在是乐说——四事通达无滞；湿相水热相火动相风，总别相分别。'),
    ('法无碍：知义必由名', '“法无碍智”者，知是义名字',
     '知义之名字（坚相名为地）分别无滞；离名字义不可得，知义必由于名——故次义有法。'),
    ('名义离合之辩', '答曰：亦不合，亦不离',
     '名义相合则说火应烧口，相离则说火应得水！——亦合亦离：古人假名指法，后人因名识事。'),
    ('辞无碍·乐说无碍', '是名字及义，云何令众生得解',
     '以言辞庄严令解名辞无碍；说有道理开演无尽、禅定中自在是乐说无碍；义乐说在九地，法辞在欲界及梵天。'),
    ('何以复说无碍', '答曰：力、无畏已分别',
     '有人虽无畏而说法有碍——无碍智庄严四无畏，四无畏庄严十力；前有十力后有四无碍，故众中说法无所畏。'),
    ('菩萨义无碍：实相不可说', '答曰：有。何者是？“义无碍智”者',
     '摩诃衍中「义」即诸法实相，不可言说；义名字语言三事平等不别异——不应离名字语言别有义。'),
    ('菩萨法无碍：依法不依人', '“法无碍智”者，法名一切义名字',
     '常信法不信人、依法不依非法；分别三乘而不坏法性——法性一相所谓无相；知语言空如响相。'),
    ('菩萨辞无碍：一切语言', '“辞无碍智”者，以语言说名字义',
     '天语龙语夜叉语、释梵人语、略语广语、女语男语——各各得解，自语他语无所毁誉；法不在语中，语是非实义——但为入涅槃故说，莫着语言。'),
    ('菩萨乐说·八万四千治法', '“乐说无碍智”者，菩萨于一字中',
     '一字中说一切字、一法中说一切法；十二部经随乐而说；二万一千淫欲瞋痴等分人根——八万四千治法次第，是名乐说无碍智。'),
]

ALL_CHAINS = (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN7+CHAIN8+CHAIN9+CHAIN10+CHAIN11)
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('说无畏之辩', [
        ('问曰：以何事故，说“四无所畏”', '何故说四无所畏？',
         '答：断「一切智」之难——佛将无有畏？为断疑妄故自说四无畏。'),
    ], '略说是四无所畏体'),
    ('力无畏之辩', [
        ('问曰：十力', '十力与无畏皆智，有何异？',
         '答：广说是力略说是无畏——如王七宝是力、降伏四天下是无畏；良医知方是力、合药与人是无畏。'),
    ], '问曰：何等名“无所畏”'),
    ('知无畏之辩', [
        ('问曰：何等名“无所畏”', '何等名无所畏？',
         '答：得无所疑、无所忌难，智慧不却不没，衣毛不竖，如说即作。'),
        ('问曰：云何当知佛无所畏', '云何知佛无畏？',
         '答：若有畏不能将御大众——佛摄舍苦软皆得，降论师、化王臣、伏魔军，故知无畏。'),
    ], '复次，且置是佛功德'),
    ('十力无畏相摄之辩', [
        ('问曰：佛十力中有无所畏不', '十力中已含无畏否？',
         '答：一智在十处名十力；十力四处出用即四无畏——别说亦无失。'),
    ], '正遍知者，知一切法不颠倒'),
    ('何人能难之辩', [
        ('问曰：是何人', '谁敢如实难佛？',
         '答：沙门婆罗门天魔梵、乃至欲与佛论者——论外道经书、须弥山斤两、十四难等。'),
    ], '何等是漏？漏名三漏'),
    ('阿梨沙之辩', [
        ('问曰：何以故佛至诚言', '何以言安立阿梨沙住处？',
         '答：自功德具足亦令众生得安乐——自利利他俱足；灭二恶、转四谛、除疑难。'),
    ], '“众中师子吼”者'),
    ('转轮圣王相似之辩', [
        ('问曰：佛与转轮圣王有何相似', '佛与转轮圣王有何相似？',
         '答：灌顶、坏贼、宝藏、四摄、委任大臣——王转宝轮与佛转法轮一一相对。'),
    ], '复次，佛于转轮圣王有殊胜'),
    ('梵轮法轮之辩', [
        ('问曰：佛或时名“法轮”', '法轮梵轮有何异？',
         '答：说梵轮法轮无异；有人言梵轮现四无量心、法轮示四谛——梵轮示禅定道，法轮示智慧道。'),
    ], '问曰：何法是无畏性'),
    ('无畏性次第之辩', [
        ('问曰：何法是无畏性', '何法是无畏性？',
         '答：佛初得道时得一切佛法，未来世得四无所畏智相应法名无所畏。'),
        ('问曰：是四无所畏中有何次第', '四无畏有何次第？',
         '答：知一切法→我漏尽→知障法→说道；如示药师药草、病灭、禁忌、所应食。'),
        ('问曰：如般若波罗蜜中说', '般若说皆空，云何分别说相？',
         '答：不可得空于诸法无所碍，因空说一切佛法；如药草但为差病不为求药相——引中论偈。'),
    ], '问曰：声闻法说十力'),
    ('摩诃衍之辩', [
        ('问曰：声闻法说十力', '摩诃衍中如何分别？',
         '答：尽知遍知——论议师代佛说，摩诃衍中佛自说；声闻合四谛，摩诃衍合大悲实相不生不灭。'),
        ('问曰：声闻法中亦说尽知', '声闻也说尽知，何以是大乘特质？',
         '答：声闻论议师说非佛自说；摩诃衍中佛自说我尽知遍知。'),
        ('问曰：佛有十力、四无所畏，菩萨有不', '菩萨亦有十力无畏否？',
         '答：有——发一切智心力乃至无碍智力十力；闻持陀罗尼、知法药知根、无难相、恣问皆答四无畏。'),
    ], '“四无碍智”者'),
    ('名义之辩', [
        ('问曰：义之与名为合耶', '名义相合还是相离？',
         '答：亦不合亦不离——合则说火烧口，离则说火得水；古人假名指法，后人因名识事。'),
        ('问曰：力、无所畏、无碍', '内力外畏已具足，何以复说无碍？',
         '答：有人虽无畏而说法有碍——无碍智庄严四无畏，四无畏庄严十力。'),
        ('问曰：摩诃衍中有菩萨四无碍智不', '菩萨四无碍智是何者？',
         '答：义即实相不可言说、法名知义之具、辞通一切语言、乐说一字中说一切字。'),
    ], '“法无碍智”者，法名一切义名字'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：如般若波罗蜜中说',   # 般若立场之难：皆空何以分别说相
    '问曰：声闻法中亦说尽知',   # 声闻也说尽知，何独归摩诃衍
    '问曰：义之与名为合耶',     # 名义离合之难：说火应烧口/得水
    '问曰：力、无所畏、无碍',   # 具足何必复说之难
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
# 宁保守：萤火·孙陀利谤与降魔降伏鬼神两块叙事密度最高标「缘」，
# 其余譬如（苦行清单、师子王相等）皆嵌论释段不标。
STORIES = [
    ('如是等种种苦行法中', '如是等种种苦行法中'),        # 萤火喻·孙陀利谤
    ('诸大鬼神：阿罗婆迦', '诸大鬼神：阿罗婆迦'),        # 降伏鬼神龙王·按地灭魔军
]
CUES = ()

PREF_LEADS = {}

QCARD_ANCHORS = []   # 节开篇问卡；本卷问难皆在回合内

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

def qcard_html(b):
    """小问卡：与大问卡同族样式的细粒度问题卡"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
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
    # 本卷 split/25.notes.md 实有 39 条（①—㊴），低于模板默认的 40，按实际放宽
    assert len(TERMS) >= 35, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论释初品中四无畏义')       # 卷首标题
    i_author = find(blocks, '圣者龙树造')
    i_wenti  = find(blocks, '问曰：以何事故，说“四无所畏”')   # 贰章起：说无畏因缘
    i_lishi  = find(blocks, '问曰：十力')                     # 叁章起：力无畏之别
    i_hedeng = find(blocks, '问曰：何等名“无所畏”')           # 肆章起：云何知佛无畏
    i_qiezhi = find(blocks, '复次，且置是佛功德')             # 伍章起：世间五畏
    i_shili2 = find(blocks, '问曰：佛十力中有无所畏不')       # 陆章起：十力无畏相摄
    i_hedeng2= find(blocks, '何等是漏？漏名三漏')             # 柒章起：漏障道道阿梨沙
    i_zhongzhong = find(blocks, '“众中师子吼”者')             # 捌章起：师子吼
    i_zhuanfan = find(blocks, '“转梵轮”者')                   # 玖章起：转梵轮
    i_wuxing = find(blocks, '问曰：何法是无畏性')             # 拾章起：空义与摩诃衍
    i_siwuzhi= find(blocks, '“四无碍智”者')                   # 拾壹章起：四无碍智
    i_volend = find(blocks, '大智度论卷第二十五')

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

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    caption_set = {i_title, i_author}

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'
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
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第二十五 终 ——</div>')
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

    # —— 壹 四无畏列名 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>四无畏列名 · 四番诚言</h2>
    <span class="meta">四目 + 无回合 · 约{chars(i_author, i_wenti)}千字</span></div>
    <p class="lead">全卷开门见山，无【经】【论】交替：佛四番至诚言——我是一切正智人、我一切漏尽、我说障法、我说尽苦道。每一番都以同一句式收束：「若有如实难者，不见是微畏相——在大众中师子吼，能转梵轮，实不能转」。</p>''')
    emit_range(i_title, i_wenti - 1)
    H.append('</section>')

    # —— 贰 说四无畏的因缘 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>说四无畏的因缘</h2>
    <span class="meta">四目 + 一回合 · 约{chars(i_wenti, i_lishi)}千字</span></div>
    <p class="lead">佛自称一切智，经书技术无量——佛将无有畏？为断此难故说。外道以苦行欺诳求道人如<b>萤火照世</b>，佛出则失供养而谤佛（孙陀利谤）——灭谤故自说实功德。四无畏体：初二自功德具足、后二利益众生。</p>''')
    emit_range(i_wenti, i_lishi - 1)
    H.append('</section>')

    # —— 叁 力与无畏之别 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>力与无畏之别</h2>
    <span class="meta">二目 + 一回合 · 约{chars(i_lishi, i_hedeng)}千字</span></div>
    <p class="lead"><b>广说是力，略说是无畏</b>：能有所作是力、堪受问难是无畏；自利益是力、利他是无畏——如转轮圣王七宝是力、降伏四天下是无畏，如良医知方是力、合药与人是无畏。层层对举二十余条。</p>''')
    emit_range(i_lishi, i_hedeng - 1)
    H.append('</section>')

    # —— 肆 云何知佛无畏 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>云何知佛无畏</h2>
    <span class="meta">四目 + 二回合 · 约{chars(i_hedeng, i_qiezhi)}千字</span></div>
    <p class="lead">若有畏不能将御大众——佛能摄能舍、能苦切治能软语教。庵跋咤、长爪等狂论师如狂象皆降伏；五比丘、千仙人、百千释子、诸大国王皆弟子；<b>菩提树下魔王军众担山吐火，佛以手指按地，眴息之顷即皆消灭</b>。</p>''')
    emit_range(i_hedeng, i_qiezhi - 1)
    H.append('</section>')

    # —— 伍 世间五畏佛皆无 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>世间五畏佛皆无</h2>
    <span class="meta">五目 + 无回合 · 约{chars(i_qiezhi, i_shili2)}千字</span></div>
    <p class="lead">世人所畏：弊家生、弊生处、恶色、无威仪、粗恶语。佛从转轮圣王种中生、迦毗罗中国生、金色光润如火照赤金山、威仪具足、<b>语柔软而久久皆入涅槃故一味</b>——世间法尚无所畏，何况出世间法。</p>''')
    emit_range(i_qiezhi, i_shili2 - 1)
    H.append('</section>')

    # —— 陆 十力无畏相摄·正遍知 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>十力无畏相摄 · 正遍知</h2>
    <span class="meta">三目 + 二回合 · 约{chars(i_shili2, i_hedeng2)}千字</span></div>
    <p class="lead"><b>一智在十处名十力</b>，如一人知十事随事受名；十力四处出用即四无畏。正遍知者知一切法不颠倒；谁敢难佛？沙门婆罗门天魔梵乃至欲与佛论者——论外道经书、须弥山斤两、十四难。</p>''')
    emit_range(i_shili2, i_hedeng2 - 1)
    H.append('</section>')

    # —— 柒 漏·障道·道·阿梨沙 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>漏 · 障道 · 道 · 阿梨沙</h2>
    <span class="meta">四目 + 一回合 · 约{chars(i_hedeng2, i_zhongzhong)}千字</span></div>
    <p class="lead">漏有三漏七漏；<b>障道法通善不善无记</b>——凡能障涅槃者皆是；道有圣定慧、三聚道、四谛、五根乃至八圣道诸家异说。安立阿梨沙住处：自功德具足亦令众生得安乐，自利利他俱足。</p>''')
    emit_range(i_hedeng2, i_zhongzhong - 1)
    H.append('</section>')

    # —— 捌 众中师子吼 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>众中师子吼</h2>
    <span class="meta">六目 + 无回合 · 约{chars(i_zhongzhong, i_zhuanfan)}千字</span></div>
    <p class="lead">八众中作师子吼。师子王十八相庄严——<b>佛师子喻</b>：一切种智为头、无漏正见为目、四无畏为牙、三十七品为齿、十八不共法为鬃毛、十力为身。佛师子吼胜于师子吼：令众生<b>得免死畏</b>，能与生天涅槃二乐。</p>''')
    emit_range(i_zhongzhong, i_zhuanfan - 1)
    H.append('</section>')

    # —— 玖 转梵轮 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>转梵轮</h2>
    <span class="meta">五目 + 二回合 · 约{chars(i_zhuanfan, i_wuxing)}千字</span></div>
    <p class="lead">清净名梵、智慧名轮、随法行名转。<b>法轮具足喻</b>：四念处为毂、五根五力为辐、四如意足为辋、七觉意为璎珞。佛与转轮圣王一一相对——而王死后轮不转，<b>佛灭度后法轮犹转</b>；梵轮五义、梵轮法轮之异。</p>''')
    emit_range(i_zhuanfan, i_wuxing - 1)
    H.append('</section>')

    # —— 拾 空义与摩诃衍·菩萨十力四无畏 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>空义与摩诃衍 · 菩萨十力四无畏</h2>
    <span class="meta">五目 + 六回合 · 约{chars(i_wuxing, i_siwuzhi)}千字</span></div>
    <p class="lead">般若说皆空，云何分别说相？——<b>不可得空于诸法无所碍，因空说一切佛法</b>（引中论偈）。摩诃衍中佛自说尽知遍知、合大悲实相；菩萨亦具十力四无畏：无生法忍力、闻持陀罗尼、恣问皆答。</p>''')
    emit_range(i_wuxing, i_siwuzhi - 1)
    H.append('</section>')

    # —— 拾壹 四无碍智 ——
    H.append(f'''<section class="chapter" id="sec-11">
    <div class="ch-head"><span class="num">拾壹</span><h2>四无碍智</h2>
    <span class="meta">十目 + 三回合 · 约{chars(i_siwuzhi, i_volend + 1)}千字</span></div>
    <p class="lead">义、法、辞、乐说四无碍——庄严四无畏、庄严十力。名义离合之辩：「说火时应烧口」如何答？摩诃衍中<b>义即实相不可言说、依法不依人、一字中说一切字</b>；二万一千人根配八万四千治法——结归于令众生住阿耨多罗三藐三菩提。</p>''')
    emit_range(i_siwuzhi, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 四无畏列名', CHAIN1), ('sec-2', '贰 说四无畏的因缘', CHAIN2),
                             ('sec-3', '叁 力与无畏之别', CHAIN3), ('sec-4', '肆 云何知佛无畏', CHAIN4),
                             ('sec-5', '伍 世间五畏佛皆无', CHAIN5), ('sec-6', '陆 十力无畏相摄·正遍知', CHAIN6),
                             ('sec-7', '柒 漏·障道·道·阿梨沙', CHAIN7), ('sec-8', '捌 众中师子吼', CHAIN8),
                             ('sec-9', '玖 转梵轮', CHAIN9), ('sec-10', '拾 空义与摩诃衍·菩萨十力', CHAIN10),
                             ('sec-11', '拾壹 四无碍智', CHAIN11)]:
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十五）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 25  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十五</b>（四无所畏）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>上一卷十力「能有所办」，本卷<b>四无所畏</b>「众中不惧」——佛在八众中作师子吼的四番诚言。卷末顺带说完菩萨十力四无畏与<b>四无碍智</b>（庄严四无畏），下卷释十八不共法——佛功德三部曲的中篇。</p>
  </div>
  <div class="icard">
    <h3>本卷怎么读？</h3>
    <p>体例是「列名—释因—力畏之别—逐字释」：经句中「安住圣主处、师子吼、转梵轮」几个词被逐一拆解。两个必看比喻：<b>佛师子喻</b>（三十七品配狮子身相）与<b>法轮具足喻</b>（四念处为毂、五根五力为辐）。术语角标可点击，段末「译」可展开白话。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>本卷无【经】/【论】交替，直接以论释开卷；卷末引《中论》偈入偈声部。右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹叁精读（20 分钟：四诚言＋力畏之别）→ ② 肆伍（15 分钟：按地降魔与世间五畏）→ ③ 捌玖精读（25 分钟：师子吼与梵轮两喻）→ ④ 拾拾壹选读（20 分钟：空义、菩萨十力、四无碍）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">力与无畏：一体两面</div><div class="sub">广说是力，略说是无畏</div><div class="tap">点击展开</div></div>
    <div class="back">能有所作是力、堪受问难是无畏；自利益是力、利他是无畏——如转轮圣王七宝是力、降伏四天下是无畏，良医知方是力、合药与人是无畏。一智在十处名十力，四处出用即四无畏。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">佛师子吼胜于师子吼</div><div class="sub">得免死畏，二种乐</div><div class="tap">点击展开</div></div>
    <div class="back">师子吼令众兽若死若近死苦，佛师子吼得免死畏；其声柔软、闻者无厌，能与生天、涅槃二种乐。闻佛吼者当时小怖、后大利益——二十事故（依止十力、破魔钩、说法不空……）名佛语师子吼。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">四无碍庄严四无畏</div><div class="sub">内力·外畏·说法无碍</div><div class="tap">点击展开</div></div>
    <div class="back">有人虽无畏而说法有碍，故说四无碍智：义（实相）、法（名字）、辞（语言）、乐说（自在）——无碍智庄严四无畏，四无畏庄严十力；菩萨亦具足，一字中说一切字、八万四千治法次第。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="广说是力、略说是无畏；能有所作是力、堪受问难是无畏；自利益是力、利他是无畏——如转轮圣王七宝是力、降伏四天下是无畏；良医善知药方是力、合和诸药与人是无畏。"><b>问一</b>十力与四无畏有何差别？</div>
  <div class="qz" data-a="师子吼令众兽若死若近死苦，佛师子吼得免死畏；师子吼声粗恶、一切时怖畏，佛师子吼声柔软、当时小怖后大利益，能除种种怖畏、闭恶趣开善道、令人到涅槃城。"><b>问二</b>佛师子吼与（兽）师子吼有何差别？</div>
  <div class="qz" data-a="不可得空于诸法无所碍，因是不可得空说一切佛法十二部经——如虚空无所有而一切物依以长成；说十力无畏但为度众生知解脱因缘，如药草但为差病、不为求药草相。"><b>问三</b>般若说一切法空，为何还分别说十力无畏相？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十六</b>　十八不共法释论——身无失、口无失、念无失、无异想、无不定心、无不知已舍、欲无减、精进无减、念无减、慧无减、解脱无减、解脱知见无减、一切身业随智慧行……唯佛与佛共的十八种功德，佛功德三部曲的收束。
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
<div class="credits">生成自 split/25.md 双语对勘版与 split/25.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十五（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d25-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d25-trans')}catch(e){}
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
<title>大智度论 · 卷二十五 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十五：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷二十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">四番诚言 — 力与无畏之别 — 云何知佛无畏 — 世间五畏 — 师子吼 — 转梵轮 — 空义 — 菩萨十力四无畏 — 四无碍智</div>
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
