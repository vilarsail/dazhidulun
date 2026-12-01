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
    SRC   = os.path.join(_base, 'split', '38.md')
    NOTES = os.path.join(_base, 'split', '38.notes.md')
    OUT   = os.path.join(_base, 'study', '38.html')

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

# ---------------- 2. 语义标注层 ◆ 卷三十八（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 本卷释〈往生品〉第四之上：【经】/【论】交替各 9 次；
# 舍利弗两大问（从何处来生此间／从此间终当生何处）＋三种菩萨·羊马神通三喻。
# 段尾残留「◎」符号（卷 134 块）在 main() 中统一剥除。

# —— 壹 链：三处来生（第一问，13 目）——
CHAIN1 = [
    ('经问：从何处终来生此间', '舍利弗白佛言：“世尊！菩萨摩',
     '第一问：能习相应者从何处终来生此间？从此间终当生何处？——佛答三处：他方佛国、兜率天、人道中来。'),
    ('答：二谛——世谛说有，第一义说无', '问曰：是般若波罗蜜中',
     '难：众生毕竟不可得，何以问来去？——答：二谛：为世谛说有众生，为第一义谛说无所有；如军中立密号，有知有不知。'),
    ('舍利弗天眼所不见，故问', '舍利弗以天眼明',
     '天眼见六道无疑，而他方菩萨来去所不见故问；又声闻轻愍菩萨「三毒未尽当堕何处」——欲令众生敬菩萨故问。'),
    ('佛以三事答', '佛以三事答',
     '佛以三事答：一从他方佛国来生，二从兜率天上来，三从人道中来。'),
    ('问：天人中来近，何以不知', '问曰：如从他方佛国来者',
     '答：舍利弗不知他方来者故问；佛随所应分别，答有三处来。'),
    ('问：六道何以唯说三处', '问曰：世间有六道',
     '答：六趣三恶道——恶道中来受苦心钝不任得道，是故不说。'),
    ('难：恶道中来亦有得道（牛足比丘）', '问曰：三恶道中来',
     '难：牛足比丘五百世牛中生、摩偷婆尸他五百世猕猴中犹得阿罗汉——答：少不足言；先世深种涅槃善根，偿罪既毕得成道果。'),
    ('释：无漏心贵，前身次第', '此中不说声闻道',
     '此不说声闻道，但为无上菩提前身、后身次第——如从垢心起不得次第入无漏，中间必有善有漏心。'),
    ('兜率天结使不深不利', '下三天结使',
     '下三天结使利而深、上二天深而不利、兜率天不深不利（常有菩萨说法故）；色界着禅味不下，故不说。'),
    ('他方来者利根：刀得好石', '他方佛国来者，从诸佛前',
     '他方来者除无量劫罪、遇佛随心教导（如刀得好石则利）、常诵般若——故诸根猛利疾得相应。'),
    ('问：兜率何以但说一生补处', '问曰：兜率天上',
     '答：人身罪结烦恼处所，唯大菩萨处之则无染累——如鹅入水，水不令湿；余菩萨分布十方。'),
    ('人中死生者：身重心钝', '人中死人中生者',
     '人中死生者身重心钝（地大多故、心心数法随身强弱）；彼二处来者是法身菩萨变身度生，人道中来皆是肉身。'),
    ('问：阿毗跋致何以人道中说', '问曰：阿毗跋致菩萨',
     '答：来生此间方得阿毗跋致，未舍肉身；钝根故陀罗尼三昧不疾现前，不疾与般若相应。'),
]

