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
    SRC   = os.path.join(_base, 'split', '36.md')
    NOTES = os.path.join(_base, 'split', '36.notes.md')
    OUT   = os.path.join(_base, 'study', '36.html')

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

# ---------------- 2. 语义标注层 ◆ 卷三十六（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 本卷为〈习相应品〉第三之余：【经】/【论】交替各 21 次；
# 舍利弗四大问（过二乘·作福田·净毕施福·习应般若）＋佛自说（空不合·三际不合）。

# —— 壹 链：过二乘·住不退转·净佛道（第一问，7 目）——
CHAIN1 = [
    ('经问：云何过二乘·净佛道', '舍利弗白佛言：“云何菩萨摩诃萨',
     '第一问：云何菩萨过声闻辟支佛地、住阿鞞跋致（不退转）地、净佛道？——全卷四问之首。'),
    ('问：舍利弗何因作是问', '问曰：舍利弗何因作是问',
     '答：上问众智无异，佛既以譬喻明菩萨智胜，意已解，今问过二乘之事。'),
    ('问：小乘何以问菩萨事', '问曰：小乘不住成佛',
     '答：舍利弗是随佛转法轮将——为利众生故问、报佛恩故问、声闻地已究尽故问、爱乐甚深故问（妙宝喻）。'),
    ('经答：六度·三解脱门', '佛告舍利弗：“菩萨摩诃萨从',
     '佛答：从初发意行六波罗蜜，住空、无相、无作——即能过二乘、住不退转、净佛道。'),
    ('问：三事何以并说', '问曰：是三事后品中各有因缘',
     '答：此处略说，后当广说；今但说三解脱门因缘，后更说种种功德。'),
    ('问：入三解脱门即涅槃，何以过二乘', '问曰：入三解脱门',
     '答：无方便力则直取涅槃；有方便力见涅槃而不住——仰射虚空，箭箭相拄：「今是观时，非是证时」。'),
    ('复次：直过四谛·入一谛', '复次，菩萨住三解脱门',
     '观四谛知是二乘法，直过四谛入一谛（不生不灭）——是名阿鞞跋致地；灭除粗恶，是名净佛道。'),
]

# —— 贰 链：作福田·世间善法生（第二问，12 目）——
CHAIN2 = [
    ('经问：住何等能为福田', '舍利弗白佛言：“菩萨摩诃萨住',
     '第二问：菩萨漏结未尽，住何等功德能为声闻辟支佛作福田？'),
    ('释曰：深心恭敬菩萨', '释曰：舍利弗深心恭敬菩萨',
     '舍利弗深心恭敬菩萨，故问福田之事。'),
    ('经答：从初发意乃至坐道场', '乃至坐道场，于其中间常为',
     '佛答：从初发意行六度乃至坐道场，于其中间常为二乘作福田。'),
    ('释曰：大慈悲故胜', '释曰：佛以是义示舍利弗',
     '三解脱门涅槃事同，而菩萨有大慈悲、欲度一切众生具一切佛法故胜。'),
    ('经：以有菩萨，善法生', '以有菩萨摩诃萨因缘故',
     '佛自说：以有菩萨摩诃萨因缘故，世间诸善法生。'),
    ('释曰：外益故有善法', '释曰：佛先已以一因缘益',
     '前说内修众行自利，今说外益众生：可度者住三乘，不得三乘者令住十善道，何况成佛。'),
    ('问：二乘亦生善法', '问曰：声闻、辟支佛因缘故',
     '答：因二乘有善法，亦皆由菩萨故有——佛道是二乘根本；二乘善法少故不说。'),
    ('经：何等是善法（全列）', '“何等是善法？所谓十善道',
     '善法全列：十善道五戒八斋、四禅八定、三十七品、六度十八空、十力四无畏乃至一切种智，尽现于世。'),
    ('问：刹利大姓何从生', '问曰：以菩萨因缘故有善法于世',
     '答：五戒十善有上中下：上者得道、中者生天、下者为人——故有刹利婆罗门居士大姓。'),
    ('问：世无菩萨亦有五戒十善', '问曰：若世无菩萨',
     '答：菩萨受身种种（业因缘身·变化身），常行世法教化护持世界——皆从菩萨有。'),
    ('问：云何说世俗杂法', '问曰：菩萨清净、行大慈悲',
     '答：有二种菩萨——败坏菩萨以国法治世，治一恶人以成一家；虽有所恼，所安者多。'),
    ('收束：无菩萨则地狱啼哭', '世间诸富贵皆从二乘道有',
     '二乘道从佛有，佛因菩萨有；若无菩萨，世间但有苦受，常有地狱啼哭之声。'),
]

# —— 叁 链：净毕施福·大施主（第三问，5 目）——
CHAIN3 = [
    ('经问：净毕施福不', '舍利弗白佛言：“菩萨摩诃萨净',
     '第三问：菩萨能清净消受施主供养福报否？佛言：不也——本以净毕故。'),
    ('释曰：本已净毕', '释曰：以菩萨从初发心时',
     '菩萨从初发心便为众生供养上首：代受勤苦、令得度脱、令世间即是涅槃——本已净毕。'),
    ('复次：重说消施因缘', '复次，佛重说消施因缘故',
     '佛重说菩萨堪受供养之因缘，引出下文大施主。'),
    ('经：大施主施诸善法', '“舍利弗！菩萨摩诃萨为大施主',
     '菩萨为大施主：所施者非财宝，是十善道乃至十八不共法一切种智。'),
    ('释曰：善法生 vs 施主', '释曰：先说由菩萨因缘',
     '先说由菩萨故世间有善法，今说菩萨是施善法之主——两段经文的差别。'),
]

# —— 肆 链：云何习应五众空（第四问开场，3 目）——
CHAIN4 = [
    ('经问：云何习应般若', '舍利弗白佛言：“世尊！菩萨摩',
     '第四问（本卷主题）：云何习应般若波罗蜜、与般若波罗蜜相应？'),
    ('释曰：功德皆从般若生', '释曰：上说一日修般若波罗蜜',
     '大功德皆从般若生故问；又般若如幻如化难受持，恐行者违错，故问习应。'),
    ('经答：习应一切法空（总纲）', '佛告舍利弗：“菩萨摩诃萨习应',
     '佛总答：习应色受想行识空、六根六尘空、十八界空、四谛空、十二因缘空、有为无为一切法空——是名与般若相应。'),
]

# —— 伍 链：五众名义广释（16 目）——
CHAIN5 = [
    ('释曰：五众总标', '释曰：五众',
     '「五众」即五蕴——色受想行识；以下逐众广释名义。'),
    ('色众：可见·有对·恼坏相', '色众者：是可见法',
     '色是可见法；由此又有不可见有对——如得道者名道人，未得道者亦名道人；非但眼见故是色。'),
    ('色之众分：四种·三种·五种', '复有四种色',
     '二分三分四种五种重重开列——四大造色、业色报色、善不善无记；各随义立名。'),
    ('影像之辩 ★', '问曰：影色、像色不应别说',
     '难：影像不应别说——答：油中像黑、五尺刀横广纵长、大秦水精众缘和合故有像生：像别自有法，非还见本面。'),
    ('诳色：炎幻化乾闼婆城', '“诳色”者，如炎',
     '诳色如阳焰幻化乾闼婆城，远诳人眼近无所有——种种无量色总名色众。'),
    ('受众：三事和合故生触', '受众者，如经说',
     '眼缘色生眼识，三事和合故生触，触即时受想行三众共生。'),
    ('触之辩', '问曰：眼识亦与三众作因',
     '两难两答：眼识少时住见色便灭故不说；念念触微细不了故说「因触生心数法」。'),
    ('受之众分：百八受', '此受众：一种',
     '受之一相开出二受三受四受五受六受——十八受分净垢为三十六，三世各三十六为百八。'),
    ('想众：四种想', '复次，佛说有四种想',
     '小想大想无量想无所有想：欲界系为小、色界系为大、无色系为无量、无所有处系为无所有。'),
    ('行众：身口意·福罪无动', '行众者：佛或时说',
     '佛或说一切有为法名行，或说身口意三行（息·觉观·受想），或说福行罪行无动行。'),
    ('识众与意识相续 ★', '识众者：内外六入',
     '内外六入和合生六觉名识；意有念念灭与次第相续二种——外道不知相续，故立神我为本。'),
    ('五众配四念处', '此五众，四念处中广说',
     '五众于四念处中广说：身念处说色众，受念处说受众，心念处说识众，法念处说想行众。'),
    ('五众二众之辩 ★（狂象清水珠）', '问曰：不应有五众',
     '难：唯有色识二众——答：名异则实异；垢心云何生净心？如池水狂象入则浊、清水珠入则净，不得言水外无象无珠。'),
    ('开合随病：唯五·入·界', '问曰：若有者，何以不多不少',
     '诸法各有定限如手法五指；入界义异，佛为法王或略或广。'),
    ('应病与药：谛·缘·破常', '有众生于色、识中',
     '惑心数者说五众、惑色者说十处、着吾我说十二缘、执常者说有为如木人机关——应病与药。'),
    ('五众次第：先观粗身', '问曰：是中说五众',
     '次第：先观粗法知身不净→受→想→行→识；色是根本故初说色众，余入界皆由五众次第有。'),
]