# —— 贰 链：从此间终当生何处（22 目）——
CHAIN2 = [
    ('经问：从此间终当生何处', '“舍利弗！汝所问',
     '第二问：佛答四菩萨——从一佛国至一佛国常值诸佛／无方便入禅生长寿天／舍禅生欲界／方便力不随禅生，贤劫中当得菩提。'),
    ('问：前世三答，后世广说', '问曰：舍利弗今问前世',
     '答：未来当受故广分别——如已灭之火不复求救、贫者乞富所与甚多；佛无量辩才自恣广说。'),
    ('新发意着空，疑无死生', '复次，是般若波罗蜜中',
     '新发意者取空相着空法，疑「若一切法毕竟空，云何死而有生」——为断此疑，佛广说有死有生。'),
    ('难：人死归灭，不见受后身', '问曰：无有死生因缘',
     '难：人死归灭，火烧为灰、虫食为粪、终归于土，不见有出者受后身——下文层层破此断灭论。'),
    ('答：先习忧喜·犊子趣乳', '答曰：若汝谓',
     '答：小儿生时或啼或笑（先习忧喜）、犊生知趣乳、猪羊未几知牝牡——若无先世因缘，不应如是。'),
    ('乳毒酪酥喻·冬木喻 ★', '可知者，如人死生',
     '烦恼不尽故身情意相续更生——如乳中着毒，乳变为酪酪变为酥，乳酪虽变而皆有毒；又如冬木得时节则次第而出。'),
    ('善不善果报现世可见', '复次，现世不善法',
     '不善法动发过重则身枯悴、颜色不悦；善法则心净身轻——今定有善不善苦乐，当知必有后世。'),
    ('药师喻·夜行险道喻', '譬如药师为王疗病',
     '药师悔不加意尽力治王——现世可信故后世亦可信；如人夜行险道，导师授手则便随逐。'),
    ('难：都空云何说往生', '若诸法都空者',
     '难：若诸法都空，此品不应说往生；若死生实有，云何毕竟空？——答：毕竟空为破爱着邪见，不为破后世。'),
    ('答：不着亦不着，刀斫空', '佛法不著有，不着无',
     '不着有、不着无、有无亦不着、非有非无亦不着、不着亦不着——如是人则不容难，如以刀斫空终无所伤。'),
    ('《中论》偈：涅槃世间无别 ★', '“一切诸法实',
     '《中论》偈：一切法实、一切法虚妄、实亦虚、非实非虚——涅槃际为真，世间际亦真，涅槃世无别；毕竟空不遮生死业因缘。'),
    ('难：无相云何常值诸佛', '问曰：若般若波罗蜜一相',
     '难：般若无相，云何从一佛国至一佛国常值诸佛？——答：般若摄一切法如大海；汝无相中取相，是事不然；深入大悲得无量福德故生值诸佛。'),
    ('释：从一佛国至一佛国', '是菩萨从此间死',
     '从此间死彼间生，乃至得佛终不离佛——如有福之人从一大会至一大会；或以五神通力游诸佛国。'),
    ('第二菩萨：着禅味生长寿天', '第二菩萨无方便入初禅',
     '无方便者入禅不念众生、但着禅味，慈悲心薄功德薄少——为初禅果报所牵，生长寿天。'),
    ('甲头土喻：天终生人如甲上土', '“还生人间值佛”者',
     '以本发菩提心故还生人间值佛——佛言：天上命终生人中如甲头土，堕地狱者如地土。'),
    ('问：钝根是二十二根何者', '问曰：“钝根”者',
     '答：或慧根钝、或信等五根钝、或罪故十八根皆钝；命根安隐受乐是利、受乐知无常过是利、信根难事能信是利。'),
    ('问：第三菩萨舍禅，云何无方便', '问曰：第三菩萨若能舍禅',
     '答：命终入不善心舍诸禅方便；若入慈悲心怜愍众生而舍——「我若随禅定生，不能广利益众生」。'),
    ('第四菩萨：方便力不随禅生', '第四菩萨，入位得菩萨道',
     '入位得菩萨道、修三十七品住十八空乃至大慈大悲，此名方便——命终愿生他方现在佛国，续与般若相应。'),
    ('问：此是何等菩萨', '问曰：此是何等菩萨',
     '答：佛自说跋陀劫中菩萨，或非跋陀劫中，但取其大者。'),
    ('问：云何名跋陀·云何名劫', '问曰：云何名跋陀',
     '答：劫簸秦言分别时节，跋陀秦言善；芥子城、拂石二喻——石尽劫犹不澌。'),
    ('劫尽之相：七日出·火水风三劫', '劫欲尽时',
     '劫欲尽众生心乐远离入初禅，乃至七日出世界烧尽；火劫至初禅、水劫至二禅、风劫至三禅；小劫三毒发——饥饿刀兵疾病。'),
    ('劫簸·贤劫千佛莲华', '，秦言分别时节',
     '千万劫空无有佛，此劫千佛兴故名善劫——净居天见大水底涌出千枚七宝莲华，知此劫有千佛。'),
]

# —— 叁 链：生欲界大家（6 目）——
CHAIN3 = [
    ('经：还生欲界刹利大姓', '“舍利弗！有菩萨摩诃萨',
     '经：以方便力不随禅生，还生欲界刹利大姓、婆罗门大姓、居士大家，成就众生故。'),
    ('问：随业生还是法性身', '问曰：菩萨有二种',
     '答：是业因缘生身——入诸禅方便力故不随禅生；法身菩萨变化自在，不大须方便。'),
    ('问：何以不生他方清净世界', '问曰：若不随禅定',
     '答：诸菩萨行各不同——或于禅转心生他方佛国，或回心生欲界，亦如是。'),
    ('问：他方佛国是欲界非欲界', '问曰：生他方佛国者',
     '答：清净佛国无三恶道三毒、无二乘之名亦无女人——三十二相无量光明，一念作无量身度众生；别得清净世界出于三界。'),
    ('问：命终舍禅，初何以求学', '问曰：若命终时',
     '答：欲界心狂不定，为柔软摄心故入禅；命终时为度众生起欲界心。'),
    ('问：何以正生刹利等大家', '问曰：若生人中',
     '答：生刹利为有势力、婆罗门为有智慧、居士为大富——贫穷中自不能利，何能益人。'),
]

# —— 肆 链：生欲界六天（2 目）——
CHAIN4 = [
    ('经：方便不随禅生，生六欲天', '或生四天王天处',
     '经：以方便力不随禅生，或生四天王天乃至他化自在天——于是中成就众生、净佛世界、常值诸佛。'),
    ('问：诸天着五欲难化，何以生彼', '问曰：欲界诸天',
     '答：诸天着心虽大，菩萨方便力亦大——须浮摩树林天中圣天化度诸天、兜率一生补处常得闻法、密迹金刚在四天王天。'),
]

# —— 伍 链：生梵天劝请转法轮（3 目）——
CHAIN5 = [
    ('经：生梵天作大梵王劝请转法轮', '生梵天处',
     '经：以方便力入初禅生梵天作大梵天王，游一佛国至一佛国，劝请初成佛未转法轮者转法轮。'),
    ('问：随初禅生，有何方便', '问曰：若随初禅生',
     '答：虽生而不着味，念佛道、忆本愿、入慈心念佛三昧，时与禅和合——故名为方便。'),
    ('问：何以故作梵王', '问曰：何以故作梵王',
     '答：福德大故世世为物主，生鹿中亦为其王；本愿请佛转法轮，不应作散天——梵王法应劝请。'),
]