# —— 陆 链：一切法空的论证（12 目）——
CHAIN6 = [
    ('今五众皆是空：圣主说故', '今五众等诸法皆是空',
     '诸法皆空何以故？圣主说故——如星宿月中日为其最，佛得一切智故名圣主。'),
    ('复次：十八空故一切法空', '复次，以有十八空故',
     '若但以性空能空一切法，何况十八空；若内外空能空一切法，何况十八。'),
    ('微尘不可得 ★', '复次，若有法不空',
     '若有法不空应有色非色二种：色法分析至微尘，分别微尘亦不可得；无色法念念生灭故空。'),
    ('诸法性空但名字（国都殿柱）', '复次，诸法性空',
     '国、都、殿、柱——山河城邑梁柱和合故有假名；微尘大中小三种，慧眼观之则无所见。'),
    ('微尘实有之过', '若微尘实有即是常',
     '微尘若实有即是常，不可分裂火烧水没；有形无形二俱有过——佛法中色无是常者。'),
    ('离因缘名字则无有法', '复次，离是因缘名字',
     '除山河土地更无国名、除三分名字更无柱名、除天眼妄见则无小微尘名——诸法毕竟空。'),
    ('问：法空何以有名字', '问曰：若法毕竟空',
     '答：名字若是有，与法俱破；若无则不应难——名字与法俱无有异。'),
    ('无一则无多（树喻）', '复次，一切法实空',
     '无一法定故皆从多法和合生；若无树法，根茎枝叶为谁和合？初一后多故。'),
    ('诸观戏论皆无实', '复次，一切诸观语言戏论',
     '常无常、有边无边、我无我、实空——诸观戏论皆不然，云何不空？'),
    ('难：实空皆不然，自语相违', '问曰：汝言“诸法实',
     '难：汝言实空皆不然，今云何复言诸法空？'),
    ('答：二种空——大空破空 ★', '答曰：有二种空',
     '名字空但破有；以空破有亦无有空——如大劫烧一切廓然：大空者破一切法，空亦复空。'),
    ('释「习」「相应」：函盖相称', '“习”者：随般若波罗蜜',
     '习者随般若修习不息；相应者如函盖相称、不堕二边——能如是知名与般若相应。'),
]

# —— 柒 链：习应七空（6 目）——
CHAIN7 = [
    ('经：习应性空与七空', '般若波罗蜜习应七空',
     '经：习应性空——习应七空（性空·自相空·诸法空·不可得空·无法空·有法空·无法有法空）。'),
    ('问：何以不说十八空但说七空', '问曰：何以不说住十八空',
     '答：广说则十八空略说则七空，如三十七品略为七觉分；七空多用利益众生故。'),
    ('七空次第：性空→不可得空', '“性空”者，一切诸法',
     '性空（本末尚自空）→自相空（总别相尽空）→诸法空→不可得空——四空破一切有法。'),
    ('无法空·有法空·无法有法空', '先说四空虽破有法',
     '离有存无则说无法空；还欲存有则说有法空；有无俱观其空——无法有法空，故但说七空。'),
    ('问：灭诸观——分别是非亦是观', '问曰：汝言：“知一切法空',
     '难：如是观是相应不如是观不相应，分别是非即亦是观，云何言灭？'),
    ('经：不见生灭·垢净', '佛告舍利弗：“菩萨摩诃萨习应七空时',
     '经答：习应七空时不见色相应不相应、生相灭相、垢相净相——若见生灭即堕断灭，无罪无福与禽兽无异。'),
]

# —— 捌 链：色即是空·空中无色（9 目）——
CHAIN8 = [
    ('经：无有法与法合', '“不见色与受合',
     '经：不见色与受合、受与想合、想与行合、行与识合——无有法与法合者，其性空故。'),
    ('释：无形故不合', '释曰：心、心数法无形',
     '心心数法无形故无住处，色不与受合；受想行识亦性常空，无合亦无离。'),
    ('问：受想行识何以亦不合', '问曰：若尔者，何以说受',
     '难：心识无触法，何以亦说不合？答：佛自说无有法与法合——一切法性常空故。'),
    ('经：色空中无有色', '“舍利弗！色空中无有色',
     '经：色空中无有色，受想行识空中无有识。'),
    ('释：色空相违，如水火', '释曰：何以故？色与空相违',
     '若空来则灭色，云何色空中有色？如水中无火火中无水——性相违故。'),
    ('经：五众自相不可得', '“舍利弗！色空故无恼坏相',
     '经：色空故无恼坏相、受空故无受相、想空故无知相、行空故无作相、识空故无觉相——五众各各自相不可得。'),
    ('经：色即是空，空即是色 ★', '“何以故？舍利弗！非色异空',
     '经：非色异空非空异色，色即是空空即是色——五众不异空，空不破五众。'),
    ('经：诸法空相不生不灭 ★', '“舍利弗！是诸法空相',
     '经：诸法空相不生不灭不垢不净不增不减，非过未现在——空中无五蕴乃至无智无得、无四果无佛道。'),
    ('答：性自空，非空三昧令空', '答曰：有人虽复习空',
     '答：有人想空中犹有诸法——佛说诸法性常自空，非空三昧故令法空（如水冷相火令其热）。'),
]

# —— 玖 链：不见般若相应·五度清净（7 目）——
CHAIN9 = [
    ('经：不见般若乃至一切种智', '“舍利弗！是菩萨摩诃萨行般若',
     '经：行般若时不见般若乃至五度、五众、四念处、十力一切种智若相应若不相应。'),
    ('经：如是当知相应', '“如是，舍利弗！当知菩萨',
     '结：如是无见无执，当知菩萨与般若波罗蜜相应。'),
    ('释：不见定相', '释曰：菩萨得诸法实相',
     '得实相入般若，于般若不见定相——不以常乐我行为不应、不以实行为应：般若相毕竟清净。'),
    ('问：五度余法云何清净', '问曰：般若波罗蜜毕竟清净应尔',
     '答：五事离般若不名波罗蜜，与般若和合故名波罗蜜——不见施者受者财物，三轮体空。'),
    ('问：云何有三十七品·十力', '问曰：是菩萨非声闻、辟支佛',
     '答：以二乘道度众生故观之；或行而不取证——「今是观时，非是证时」。'),
    ('复次：勋劳既立，然后受赏', '复次，是菩萨无量阿僧祇',
     '无量劫修习佛十力等，坐佛树下得无碍解脱增益清净——如勋劳既立然后受其功赏。'),
    ('收束：般若势力合故', '是功德皆是般若波罗蜜',
     '功德皆般若势力合故，不见若相应若不相应。'),
]