# —— 陆 链：三生补处 · 释迦方便（10 目）——
CHAIN6 = [
    ('经：三生补处生有佛处修梵行', '有菩萨摩诃萨三生补处',
     '经：三生补处行般若，方便入禅不随禅生，生有佛处修梵行；若生兜率天随寿终，与诸天围绕来生此间得菩提。'),
    ('问：十住已具足，何以修诸行', '问曰：是三生菩萨',
     '答：心未入涅槃要有所行；示行人法；十住犹有烦恼习、于法有所不知；三十七品犹未取证——大聚火虽有能照，于日则不现（《放钵经》弥勒语文殊）。'),
    ('问：何以生佛前', '问曰：三生菩萨，何以不广度',
     '答：所度已多，今垂欲成佛应在佛前——非但度众生得成佛，诸佛深法应当听闻。'),
    ('难：释迦何以恶口毁迦叶佛', '问曰：若为咨问佛事故',
     '难：佛作菩萨时在迦叶佛前恶口毁呰？——答：法身菩萨种种变化身度众生，示行人法，除重罪余者皆行。'),
    ('郁多罗恶口方便度弟子 ★', '是释迦文菩萨，尔时为迦叶佛弟',
     '释迦菩萨为迦叶佛弟郁多罗，恐弟子疑怪不随见佛，安住实相智中口出恶言——师徒俱诣佛，五百弟子发菩提心；三生菩萨瞋心叵得，何况于佛。'),
    ('问：佛何以受六年苦行', '问曰：若尔者，佛何以受',
     '答：小乘不说法身秘奥；不受罪报则诸天谓无业报；外道信着苦行——六年日食一麻一米，彼谓苦行之极，于是信受入正道：非实罪也。'),
    ('马麦之报：毗婆尸佛时恶口', '复次，小乘法中，佛为小心',
     '小乘为小心众生说二生菩萨犹恶口毁佛——二生菩萨尚不骂小儿，云何实毁佛；马麦三月亦是方便示现。'),
    ('难：二罪载在毗尼杂藏，可信', '问曰：佛二罪，毗尼、杂藏',
     '难：三阿僧祇后百劫不堕恶道是论师说？——答：薄拘卢一诃梨勒果施僧九十一劫不堕恶道，何况菩萨无量世以身布施。'),
    ('行七步已，三年不能行语', '复次，听汝《鞞婆沙》不错',
     '佛自说菩萨本起：初生行七步自说「为度众生故」，乳餔三年不行不语——若受方便，一切佛语悉通；不受则一实一虚。'),
    ('问：何以但生兜率天', '问曰：三生菩萨，何以但生',
     '答：他方来则天鬼疑为幻化、人中死生则人轻天不信；兜率结使薄心软利——如太子登位先七日斋洁；诸天咸皆侍送，作愿下生为菩萨檀越。'),
]

# —— 柒 链：六神通游戏 · 净土（3 目）——
CHAIN7 = [
    ('经：得六神通·游戏神通', '得六神通',
     '经：得六神通不生三界，从一佛国至一佛国供养诸佛；游戏神通——所至无二乘之名、其寿无量、赞三宝名令众生生诸佛前。'),
    ('释：生身菩萨与法身菩萨', '释曰：菩萨有二种',
     '生身菩萨不断结使、或离欲得五神通；法身菩萨断结使得六神通——不生三界游诸世界。'),
    ('问：何以但至清净无量寿世界', '问曰：菩萨法应度众生',
     '答：菩萨二种——有慈悲心多为众生者至无佛法众处赞三宝音；多集诸佛功德者至一乘清净无量寿世界。'),
]

# —— 捌 链：初发意得禅 · 生有益处（2 目）——
CHAIN8 = [
    ('经：初发意得禅，生有益众生处', '初发意时',
     '经：初发意时得四禅四无量心四无色定，修四念处乃至十八不共法——不生三界，常生有益众生之处。'),
    ('释：无佛世界以十善利益', '释曰：此菩萨或生无佛世界',
     '无佛世界以十善道四禅利益众生，令信向三宝；佛灭后或出家或在家，财施法施种种利益；佛在世则引导众生令至佛所。'),
]

# —— 玖 链：三种菩萨 · 羊马神通（7 目）——
CHAIN9 = [
    ('经：初发心三等——入位·成佛·净佛土', '初发意时，行六波罗蜜',
     '经：初发心即入菩萨位得阿毗跋致／初发心便得菩提转法轮入无余涅槃、法住若一劫／初发意与般若相应，从一佛国至一佛国净佛世界。'),
    ('释：乘羊·乘马·乘神通 ★', '释曰：有三种菩萨',
     '利根心坚久集福德者，发心即入菩萨位——譬如远行：乘羊久久乃到，乘马差速，乘神通者发意顷便到。'),
    ('乘羊者：初好心后杂诸恶', '有菩萨初发意，初虽心好',
     '初好心后杂诸恶，久久无量阿僧祇劫或至或不至——先世福德薄、钝根、心不坚固，如乘羊者。'),
    ('三种发心：罪多福少·福多罪少·清净', '是三种发心',
     '一者罪多福少、二者福多罪少、三者但行清净福德；清净有二——初发心即得菩萨道，或小住供养诸佛通达菩萨道。'),
    ('大厌世间者：初发心便成佛', '次后菩萨，大厌世间',
     '世世常好真实恶于欺诳——初发心便得菩提即转法轮度无量众生入无余涅槃；佛有二种神通力：现在时与灭后（留化佛度生）。'),
    ('劫中所度众生亦复不少', '“劫”义，如上说',
     '虽法住一劫若减一劫——劫中所度众生，亦复不少。'),
    ('法藏比丘：观二百一十亿净土 ★', '次后菩萨，亦利根、心坚',
     '发心即与般若相应得六神通，与无量众生共观十方清净世界而自庄严其国——如法藏比丘，佛将导遍至十方示清净国。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6 + CHAIN7 + CHAIN8 + CHAIN9
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('来处之辩', [
        ('问曰：如从他方佛国来者', '天人中来近，何以不知？',
         '答：舍利弗不知他方来者故问；佛随所应分别，答有三处来。'),
        ('问曰：世间有六道', '六道何以唯说三处来？',
         '答：三恶道受苦心钝不任得道，是故不说。'),
        ('问曰：三恶道中来', '难：恶道中来亦有得道者？',
         '答：少不足言；先世深种涅槃善根，偿罪既毕，善根熟故得成道果。'),
    ], '此中不说声闻道'),
    ('补处之辩', [
        ('问曰：兜率天上', '兜率何以但说一生补处？',
         '答：人身罪结处所，唯大菩萨处之无染累——如鹅入水，水不令湿。'),
        ('问曰：阿毗跋致菩萨', '阿毗跋致不以结业受身，何以人道中说？',
         '答：来生此间方得阿毗跋致，未舍肉身；钝根故不疾与般若相应。'),
    ], 'JING@答曰：来生此间得阿毗跋致'),
    ('断灭论之辩', [
        ('问曰：无有死生因缘', '人死归灭，不见受后身？',
         '答：先习忧喜、犊子趣乳、子同父母各各不同；肉眼不见，天眼了了能见——如从一房出入一房。'),
        ('若诸法都空者', '难：都空云何说往生？',
         '答：毕竟空为破爱着邪见，不为破后世——不着亦不着，如以刀斫空；引《中论》偈收束。'),
    ], '是为毕竟空相'),
    ('无相之辩', [
        ('问曰：若般若波罗蜜一相', '般若无相，云何常值诸佛？',
         '答：般若摄一切法如大海；汝无相中取相，是事不然；深入大悲得无量福德故生值诸佛。'),
    ], '是菩萨从此间死'),
    ('钝根之辩', [
        ('问曰：“钝根”者', '钝根是二十二根中何者？',
         '答：或慧根钝、或五根钝、或罪故皆钝——受乐知无常过、信根难事能信，是名为利。'),
        ('问曰：第三菩萨若能舍禅', '能舍禅，云何言无方便？',
         '答：命终入不善心舍诸禅方便；以慈悲心舍——「随禅定生，不能广利益众生」。'),
    ], '第四菩萨，入位得菩萨道'),
    ('跋陀劫之辩', [
        ('问曰：此是何等菩萨', '此是何等菩萨？',
         '答：跋陀劫中菩萨，但取其大者。'),
        ('问曰：云何名跋陀', '云何名跋陀？云何名劫？',
         '答：劫簸秦言分别时节；芥子城、拂石二喻——石尽劫犹不澌。'),
    ], '劫欲尽时'),
    ('生处之辩', [
        ('问曰：菩萨有二种', '随业生还是法性身？',
         '答：是业因缘生身——法身菩萨变化自在，不大须方便。'),
        ('问曰：若不随禅定', '何以不生他方清净世界？',
         '答：诸菩萨行各不同——或生他方佛国，或回心生欲界。'),
        ('问曰：生他方佛国者', '他方佛国是欲界非欲界？',
         '答：清净佛国无三毒无女人——三十二相无量光明，出于三界。'),
        ('问曰：若命终时', '命终舍禅，初何以求学？',
         '答：为柔软摄心故入禅；为度众生起欲界心。'),
        ('问曰：若生人中', '何以正生刹利等大家？',
         '答：刹利有势力、婆罗门有智慧、居士大富——贫穷自不能利，何能益人。'),
    ], '生欲界天，次当说'),
    ('梵天之辩', [
        ('问曰：若随初禅生', '随初禅生，有何方便？',
         '答：生而不着味，念佛道忆本愿，与禅和合故名方便。'),
        ('问曰：何以故作梵王', '何以故作梵王？',
         '答：世世为物主，生鹿中亦为其王；本愿劝请转法轮。'),
    ], 'JING@答曰：菩萨集福德因缘大故'),
    ('罪报之辩', [
        ('问曰：若为咨问佛事故', '释迦何以恶口毁迦叶佛？',
         '答：法身菩萨示行人法度众生——郁多罗恶口方便度五百弟子，非实瞋也。'),
        ('问曰：若尔者，佛何以受', '佛何以受六年苦行？',
         '答：不受罪报则诸天谓无业报；外道信着苦行——六年日食一麻一米，非实罪也。'),
        ('问曰：佛二罪，毗尼、杂藏', '二罪载在毗尼杂藏，云何不实？',
         '答：薄拘卢一果施僧九十一劫不堕恶道，何况菩萨；行七步已三年不能行语——方便故。'),
    ], '问曰：三生菩萨，何以但生'),
    ('无量寿之辩', [
        ('问曰：菩萨法应度众生', '应度众生，何以但至清净世界？',
         '答：菩萨二种——多为众生者至无佛法处赞三宝音；多集佛功德者至无量寿世界。'),
    ], 'JING@答曰：菩萨有二种：一者、有慈悲心'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：三恶道中来',               # 恶道亦有得道者——以牛足比丘反攻
    '问曰：无有死生因缘',             # 断灭论者：人死归灭不见受后身
    '问曰：若般若波罗蜜一相',         # 以无相难常值诸佛（答言「不应作难」）
    '问曰：若尔者，佛何以受',         # 难六年苦行罪报
    '问曰：佛二罪，毗尼、杂藏',       # 难：二罪载在毗尼杂藏应可信受
    '问曰：若为咨问佛事故',           # 难：释迦在迦叶佛前恶口毁呰
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('是释迦文菩萨，尔时为迦叶佛弟', '非是实也'),   # 郁多罗（释迦前身）恶口方便度五百弟子
]
CUES = ()

PREF_LEADS = {}   # 本卷无序文

QCARD_ANCHORS = [
    '舍利弗白佛言：“世尊！菩萨摩',   # 第一问：从何处终来生此间
    '“舍利弗！汝所问',               # 第二问：从此间终当生何处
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 48 条（①—㊸）
    for b in blocks:   # 段尾残留「◎」符号剥除（卷 31/34 同坑）
        b['orig'] = b['orig'].replace('◎', '')

    # ---- 卷内定位 ----
    i_volend = find(blocks, '大智度论卷第三十八')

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

    # 小问卡：两大经问 + 每个以「问曰」起头的回合首块
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    caption_set = {0, 1, 2}   # 卷题·造论者·译者

    def voice_of(i, b):
        o = b['orig']
        if o.startswith(CUES): return 'cue'
        if i in story_set: return 'story'
        if '\n' in o: return 'verse'   # 《中论》偈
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
                H.append('<div class="caption">—— 大智度论卷第三十八 终 ——</div>')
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

    SEC_STARTS = [find(blocks, '舍利弗白佛言：“世尊！菩萨摩') - 1,   # 壹
                  find(blocks, '“舍利弗！汝所问') - 1,               # 贰
                  find(blocks, '“舍利弗！有菩萨摩诃萨') - 1,         # 叁
                  find(blocks, '或生四天王天处') - 1,                # 肆
                  find(blocks, '生梵天处') - 1,                      # 伍
                  find(blocks, '有菩萨摩诃萨三生补处') - 1,          # 陆
                  find(blocks, '得六神通') - 1,                      # 柒
                  find(blocks, '初发意时') - 1,                      # 捌
                  find(blocks, '初发意时，行六波罗蜜') - 1]          # 玖
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'大节起点非单调: {a} >= {b2}（节界锚点撞到前文，请改锚）'
    SEC_ENDS = SEC_STARTS[1:] + [i_volend + 1]   # 排他端点（emit_range 内 -1）

    SECTIONS = [
        ('sec-1', '壹', '三处来生（第一问）', CHAIN1,
         '【经】舍利弗问：能习相应者从何处终来生此间、从此间终当生何处？佛答三处——他方佛国、兜率天、人道中来。【论】<b>二谛</b>之答（世谛说有、第一义说无）；<b>来处之辩</b>三回合；恶道得道之难（牛足比丘五百世牛中）；兜率一生补处——<b>如鹅入水，水不令湿</b>。'),
        ('sec-2', '贰', '从此间终当生何处（第二问）', CHAIN2,
         '【经】四菩萨——从一佛国至一佛国／无方便入禅生长寿天／舍禅生欲界／方便力不随禅生，贤劫中当得菩提。【论】<b>断灭论之辩</b>（先习忧喜·乳毒酪酥·药师喻，收于《中论》偈「涅槃世间无别」）；无相之辩；钝根之辩；<b>跋陀劫之辩</b>（芥子城拂石喻、贤劫千佛莲华）。'),
        ('sec-3', '叁', '生欲界大家', CHAIN3,
         '【经】以方便力不随禅生，还生欲界刹利大姓，成就众生故。【论】随业生 vs 法性身；清净佛国无三毒无女人；<b>生处之辩</b>五回合——刹利有势力、婆罗门有智慧、居士大富，贫穷自不能利。'),
        ('sec-4', '肆', '生欲界六天', CHAIN4,
         '【经】方便不随禅生，或生四天王天乃至他化自在天，成就众生净佛世界。【论】诸天着五欲难化，何以生彼——须浮摩树林、兜率一生补处、密迹金刚。'),
        ('sec-5', '伍', '生梵天 · 劝请转法轮', CHAIN5,
         '【经】方便入初禅生梵天作大梵王，游一佛国至一佛国劝请未转法轮者。【论】生而不着味、与禅和合故名方便；世世为物主，生鹿中亦为其王。'),
        ('sec-6', '陆', '三生补处 · 释迦方便', CHAIN6,
         '【经】三生补处生有佛处修梵行，兜率寿终来生此间得菩提。【论】十住何以犹修诸行（大聚火于日不现）；<b>罪报之辩</b>三回合——<b>郁多罗恶口方便度五百弟子</b>★、六年苦行非实罪、薄拘卢一果之比；太子登位七日斋洁喻。'),
        ('sec-7', '柒', '六神通游戏 · 净土', CHAIN7,
         '【经】得六神通不生三界；游戏神通——所至无二乘之名、其寿无量、赞三宝名。【论】<b>生身菩萨与法身菩萨</b>；二种菩萨——多集佛功德者至一乘清净无量寿世界，多为众生者至无佛法处。'),
        ('sec-8', '捌', '初发意得禅 · 生有益处', CHAIN8,
         '【经】初发意时得四禅八定，不生三界，常生有益众生之处。【论】无佛世界以十善道利益；佛灭后或出家或在家，财施法施种种利益。'),
        ('sec-9', '玖', '三种菩萨 · 羊马神通', CHAIN9,
         '【经】初发心三等——即入菩萨位、即成佛转法轮、与般若相应净佛世界。【论】<b>乘羊·乘马·乘神通</b>三喻★；大厌世间者留化佛度生；<b>法藏比丘观二百一十亿净土</b>★——庄严其国。'),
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷三十八）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 38  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十八</b>（往生品第四之上）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷三十八释<b>〈往生品〉第四之上</b>：舍利弗两大问——「能习相应者<b>从何处终来生此间</b>？从此间终<b>当生何处</b>？」佛历数菩萨来去的种种情形：他方佛国来、兜率天来、人道中来；不随禅生、生梵天、生兜率……末以<b>三种菩萨</b>（乘羊·乘马·乘神通）收束。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：故事与譬喻最多的一卷</h3>
    <p>断灭论之辩（先习忧喜·乳毒酪酥·药师喻·<b>以刀斫空</b>·《中论》偈）；芥子城拂石喻；<b>郁多罗恶口方便度五百弟子</b>★；六年苦行与马麦之报的<b>罪报之辩</b>；<b>鹅入水</b>·<b>太子斋洁</b>·<b>法藏比丘观二百一十亿净土</b>★。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替各 9 次。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章二谛与三处来生（15 分钟）→ ② <b>贰章断灭论之辩精读</b>（20 分钟，全卷论辩高潮）→ ③ 叁肆伍章生处速读（10 分钟）→ ④ <b>陆章郁多罗故事与罪报之辩</b>（20 分钟）→ ⑤ 柒捌章速读（5 分钟）→ ⑥ 玖章三种菩萨与法藏比丘（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">二谛：世谛说有，第一义说无</div><div class="sub">众生不可得，何以问来去</div><div class="tap">点击展开</div></div>
    <div class="back">为世谛故说有众生，为第一义谛故说众生无所有；为不知名字相、初习行、着、不知他意者说「无众生」，为知者说「有众生」——如军中立密号，有知有不知。矛盾与否，看对谁说。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">毕竟空不遮生死业因缘</div><div class="sub">如以刀斫空，终无所伤</div><div class="tap">点击展开</div></div>
    <div class="back">断灭论以「灭有三种」难无后世——先习忧喜、乳毒酪酥相续受报答之。佛不着有、不着无、不着亦不着，故不容难；《中论》偈：涅槃际为真，世间际亦真，涅槃世无别——毕竟空为破爱着，不为破后世。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">方便力：入禅不随禅生</div><div class="sub">鹅入水，水不令湿</div><div class="tap">点击展开</div></div>
    <div class="back">无方便者着禅味生长寿天、舍禅入不善心堕欲界；有方便者念佛道忆本愿、与禅和合——不随禅无量心生，生有佛处；人身罪结处所，唯大菩萨处之无染累。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="二谛：为世谛说有，为第一义谛说无。又舍利弗天眼见他方菩萨来去所不及故问；声闻轻愍菩萨「三毒未尽当堕何处」，舍利弗欲令众生敬菩萨故问。"><b>问一</b>众生毕竟不可得，舍利弗何以还问「从何处来」？</div>
  <div class="qz" data-a="先习忧喜（小儿生而啼笑）、犊子生知趣乳、子同父母好丑各各不同；烦恼不尽故身情意相续更生——如乳中着毒，变为酪酥毒性犹在；肉眼不见，天眼了了能见，如从一房出入一房。"><b>问二</b>「人死归灭，不见有受后身者」如何破？</div>
  <div class="qz" data-a="在方便：无方便者但着禅味、慈悲心薄，为初禅果报所牵生长寿天；有方便者念佛道忆本愿、入慈心与禅和合——不随禅无量心生，生有佛处，贤劫中当得菩提。"><b>问三</b>同是入初禅，何以有生梵天、生长寿天、生欲界大家之别？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十九</b>　往生品第四之中：续说菩萨往生之相与阿鞞跋致——菩萨何以下生、生诸天净佛世界、别佛世界种种业缘。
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
<div class="credits">生成自 split/38.md 双语对勘版与 split/38.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十八（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d38-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d38-trans')}catch(e){}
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
<title>大智度论 · 卷三十八 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第三十八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">三处来生 — 断灭论之辩 — 郁多罗恶口 — 罪报之辩 — 生身法身 — 乘羊乘马乘神通 — 法藏净土</div>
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