# —— 拾 链：空不合·三际不合（12 目）——
CHAIN10 = [
    ('经：空不与空合', '行般若波罗蜜时，空不与空合',
     '佛自说：空不与空合、无相不与无相合、无作不与无作合——无有合与不合。'),
    ('问：一心中无二空，云何说合不合', '问曰：一心中无有二空',
     '难：一心中无有二空，云何说空不与空合？'),
    ('答：空三昧 vs 法空 ★', '答曰：空有二种',
     '空有二种：空三昧是工夫、法空是本性——性自空不从因缘生；入时见空出时不见，当知虚妄。'),
    ('难：一处应则皆应，何必重说', '问曰：但一处说',
     '难：一处应余则皆应——如一盲无见千盲俱尔，何必种种重说？'),
    ('答：大慈大悲种种方便说', '答曰：不然！若欲以戏论求胜',
     '答：若欲戏论求胜应如是难；佛以大悲种种方便说——为断见谛思惟结使、为利钝根（驶马一鞭）。'),
    ('经：入诸法自相空', '行般若波罗蜜时，入诸法自相空',
     '经：行般若时入诸法自相空——色不作合不作不合，不与前际后际现在合。'),
    ('释：入自相空故不作合不合', '释曰：先说空、无相、无作',
     '合者诸法如其相（地坚识知）；入自相空故自相不在自法中——不作合不作不合。'),
    ('色不与前际合：三际各空', '色不与前际合',
     '前际空无所有但有名字、后际未有未生、现在生灭不住不可取相——色云何与合？'),
    ('经：三际不合——名空故', '前际不与后际合',
     '经：前际不与后际合、后际不与前际合、现在不与前后际合——三际名空故。'),
    ('问：三世实有，云何说合', '问曰：云何前际、后际合',
     '难：三世实有——未来转为现在，现在转为过去，此即是合。'),
    ('答：泥揣瓶土三世相待 ★', '答曰：有人说：三世诸法',
     '泥揣（现在）—瓶（未来）—土（过去）：成瓶时泥揣为过去——三世相待假立，多过故不合。'),
    ('结：三世及名字空故不合', '菩萨不作是合',
     '过去已灭未来未有现在不住，云何为因缘？——三世及名字空故，云何言合。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6 + CHAIN7 + CHAIN8 + CHAIN9 + CHAIN10
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('三解脱之辩', [
        ('问曰：是三事后品中各有因缘', '三事何以并说？',
         '答：此处略说，后当广说——今但说三解脱门因缘。'),
        ('问曰：入三解脱门', '入三解脱门即涅槃，何以能过二乘？',
         '答：无方便力直取涅槃；有方便力见涅槃不住——箭箭相拄，今是观时非是证时。'),
    ], '若过是二地'),
    ('刹利之辩', [
        ('问曰：以菩萨因缘故有善法于世', '刹利大姓亦从菩萨生？',
         '答：五戒十善有上中下：上得道中生天下为人——贵姓由此而有。'),
        ('问曰：若世无菩萨', '世无菩萨亦有五戒十善？',
         '答：菩萨受身种种常行世法教化——虽无菩萨法，常行世法。'),
        ('问曰：菩萨清净、行大慈悲', '菩萨清净，云何说世俗杂法？',
         '答：有二种菩萨——败坏菩萨治一恶人以成一家，虽有所恼所安者多。'),
    ], '世间诸富贵皆从二乘道有'),
    ('影像之辩', [
        ('问曰：影色、像色不应别说', '影像不应别说？',
         '答：油中像黑、五尺刀横广纵长——非还见本面；众缘和合故有像生。'),
        ('问曰：若尔者，不应别说影', '影像同细色，何以别列？',
         '答：镜像有种种色，影则一色；影从遮明现，像从种种因缘生。'),
    ], '“诳色”者'),
    ('触之辩', [
        ('问曰：眼识亦与三众作因', '眼识亦作因，何以但说触？',
         '答：眼识少时住见色便灭，次生意识分别好丑——眼识因缘远故不说。'),
        ('问曰：一切识皆有触', '一切识皆有触，何以独说触生？',
         '答：次第相续触粗故说因触生心数法；念念触微细不了故不说。'),
    ], '此受众：一种'),
    ('意识之辩', [
        ('问曰：意即是识', '意即是识，云何意生意识？',
         '答：意生灭相故，多因前意缘法生意识。'),
        ('问曰：前意已灭', '前意已灭，云何能生后识？',
         '答：意有二种——念念灭与次第相续；相续故诸心名为一意。'),
    ], '为是相续心故'),
    ('五众之辩', [
        ('问曰：不应有五众', '不应有五众，唯色与识？',
         '答：名异则实异；如池水狂象入则浊、清水珠入则净——不得言水外无象无珠。'),
        ('问曰：汝不闻我先说', '垢心即是烦恼，何须心数？',
         '答：垢心次第云何生净心？汝但知粗现之事，不知心数法。'),
        ('问曰：若有者', '何以不多不少但说五？',
         '答：诸法各有定限如手法五指；佛分判为五分则尽。'),
    ], '问曰：若尔者，何以故复说'),
    ('七空之辩', [
        ('问曰：何以不说住十八空', '何以不说十八空但说七空？',
         '答：广说十八略说七，如三十七品略为七觉分；七空多用利益众生故。'),
        ('问曰：汝言：“知一切法空', '灭诸观——分别是非亦是观？',
         '难：如是观是相应不如是观不相应，分别是非即亦是观——经答：习应七空时不见色生灭垢净。'),
    ], '“不见色与受合'),
    ('合离之辩', [
        ('问曰：若尔者，何以说受', '受想行识亦无形，何以亦不合？',
         '答：佛自说无有法与法合——一切法性常空故，无合亦无离。'),
    ], '复次，佛自说因缘'),
    ('空合之辩', [
        ('问曰：一心中无有二空', '一心中无二空，云何说空不合？',
         '答：空有二种——空三昧与法空；性自空不从因缘生，空三昧不与法空合。'),
    ], '问曰：但一处说'),
    ('重说之辩', [
        ('问曰：但一处说', '一处应则皆应，何必重说？',
         '答：若欲戏论求胜应如是难；佛以大悲种种方便说——驶马一鞭，驽马多鞭。'),
    ], '行般若波罗蜜时，入诸法自相空'),
    ('三际之辩', [
        ('问曰：云何前际、后际合', '三世实有，云何说合？',
         '答：有人说三世实有——泥揣瓶土相待而立；若执三世实相，多过故不合。'),
    ], '大智度论卷第三十六'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：影色、像色不应别说',   # 难五色分类：影像不应别说
    '问曰：若尔者，不应别说影',   # 同一论师再难：影像同细色
    '问曰：不应有五众',           # 难：唯色识二众足矣（减法之难）
    '问曰：汝不闻我先说',         # 同一论师再难：垢心即烦恼
    '问曰：汝言“诸法实',          # 难：实空皆不然——自语相违
    '问曰：一心中无有二空',       # 难：一心中无二空，云何说合不合
    '问曰：但一处说',             # 难：一处应则皆应，何必重说（求胜之难）
}

# 本卷无论本故事（仰射虚空、泥揣瓶土等为譬喻非叙事区间）
STORIES = []
CUES = ()

PREF_LEADS = {}   # 本卷无序文

# 节开篇之问（舍利弗四大问，升级为问卡；同时是链条单元故带 rail）
QCARD_ANCHORS = [
    '舍利弗白佛言：“云何菩萨摩诃萨',   # 第一问（壹）
    '舍利弗白佛言：“菩萨摩诃萨住',     # 第二问（贰）
    '舍利弗白佛言：“菩萨摩诃萨净',     # 第三问（叁）
    '舍利弗白佛言：“世尊！菩萨摩',     # 第四问（肆）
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
    # 问卡若是某链条单元（大问/节开篇之问），补链号锚点与进度轨，保证侧栏可定位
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 42 条（①—㊷）

    # ---- 卷内定位 ----
    i_volend = find(blocks, '大智度论卷第三十六')
    jing_extra = {find(blocks, '“如是，舍利弗！当知菩萨')}   # 非紧跟【经】标记的经文续块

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
            s2 = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            assert en > s2, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s2, en, gname, lab, lead, k + 1))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s2, e2 = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s2, e2 + 1):
            story_set.add(x)

    # 小问卡：四大问（经问）+ 每个以「问曰」起头的回合首块
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    caption_set = {0, 1, 2}   # 卷题·造论者·译者

    def voice_of(i, b):
        o = b['orig']
        if i in jing_extra: return 'jing'   # 不紧跟【经】标记的经文续块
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
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 上一块是否为【经】标记
        open_stack = []     # 已开启回合的 lr 索引（关闭检查针对已开回合本身）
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
                if i in cmap:   # 链条单元的经文：出经声部并带进度轨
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
                H.append('<div class="caption">—— 大智度论卷第三十六 终 ——</div>')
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

    SEC_STARTS = [find(blocks, '【经】'),                                  # 壹
                  find(blocks, '舍利弗白佛言：“菩萨摩诃萨住') - 1,          # 贰
                  find(blocks, '舍利弗闻是菩萨有大功德'),                    # 叁
                  find(blocks, '舍利弗白佛言：“世尊！菩萨摩') - 1,          # 肆
                  find(blocks, '色众者：是可见法'),                          # 伍
                  find(blocks, '今五众等诸法皆是空'),                        # 陆
                  find(blocks, '般若波罗蜜习应七空') - 1,                    # 柒
                  find(blocks, '“不见色与受合') - 1,                         # 捌
                  find(blocks, '“舍利弗！是菩萨摩诃萨行般若') - 1,          # 玖
                  find(blocks, '行般若波罗蜜时，空不与空合') - 1]            # 拾
    SEC_ENDS = SEC_STARTS[1:] + [i_volend + 1]   # 排他端点（emit_range 内 -1）

    SECTIONS = [
        ('sec-1', '壹', '过二乘 · 住不退转 · 净佛道', CHAIN1,
         '【经】舍利弗问：云何菩萨过声闻辟支佛地、住阿鞞跋致地、净佛道？【论】舍利弗为利益众生故问（报恩·爱乐·究尽边际）；佛答从初发意行六度、住三解脱门；<b>三解脱之辩</b>——无方便力直取涅槃，有方便力见涅槃不住：<b>仰射虚空，箭箭相拄</b>，「今是观时，非是证时」；直过四谛入一谛。'),
        ('sec-2', '贰', '作福田 · 世间善法生', CHAIN2,
         '【经】二问：住何等能为二乘福田？——从初发意乃至坐道场常作福田；「以有菩萨因缘故，世间诸善法生」。【论】大慈悲故胜；<b>刹利之辩</b>三回合（贵姓何从生／世无菩萨亦有善法／<b>败坏菩萨</b>治世）；若无菩萨，世间但有地狱啼哭之声。'),
        ('sec-3', '叁', '净毕施福 · 大施主', CHAIN3,
         '【经】三问：菩萨净毕施福不？——不也，<b>本以净毕故</b>。【论】从初发心代受勤苦、令世间即是涅槃；复为大施主——所施者非财宝，是十善道乃至一切种智。'),
        ('sec-4', '肆', '云何习应五众空（总答）', CHAIN4,
         '【经】四问（本卷主题）：云何习应般若波罗蜜？【论】大功德皆从般若生故问；佛总答：<b>习应色受想行识空乃至有为无为一切法空</b>，是名与般若波罗蜜相应。'),
        ('sec-5', '伍', '五众名义广释', CHAIN5,
         '【论】逐众广释，如一部小词典：<b>色众</b>（可见有对恼坏相·<b>影像之辩</b>·诳色）、<b>受众</b>（触生心数·百八受）、<b>想众</b>四想、<b>行众</b>三行、<b>识众</b>意识相续；<b>五众二众之辩</b>（狂象清水珠喻）；入界开合应病与药；五众次第先观粗身。'),
        ('sec-6', '陆', '一切法空的论证', CHAIN6,
         '【论】今五众等诸法皆是空——圣主说故、十八空故空；<b>微尘破裂至不可得</b>；诸法性空但名字（国都殿柱喻）；离因缘名字则无有法；<b>大空：空亦复空</b>；释「习」「相应」——如函盖相称，不堕二边。'),
        ('sec-7', '柒', '习应七空', CHAIN7,
         '【经】习应性空，习应七空。【论】广略开合（如三十七品略为七觉分）；七空次第：性空→自相空→诸法空→不可得空→无法空→有法空→无法有法空；<b>七空之辩</b>——「灭诸观」云何非观；经答：不见色若相应若不相应、若生若灭、若垢若净。'),
        ('sec-8', '捌', '色即是空 · 空中无色', CHAIN8,
         '【经】不见法与法合、色空中无有色、色空故无恼坏相、<b>色即是空，空即是色</b>、诸法空相不生不灭。【论】心心数法无形故不合（合离之辩）；色空相违如水火；性自空，<b>非空三昧故令法空</b>——如水冷相，火令其热。'),
        ('sec-9', '玖', '不见般若相应 · 五度清净', CHAIN9,
         '【经】不见般若乃至一切种智若相应若不相应。【论】于般若不见定相；五度离般若不名波罗蜜，与般若和合名波罗蜜（三轮体空）；菩萨有三十七品——观二乘法度众生而不取证；<b>勋劳既立，然后受其功赏</b>。'),
        ('sec-10', '拾', '空不合 · 三际不合', CHAIN10,
         '【经】佛自说：空不与空合、入诸法自相空、三际不合。<b>空合之辩</b>——空三昧 vs 法空，性自空不从因缘生；<b>重说之辩</b>——大慈大悲种种方便说（驶马一鞭）；<b>三际之辩</b>——泥揣瓶土三世相待，三世及名字空故不合。'),
    ]
    emit_range(0, SEC_STARTS[0] - 1)   # 卷题·造论者·译者
    for (sid, num, title, chs, lead), st, en in zip(SECTIONS, SEC_STARTS, SEC_ENDS):
        nch = sum(1 for lab, anc, ld in chs)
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷三十六）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 36  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十六</b>（习相应品第三之余）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷三十六释<b>〈习相应品〉第三之余</b>：舍利弗四问——①云何过二乘、住不退转、净佛道？②住何等能为二乘福田？③净毕施福否？④云何习应般若波罗蜜？末以<b>佛自说</b>收束：空不与空合、三际不合。【论】以五众名义广释与一切法空论证见长。</p>
  </div>
  <div class="icard">
    <h3>本卷三个抓手</h3>
    <p>① <b>箭箭相拄</b>：菩萨见涅槃而不取证，「今是观时，非是证时」——过二乘的关键。② <b>皆从菩萨有</b>：世间善法、三乘果报乃至刹利大姓，追源皆是菩萨因缘（败坏菩萨治世亦然）。③ <b>色即是空，空即是色</b>；空亦复空（大空）——本卷把「空」推到尽头。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替各 21 次。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章箭喻「今是观时非是证时」（10 分钟）→ ② 贰叁章福田·施主（10 分钟）→ ③ 伍章五众名义可当词典查阅（15 分钟）→ ④ <b>陆柒章一切法空与七空精读</b>（20 分钟，义理核心）→ ⑤ 捌章色即是空（10 分钟）→ ⑥ 玖拾章不见相应·空不合（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">今是观时，非是证时</div><div class="sub">箭箭相拄，不堕二乘</div><div class="tap">点击展开</div></div>
    <div class="back">菩萨入三解脱门、照见涅槃，以慈悲方便转心还起——如仰射虚空，后箭拄前箭不令堕地；直过四谛入一谛（不生不灭），是名阿鞞跋致地。菩萨胜二乘，不在断惑多少，而在不取证的大愿。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">世间诸善法皆从菩萨有</div><div class="sub">福田·施主·败坏菩萨</div><div class="tap">点击展开</div></div>
    <div class="back">十善五戒、四禅八定、三乘果报乃至刹利大姓，追源皆由菩萨因缘而现；菩萨受身种种、常行世法，败坏菩萨以国法治世「虽有所恼，所安者多」。若无菩萨，世间但有苦受、地狱啼哭之声。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">性自空，非空三昧令法空</div><div class="sub">色即是空 · 空亦复空</div><div class="tap">点击展开</div></div>
    <div class="back">色即是空、空即是色，空相不生不灭不垢不净不增不减。空有二种：名字空但破有，大空破一切法、空亦复空。法空是本性自空，不是禅定力把法「变成」空——如水冷相，火令其热者非水性。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="无方便力入三解脱门则直取涅槃；有方便力住三解脱门见涅槃而以慈悲转心还起——如仰射虚空箭箭相拄。今是观时非是证时，更期阿耨多罗三藐三菩提；直过四谛入一谛，是名阿鞞跋致地。"><b>问一</b>菩萨入三解脱门，何以不取证涅槃？</div>
  <div class="qz" data-a="有人虽习空而想空中犹有诸法（如行慈人想众生得乐）——故佛分别说五众各各空。诸法性常自空，非空三昧故令法空：空是本性，不是修出来的状态。"><b>问二</b>佛说诸法性空，为何还要挨个说五众各各空？</div>
  <div class="qz" data-a="一者空三昧（禅观工夫，入时见空出时不见则虚妄），二者法空（诸法本性自空，不从因缘生）。空三昧不与法空合——若以定力合法空，法即非自性空。"><b>问三</b>「空不与空合」的两个「空」各指什么？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十七</b>　习相应品第三之余续：萨婆若（一切种智）不与过去、未来、现在世合——「三世不可见故」；菩萨行般若，不见三世，何况萨婆若与三世合。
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
<div class="credits">生成自 split/36.md 双语对勘版与 split/36.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十六（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d36-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d36-trans')}catch(e){}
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
<title>大智度论 · 卷三十六 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第三十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">舍利弗四问 — 箭箭相拄过二乘 — 世间善法皆从菩萨有 — 五众名义 — 一切法空·七空 — 色即是空 — 空不合·三际不合</div>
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
