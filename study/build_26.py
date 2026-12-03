#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十六（十八不共法释论）教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_26.py split/26.md split/26.notes.md study/26.html

卷二十六结构（通读 split/26.md 后手工标注；本卷问难最密，约四十问）：
    章壹   十八不共法列名·不共之义——三业无失、无异想、无不定心、
           无不知已舍、六无减、三业随智慧行、三世智无碍；
           前十八法二乘有分、后十八始终无分
    章贰   身口无失——无量阿僧祇劫持戒；四罪根拔除；舍利弗三失例
    章叁   念无失——四念处长夜修、宿命通明力三庄严；天问经偈
    章肆   无异想——尼陀除粪人、德护居士火坑毒饭；佛眼六时观；
           不二入法门
    章伍   无不定心——灭尽定之难（常定云何说法）；欲界有定；化人
           俱说；瓶水满喻、天乐喻
    章陆   无不知已舍——三种受；觉有二种（难陀与佛）；入定一月二月
           诸因缘；远离行（岚鞞尼林·鹿林·双树）
    章柒   欲无减——纴针故事（乐欲福德无厌足人）；马宝劫尽火喻；
           药师合药而舍
    章捌   精进无减——欲精进之辩；超越九劫；闻精进觉支惊起；
           大身鹿渡众兽·最后一兔（须跋陀）
    章玖   六无减——念无失与念无减之别（八万劫）；慧无减（三昧油
           灯炷）；但六事无减；知见并举（绳二合一）；法眼知解脱门
    章拾   三业随智慧行——出息入息利益众生；声闻三失例（憍梵波提
           等）；外道众中说法（魔蔽得离）；萨遮祇尼揵汗流淹地；
           现舌相阴藏相；苦切语二种五种；提婆达三逆
    章拾壹 钵衣之辩·十四难·有我无我——八种钵；四天奉钵；金刚身
           不食之难；佛食马麦；十四难四答；无我是实；二种空；
           长爪梵志三见
    章拾贰 三业随智之别·三世智慧无碍——三世各有相；无过去则无
           律仪无五逆；如相品三世一相；二种说法；不可得空；
           福德道智慧道
    章拾叁 迦旃延尼子之辩·结劝——非释子说；真不共法以智慧为义；
           阿毗昙五众摄；入般若实相一相

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
本卷无【经】/【论】交替；天问经偈与「若了知无我」偈入偈声部；
卷首标题与作者译者连书一行；「问曰：」独立成行三处、段尾悬「答曰：」
多处、段尾悬「问曰：」一处，均由模板合并/移挂机制处理。
标注取舍（宁保守）：纴针故事嵌在欲无减定义段内不另标；六块叙事密度
最高者（远离行、闻精进惊起、须跋陀双树、大身鹿、外道众中说法、
萨遮祇尼揵）标「缘」；本卷四十问多为真问难，判定见 NANnan 注。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 无参运行使用默认路径（与 build_18/19/20/21 一致，供 apply_fix 复验门调用）
    _HERE = os.path.dirname(os.path.abspath(__file__))
    _BASE = os.path.dirname(_HERE)
    SRC = os.path.join(_BASE, 'split', '26.md')
    NOTES = os.path.join(_BASE, 'split', '26.notes.md')
    OUT = os.path.join(_HERE, '26.html')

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

# ---------------- 2. 语义标注层 ◆ 卷二十六（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，可截至首个术语角标本身（find 按原文匹配）；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：列名·不共之义（2 目）——
CHAIN1 = [
    ('十八不共法列名', '十八不共②法者',
     '三业无失（身口念）、无异想、无不定心、无不知已舍（1–6）；欲精进念慧解脱解脱知见六无减（7–12）；三业随智慧行（13–15）；三世智慧无碍（16–18）。'),
    ('前十八有分，后十八无分', '答曰：前十八中',
     '三十六法皆佛法，何以独此十八名不共？前十八（十力等）二乘有少分——舍利弗善通法性、宾头卢师子吼第一；后十八始终都无分。'),
]

# —— 章贰链：身口无失（2 目）——
CHAIN2 = [
    ('无量劫持戒·四罪根拔', '答曰：佛于无量阿僧祇劫',
     '佛无量阿僧祇劫持戒清净故身口无失；阿罗汉极多六十劫不久习戒故有失；贪瞋怖畏痴四罪根因缘及习皆已拔。'),
    ('舍利弗三失·佛习尽', '阿罗汉、辟支佛虽拔罪因缘',
     '阿罗汉习不尽故或时有失：舍利弗空寺不知界法、将五百比丘高声被驱遣、不知等食法——佛诸烦恼习尽故无如是失。'),
]

# —— 章叁链：念无失（1 目）——
CHAIN3 = [
    ('念无失四因·宿命庄严', '“念无失”者，四念处',
     '四念处长夜善修、禅定心不散乱、断欲法二爱、得第一心安隐处；复以宿命通明力三种庄严念——引天问经偈：唯有佛一人。'),
]

# —— 章肆链：无异想（2 目）——
CHAIN4 = [
    ('等度众生：尼陀与德护', '“无异想”者',
     '如日出普照：除粪人尼陀得大阿罗汉、德护居士火坑毒饭害佛而当日灭三毒；于舍利弗提婆达亦不爱憎——佛眼六时观谁可度。'),
    ('不二入法门', '复次，不二入法门',
     '异相即二法、二法即邪道；佛观众生从本已来至不生不灭常清净如涅槃——常行不二入法门故无异想。'),
]

# —— 章伍链：无不定心（3 目）——
CHAIN5 = [
    ('定名一心不乱', '“无不定心”者',
     '乱心不能见实事——如水波荡不得见面、风中灯不得好照；定名常摄心善法中住，佛于诸法实相中定不退失。'),
    ('欲界有定·化人俱说', '答曰：“无不定心”者',
     '灭尽定不能起身口业，佛常定云何说法？——欲界中有定入定可说法；声闻入定则无说，佛在定亦能说法亦能游行（密迹经心密）。'),
    ('瓶水满·天乐喻', '复次，声闻有诸烦恼习气故',
     '声闻有习气有退法故散乱，佛智满故无乱——如瓶中水满则无声无动；又如天乐无心而应物，何况佛有心而不说法。'),
]

# —— 章陆链：无不知已舍（3 目）——
CHAIN6 = [
    ('三种受·知已而舍', '“无不知已舍”者',
     '苦受生瞋乐受生爱不苦不乐受生痴；余人于舍受不觉不知，佛于生住灭念念皆知——知已而舍。'),
    ('觉有二种：难陀与佛', '答曰：觉有二种',
     '难陀知受之总相不能别相知，佛念念中悉觉悉知；入定一月二月非无知舍——于大众中疲厌故小息。'),
    ('远离行与入定因缘', '复次，佛世世常爱远离行',
     '母胎岚鞞尼林、得道沤楼频螺林、转法轮鹿林、涅槃双树——长夜乐远离；厌供养、示行禅、为天说法、付嘱弟子，种种因缘入禅定。'),
]

# —— 章柒链：欲无减（2 目）——
CHAIN7 = [
    ('纴针：乐欲福德无厌足', '“欲无减”者，佛知善法恩',
     '老比丘目闇纴针，佛现前自言「我是乐欲福德无厌足人」——功德已尽欲心不息，如劫尽大火、马宝至处去心不止。'),
    ('药师合药而舍', '答曰：度众生有二种',
     '度生之欲未息何以入涅槃？现前得度与灭后得度——如药师为诸子合药与之而舍；灭后得道者少不足言。'),
]

# —— 章捌链：精进无减（3 目）——
CHAIN8 = [
    ('欲为初行，欲增长名精进', '答曰：“欲”为初行',
     '欲即精进则重数？——欲为初行、欲增长名精进：欲如渴欲得饮，精进如方便求饮；欲属意业，精进属三业。'),
    ('超越九劫·闻精进惊起', '复次，是精进诸佛所乐',
     '释迦以精进力超越九劫疾得菩提；背痛小息闻阿难赞精进觉支，佛惊起坐三问「汝赞精进义」——病时犹尚不息。'),
    ('大身鹿渡众兽：最后一兔', '如佛度众生已',
     '末后度须跋陀——前世野火三边俱起，大身鹿跨岸令众兽蹈背而渡，皮肉尽坏忍之至死；最后一兔即须跋陀。'),
]

# —— 章玖链：六无减（5 目）——
CHAIN9 = [
    ('念无失与念无减之别', '“念无减”者，于三世诸法',
     '失念名误错、减名不及；声闻念宿命极多八万劫于广有减，佛念念分别三相——独佛有念无减。'),
    ('慧无减：三昧油灯炷', '“慧无减”者，佛得一切智慧',
     '如酥油丰饶灯炷清净光明盛——三昧为油、念无减为炷，慧光无量；头目髓脑悉舍，一心为集智慧。'),
    ('六无减何以但六', '答曰：一切自利他利中',
     '欲求善法根本、精进而行、念如守门人、慧照断烦恼——四事成办，果报即解脱与解脱知见。'),
    ('知见并举·绳二合一', '答曰：言“知”、言“见”',
     '但知不摄见、但见不摄知——如绳二合为一则牢固；阿毗昙慧有三：知非见、见非知、亦知亦见。'),
    ('法眼知解脱门', '复次，法眼清净',
     '知众生从空无相无作三门入涅槃，观五众门、十二入、十八界种种法门得解脱——佛于解脱知见尽知遍知。'),
]

# —— 章拾链：三业随智慧行（7 目）——
CHAIN10 = [
    ('三业先知后行·出息入息', '“一切身业、一切口业、一切意业随智慧行”者',
     '佛三业先知然后随智慧行——乃至出息入息利益众生，怨恶众生闻佛气息香皆得信心清净。'),
    ('声闻三失例', '声闻、辟支佛无是事',
     '憍梵波提食吐更食、摩头波斯咤跳上梁棚、毕陵伽婆蹉骂恒神小婢——业不随智慧；佛无是事。'),
    ('外道众中：魔蔽得离', '答曰：是事不然',
     '入外道众知今世不信而种后世大因缘；外道默然听婆罗门三谛，佛去而魔蔽得离——皆往诣佛所得道离苦。'),
    ('萨遮祇尼揵汗流淹地', '复次，萨遮祇尼揵子',
     '铜鍱络腹自誓无有人得我难而不流汗——佛反诘皆不能答，汗流淹地举体如渍；佛脱衣示之言「汗在何处」。'),
    ('现舌相阴藏相', '“佛现舌相、阴藏相”者',
     '有人疑佛身二相、应得道而疑故不得——出舌覆面还入口无妨；化宝象宝马示阴藏相，如电光一现。'),
    ('苦切语二种·五种', '佛苦切语诸比丘',
     '苦切语有垢心瞋骂与怜愍教化二种——良马见鞭影便去、钝驴得痛手乃行；五种苦切语中佛唯无烦恼心苦切语。'),
    ('提婆达：狂人死人嗽唾人', '佛语提婆达',
     '罪重当入阿鼻故三种苦切语：似人不能集善故名死人、化天身小儿嗽王唾故名嗽唾人；「僧可付我」之请遭佛斥。'),
]

# —— 章拾壹链：钵衣·十四难·有我无我（8 目）——
CHAIN11 = [
    ('八种钵·瓦铁石', '“佛不听比丘用八种钵”者',
     '宝钵生贪、木钵受垢不听；瓦铁须熏、细石不受垢故佛自畜——石重而佛乳哺力胜一万白香象，慈愍比丘故不听。'),
    ('钵异衣同·四天奉钵', '答曰：侍者虽执持佛钵',
     '侍者持钵不觉重以佛威德力；迦叶衣十万两金佛着为异——佛钵四天王四山头自然生，余人无此；听衣断疑，钵中无望故不听。'),
    ('金刚身何以畜钵', '答曰：佛法有二道',
     '声闻道中佛随人法有所食啖；摩诃衍方便为人现有所啖其实不食——示行人法，若以佛非人，我等云何能行其法。'),
    ('佛食与马麦', '答曰：佛不与者',
     '佛不与者无能食，佛施之则得食——食马麦时以食与阿难、二十亿耳好羹佛以残羹与频婆娑罗王。'),
    ('十四难：四种答', '“佛不答十四难㊶”者',
     '定答、分别义答、反问答、置答；十四难不为涅槃增长疑惑故置答——如问石女黄门儿修短黑白，不应答。'),
    ('无我是实·有无我皆实', '答曰：无我，是实',
     '无我是实（法印）；取无我相着无我是边、破我不取无我是中道；世俗说有我、第一实相说无我——如无名指亦长亦短。'),
    ('众生空与法空', '答曰：不然！佛法有二种空',
     '说无我示众生空、说无有法示法空；有我为在家人说、无我为出家人说；二种说法皆入般若波罗蜜相中。'),
    ('多赞空毁有·长爪三见', '答曰：空无所有',
     '空是十方诸佛法藏（嘱累品）；般若说有无皆无——长爪梵志经三种邪见：一切有、一切无、半有半无，不受诸见即入道。'),
]

# —— 章拾贰链：三世智慧无碍（2 目）——
CHAIN12 = [
    ('三世各有相', '答曰：诸法三世各各有相',
     '若无过去则无出家律仪、无五逆罪福——与禽兽无异；我说过去虽灭可生忆想，如昨日火灭今日生忆念，不可以忆念故火便有。'),
    ('三世一相与二种说法', '答曰：诸佛有二种说法',
     '如相品言三世一相无相——先分别诸法后说毕竟空；通达无碍是分别说，一相无相是毕竟空说；福德道智慧道如日月润熟万物。'),
]

# —— 章拾叁链：迦旃延尼子之辩·结劝（3 目）——
CHAIN13 = [
    ('迦旃延尼子非释子说', '答曰：以是故，名迦旃延尼子',
     '十力四无畏大悲三不共意止为十八不共法？——若释子则不作是说；三十六法于佛法中如大海一渧，何以重数为十八？'),
    ('真不共法以智慧为义', '答曰：如是十八不共法',
     '非三藏中说亦余经所不说，声闻论议师处处撰集取摩诃衍名目重数——无见顶足下柔软不应在数；不共法皆以智慧为义。'),
    ('阿毗昙五众摄·入般若一相', '复次，是十八不共法',
     '阿毗昙以五众摄十八法皆在四禅中；初如是分别，入般若波罗蜜诸法实相中尽皆一相——入佛心皆一寂灭相。'),
]

ALL_CHAINS = (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN7+CHAIN8+CHAIN9+CHAIN10+CHAIN11+CHAIN12+CHAIN13)
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 本卷问难最密（约四十问），按主题切成十五组。
ROUND_GROUPS = [
    ('不共之义之辩', [
        ('问曰：是三十六法', '何以独以十八为不共？',
         '答：前十八中声闻辟支佛有分，后十八中无分——舍利弗善通法性、宾头卢师子吼第一，是前十八有分之证。'),
    ], '问曰：何以故佛“无身失”'),
    ('身口无失之辩', [
        ('问曰：何以故佛“无身失”', '佛何故身口无失？',
         '答：无量阿僧祇劫持戒清净；阿罗汉极多六十劫不久习戒故有失；四罪根及习皆拔。'),
    ], '“念无失”者，四念处'),
    ('常定之辩', [
        ('问曰：定名从未到地', '常在定中，云何游行说法？',
         '答：定有种种义——欲界中有定入定可说法；佛于实相中定不退失；如天乐无心而应物。'),
    ], '“无不知已舍”者'),
    ('舍受之辩', [
        ('问曰：此中何等为舍', '何等为舍？',
         '答：不苦不乐即是舍，二处舍亦是舍——余人不觉念念生住灭，佛念念尽皆了知。'),
        ('问曰：若尔者，佛何以为难陀说', '难陀亦觉受生住灭，与佛何异？',
         '答：觉有二种——难陀知总相，佛念念中别相悉觉悉知。'),
        ('问曰：何等是知已舍因缘', '入定一月二月，何等因缘？',
         '答：于大众中疲厌故小息；又有远离行、厌供养、示行禅、付嘱弟子等种种因缘。'),
    ], '“欲无减”者，佛知善法恩'),
    ('欲无减之辩', [
        ('问曰：如佛尝断一切善法中欲', '既断善法中欲，何言欲无减？',
         '答：所断是未得欲得、得已欲增之欲；今言欲是乐欲福德无厌足——功德已尽欲心不息。'),
        ('问曰：若佛欲度众生未息', '度生之欲未息，何以入涅槃？',
         '答：度众生有二种——现前得度与灭后得度；如药师为诸子合药与之而舍。'),
        ('问曰：佛灭度后', '灭度后亦有得道者？',
         '答：虽有得阿罗汉者少不足言——如大国征伐虽少有所得不名为得。'),
    ], '“精进无减”者'),
    ('欲精进之辩', [
        ('问曰：若尔者，无有十八不共法', '欲即精进，岂非重数？',
         '答：欲为初行、欲增长名精进——欲如渴欲得饮，精进如方便求饮；欲属意业，精进属三业。'),
    ], '复次，是精进诸佛所乐'),
    ('念无减之辩', [
        ('问曰：先已说“念无失”', '念无失与念无减，一异何别？',
         '答：失念名误错、减名不及——失念是威仪中失念，无减是禅定神通中念三世通达。'),
        ('问曰：何以故念无减独是佛法', '何以念无减独是佛法？',
         '答：声闻念宿命极多八万劫于广有减；佛念念分别三相，无有一法而不念。'),
    ], '“慧无减”者，佛得一切智慧'),
    ('六无减之辩', [
        ('问曰：佛一切法中无减', '何以但六事中无减？',
         '答：欲精进念慧四事能办自利利他，果报即解脱与解脱知见——六事摄尽。'),
        ('问曰：解脱知见者，但言“知”', '既言知，何以复言见？',
         '答：言知言见事得牢固——如绳二合为一则牢固；但知不摄见、但见不摄知。'),
    ], '“一切身业、一切口业、一切意业随智慧行”者'),
    ('三业随智之难', [
        ('问曰：若尔者，佛或时身、口业', '现胸臆、骂弟子、自用石钵——似不随智？',
         '答：皆先有智慧然后随智行——入外道众种后世因缘、苦切语怜愍教化、现二相断疑。'),
        ('问曰：提婆达得禅定', '提婆达已离欲，云何嗽唾？',
         '答：恶心深根亦利——离欲故能变化，嗽唾时便失，利根故求时便得。'),
    ], '“佛不听比丘用八种钵”者'),
    ('钵衣之辩', [
        ('问曰：瓦、铁钵皆亦受垢腻', '瓦铁亦受垢，何以听畜？',
         '答：不熏不听；石有粗细，细者不受垢故佛自畜——重故不听比丘，佛乳哺力胜一万白香象。'),
        ('问曰：侍者罗陀', '侍者执钵，何以不怜愍？',
         '答：佛威德力加持不觉为重，阿难身力亦大；又细石难得、粗者受垢，故不听用。'),
        ('问曰：若钵应异，衣何以同', '钵异而衣同？',
         '答：佛衣亦异——迦叶衣、耆域衣皆十万两金，佛敕作僧伽梨受着。'),
        ('问曰：佛因是告诸比丘', '衣异而后听，钵独不听？',
         '答：佛钵不从人受——四天王奉钵时未有众僧，后无人能与石钵；听衣断疑，钵中无望。'),
        ('问曰：如《经》中说：“佛金刚身', '金刚身不恃仰食，何以畜钵？',
         '答：声闻道中随人法有所食啖，摩诃衍方便为人现有所啖其实不食。'),
        ('问曰：云何是方便', '云何是方便？',
         '答：佛欲度人示行人法——若以佛非人，我等云何能行其法。'),
        ('问曰：若佛不食，所受者在何处', '所受之食在何处？',
         '答：佛事不可思议，不应致问。'),
        ('问曰：若尔者，今僧中说', '佛食无人能消，何义？',
         '答：佛不与者无能食，佛施之则得食——食马麦与阿难、残羹与频婆娑罗王为证。'),
    ], '“佛不答十四难㊶”者'),
    ('有我无我之辩', [
        ('问曰：若尔者，何等为实', '有我无我，何等为实？',
         '答：无我是实（法印）；善根未熟者为说有我，恐堕断灭见。'),
        ('问曰：若尔者，如〈迦叶问〉中', '迦叶问经言二边皆舍，何言无我是实？',
         '答：说无我有二种——取无我相着无我是边，破我不取无我是中道。'),
        # 该问的「问曰：」悬于上段段尾且前邻是逗号（不在 PUNCT_TURN），不产生独立问块，
        # 故回合锚点取上段「"佛处处说诸法有…"者，问曰：」整段
        ('“佛处处说诸法有，处处说诸法无”者', '有即有我无即无我，何以更说？',
         '答：佛法有二种空——说无我示众生空，说无有法示法空。'),
    ], '此二皆实，如无名指'),
    ('空有之辩', [
        ('问曰：若是二事皆实，佛何以故多赞叹空', '何以多赞空而毁訾有？',
         '答：空是十方诸佛贤圣法藏——说有法为教化，久后皆入无所有法藏。'),
        ('问曰：若尔者，云何《般若波罗蜜》言', '般若言观五众空非是道？',
         '答：般若说有无皆无——长爪梵志经三种邪见，不受诸见即入道；着空相起诤是非实智。'),
    ], '问曰：初说身无失'),
    ('三业与三世之辩', [
        ('问曰：初说身无失', '三无失与三业随智，有何差别？',
         '答：先三种无失不说因缘，今说因缘——随智慧行故不失；先以智慧起三业故无失。'),
        ('问曰：过去诸法已灭已尽', '三世皆无住，云何通达无碍？',
         '答：若无过去未来，但一念顷佛不得成就无量功德、不得一心有十智——知有过去未来。'),
        ('问曰：若过去、未来、现在皆有者', '三世皆有，何等是无？',
         '答：若不失有何咎——无常名生灭败坏不可得，非谓无法。'),
        ('问曰：若“无”无常', '若无无常则无罪福生死？',
         '答：三世各各有相——过去法有过去相；若无过去则无律仪无五逆罪福，与禽兽无异。'),
    ], '问曰：《般若波罗蜜．如相品》中'),
    ('如相品之辩', [
        ('问曰：《般若波罗蜜．如相品》中', '三世一相无相，云何言通达无碍？',
         '答：诸佛二种说法——先分别诸法后说毕竟空；非一切智人于三世智慧有碍。'),
        ('问曰：无相是为有边', '无相岂非有边？',
         '答：若无相即是无边——无相亦不可得、空亦不可得，是名不可得空。'),
    ], '复次，佛有二种道'),
    ('迦旃延之辩', [
        ('问曰：若尔者，迦栴延尼子何以言', '迦旃延尼子何以重数为十八？',
         '答：以是故名迦旃延尼子——若释子则不作是说；三十六法于佛法中如大海一渧。'),
        ('问曰：声闻、辟支佛、菩萨，不能尽知遍知', '二乘不能尽知，故言不共？',
         '答：佛说十力义不言尽知遍知——言尽知遍知者，诸论议师说。'),
        ('问曰：汝先自言摩诃衍经中说', '汝引摩诃衍经为证，何益于我？',
         '答：汝不信摩诃衍不应以为证——汝自当说声闻法为证。'),
        ('问曰：十八不共法，二乘亦应有分', '常无失二乘亦有，皆应有分？',
         '答：常无失故名为不共，不以不失为不共——声闻于常无失中无分。'),
        ('问曰：我等分别十八不共法，不重数也', '我等别立十八，不重数？',
         '答：非三藏中说——声闻论议师处处撰集；无见顶足下柔软不应在数，不共法皆以智慧为义。'),
    ], '复次，是十八不共法'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：定名从未到地',             # 灭尽定之难：常定云何说法
    '问曰：如佛尝断一切善法中欲',     # 经文矛盾：断欲 vs 欲无减
    '问曰：若佛欲度众生未息',         # 度生未息何以入涅槃
    '问曰：佛灭度后',                 # 灭度后亦有得道者之难
    '问曰：若尔者，无有十八不共法',   # 欲即精进则重数之难
    '问曰：若尔者，佛或时身、口业',   # 现胸臆骂弟子等似不随智之大难
    '问曰：如《经》中说：“佛金刚身', # 金刚身不食何以畜钵
    '问曰：若尔者，如〈迦叶问〉中',   # 迦叶问经二边之难
    '问曰：若是二事皆实，佛何以故多赞叹空',  # 多赞空毁有之难
    '问曰：若尔者，云何《般若波罗蜜》言',    # 般若观空非道之难
    '问曰：过去诸法已灭已尽',         # 三世无住之难
    '问曰：若过去、未来、现在皆有者', # 三世皆有堕常之难
    '问曰：若“无”无常',              # 无常无罪福之难
    '问曰：《般若波罗蜜．如相品》中', # 三世一相之难
    '问曰：无相是为有边',             # 无相有边之难
    '问曰：汝先自言摩诃衍经中说',     # 汝不信摩诃衍之难
    '问曰：十八不共法，二乘亦应有分', # 常无失二乘亦有之难
    '问曰：我等分别十八不共法，不重数也',    # 小乘论师自辨
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
# 宁保守：纴针故事嵌在欲无减定义段内不另标；以下六块叙事密度最高标「缘」。
STORIES = [
    ('复次，佛世世常爱远离行', '复次，佛世世常爱远离行'),      # 岚鞞尼林·鹿林·双树
    ('复次，如说：一时，佛告阿难', '复次，如说：一时，佛告阿难'),  # 背痛小息闻精进觉支惊起
    ('如佛度众生已，于萨罗林中', '如佛度众生已，于萨罗林中'),  # 末后度须跋陀
    ('诸比丘白佛言：“世尊！甚为希有', '诸比丘白佛言：“世尊！甚为希有'),  # 大身鹿渡众兽·最后一兔
    ('又如此经，佛往外道众中说法', '又如此经，佛往外道众中说法'),  # 外道大会默然·魔蔽得离
    ('复次，萨遮祇尼揵子，铜鍱络腹', '复次，萨遮祇尼揵子，铜鍱络腹'),  # 铜鍱络腹·汗流淹地
]
CUES = ()

PREF_LEADS = {}

QCARD_ANCHORS = []   # 本卷问难皆在回合内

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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论初品中十八不共法')       # 卷首标题（作者译者连书同行）
    i_shen   = find(blocks, '问曰：何以故佛“无身失”')         # 贰章起：身口无失
    i_nian   = find(blocks, '“念无失”者，四念处')             # 叁章起：念无失
    i_wuyi   = find(blocks, '“无异想”者')                     # 肆章起：无异想
    i_wubud  = find(blocks, '“无不定心”者')                   # 伍章起：无不定心
    i_she    = find(blocks, '“无不知已舍”者')                 # 陆章起：无不知已舍
    i_yu     = find(blocks, '“欲无减”者，佛知善法恩')         # 柒章起：欲无减
    i_jing   = find(blocks, '“精进无减”者')                   # 捌章起：精进无减
    i_nian2  = find(blocks, '“念无减”者，于三世诸法')         # 玖章起：六无减
    i_sanye  = find(blocks, '“一切身业、一切口业、一切意业随智慧行”者')  # 拾章起：三业随智
    i_bosha  = find(blocks, '“佛不听比丘用八种钵”者')         # 拾壹章起：钵衣十四难
    i_chubu  = find(blocks, '问曰：初说身无失')               # 拾贰章起：三业随智之别·三世
    i_jiayanni = find(blocks, '问曰：若尔者，迦栴延尼子何以言')  # 拾叁章起：迦旃延之辩
    i_volend = find(blocks, '大智度论卷第二十六')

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

    caption_set = {i_title}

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
                H.append('<div class="caption">—— 大智度论卷第二十六 终 ——</div>')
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

    # —— 壹 列名·不共之义 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>十八不共法列名 · 不共之义</h2>
    <span class="meta">二目 + 一回合 · 约{chars(i_title, i_shen)}千字</span></div>
    <p class="lead">三十六法皆佛法，何以独此十八名「不共」？——<b>前十八法（十力等）二乘有少分，后十八法始终都无分</b>。舍利弗善通法性、宾头卢师子吼第一，是前十八有分之证。</p>''')
    emit_range(i_title, i_shen - 1)
    H.append('</section>')

    # —— 贰 身口无失 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>身口无失</h2>
    <span class="meta">二目 + 一回合 · 约{chars(i_shen, i_nian)}千字</span></div>
    <p class="lead">无量阿僧祇劫持戒清净、贪瞋怖畏痴四罪根及习皆拔。阿罗汉习不尽故或时有失——<b>舍利弗空寺不知界法、高声被驱遣、不知等食法</b>三例，反衬佛诸烦恼习尽。</p>''')
    emit_range(i_shen, i_nian - 1)
    H.append('</section>')

    # —— 叁 念无失 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>念无失</h2>
    <span class="meta">一目 + 无回合 · 约{chars(i_nian, i_wuyi)}千字</span></div>
    <p class="lead">四念处长夜善修、禅定心不散乱、断欲法二爱、得第一心安隐处；复以<b>宿命通、明、力三种庄严念</b>。《天问经》偈收束：唯有佛一人。</p>''')
    emit_range(i_nian, i_wuyi - 1)
    H.append('</section>')

    # —— 肆 无异想 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>无异想</h2>
    <span class="meta">二目 + 无回合 · 约{chars(i_wuyi, i_wubud)}千字</span></div>
    <p class="lead">如日出普照万物：除粪人尼陀得大阿罗汉、<b>德护居士火坑毒饭害佛而当日灭三毒</b>；于舍利弗与提婆达亦不爱憎。<b>不二入法门</b>：异相即二法、二法即邪道。</p>''')
    emit_range(i_wuyi, i_wubud - 1)
    H.append('</section>')

    # —— 伍 无不定心 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>无不定心</h2>
    <span class="meta">三目 + 一回合 · 约{chars(i_wubud, i_she)}千字</span></div>
    <p class="lead">乱心不能见实事——如水波荡不得见面。灭尽定之难：常在定中云何游行说法？——<b>欲界有定、化主化人俱能说</b>；佛智满故无乱如瓶水满；天乐无心尚能应物，何况佛心。</p>''')
    emit_range(i_wubud, i_she - 1)
    H.append('</section>')

    # —— 陆 无不知已舍 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>无不知已舍</h2>
    <span class="meta">三目 + 三回合 · 约{chars(i_she, i_yu)}千字</span></div>
    <p class="lead">三种受中余人不觉舍受，佛于生住灭念念皆知——知已而舍。难陀知总相、佛知别相；入定一月二月是<b>疲厌小息非无知舍</b>：母胎岚鞞尼林、得道沤楼频螺林、涅槃双树——长夜乐远离。</p>''')
    emit_range(i_she, i_yu - 1)
    H.append('</section>')

    # —— 柒 欲无减 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>欲无减</h2>
    <span class="meta">二目 + 三回合 · 约{chars(i_yu, i_jing)}千字</span></div>
    <p class="lead">全卷最著名的故事：<b>老比丘目闇纴针，佛现前自言「我是乐欲福德无厌足人」</b>——功德已尽欲心不息，如劫尽大火、马宝至处去心不止。度生之欲未息何以入涅槃？如药师为诸子合药与之而舍。</p>''')
    emit_range(i_yu, i_jing - 1)
    H.append('</section>')

    # —— 捌 精进无减 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>精进无减</h2>
    <span class="meta">三目 + 一回合 · 约{chars(i_jing, i_nian2)}千字</span></div>
    <p class="lead">欲为初行、欲增长名精进。释迦以精进力<b>超越九劫</b>疾得菩提；背痛小息闻阿难赞精进觉支，佛惊起坐三问「汝赞精进义」。压卷故事：<b>大身鹿跨岸令众兽蹈背而渡，最后一兔即须跋陀</b>。</p>''')
    emit_range(i_jing, i_nian2 - 1)
    H.append('</section>')

    # —— 玖 六无减 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>念慧解脱四无减</h2>
    <span class="meta">五目 + 二回合 · 约{chars(i_nian2, i_sanye)}千字</span></div>
    <p class="lead">失念名误错、减名不及——声闻念宿命极多八万劫。慧无减如<b>三昧为油、念无减为炷</b>，慧光无量；欲精进念慧四事成办自利利他。知见并举<b>如绳二合为一则牢固</b>；法眼知众生从三门入涅槃。</p>''')
    emit_range(i_nian2, i_sanye - 1)
    H.append('</section>')

    # —— 拾 三业随智慧行 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>三业随智慧行</h2>
    <span class="meta">七目 + 二回合 · 约{chars(i_sanye, i_bosha)}千字</span></div>
    <p class="lead">乃至出息入息利益众生。他宗大难：现胸臆、骂弟子、入外道众无信受，似不随智？——皆先有智慧然后随智行。<b>外道默然听三谛、魔蔽得离</b>；萨遮祇尼揵汗流淹地；苦切语五种，佛唯无烦恼心苦切语。</p>''')
    emit_range(i_sanye, i_bosha - 1)
    H.append('</section>')

    # —— 拾壹 钵衣·十四难·有我无我 ——
    H.append(f'''<section class="chapter" id="sec-11">
    <div class="ch-head"><span class="num">拾壹</span><h2>钵衣之辩 · 十四难 · 有我无我</h2>
    <span class="meta">八目 + 八回合 · 约{chars(i_bosha, i_chubu)}千字</span></div>
    <p class="lead">八回合连辩：瓦铁钵须熏、<b>佛钵四天王四山头自然生</b>；金刚身不食何以畜钵——摩诃衍方便为人现有所啖。十四难四答（置答）；<b>无我是实、取无我是边</b>；说无我示众生空、说无法示法空——长爪梵志三见，不受诸见即入道。</p>''')
    emit_range(i_bosha, i_chubu - 1)
    H.append('</section>')

    # —— 拾贰 三业随智之别·三世智慧无碍 ——
    H.append(f'''<section class="chapter" id="sec-12">
    <div class="ch-head"><span class="num">拾贰</span><h2>三业随智之别 · 三世智慧无碍</h2>
    <span class="meta">二目 + 六回合 · 约{chars(i_chubu, i_jiayanni)}千字</span></div>
    <p class="lead">先三种无失不说因缘，今说因缘——随智慧行故不失。三世之辩：<b>若无过去则无律仪无五逆罪福</b>；三世各各有相，过去虽灭可生忆想（昨日火灭）。如相品三世一相——<b>先分别诸法后说毕竟空</b>，福德道智慧道如日月润熟万物。</p>''')
    emit_range(i_chubu, i_jiayanni - 1)
    H.append('</section>')

    # —— 拾叁 迦旃延之辩·结劝 ——
    H.append(f'''<section class="chapter" id="sec-13">
    <div class="ch-head"><span class="num">拾叁</span><h2>迦旃延尼子之辩 · 结劝</h2>
    <span class="meta">三目 + 五回合 · 约{chars(i_jiayanni, i_volend + 1)}千字</span></div>
    <p class="lead">迦旃延尼子以十力等重数为十八？——<b>若释子则不作是说</b>；汝不信摩诃衍不应以为证。声闻论议师处处撰集，<b>真不共法皆以智慧为义、不说自然果报法</b>；入般若实相中尽皆一相，入佛心皆一寂灭相。</p>''')
    emit_range(i_jiayanni, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 列名·不共之义', CHAIN1), ('sec-2', '贰 身口无失', CHAIN2),
                             ('sec-3', '叁 念无失', CHAIN3), ('sec-4', '肆 无异想', CHAIN4),
                             ('sec-5', '伍 无不定心', CHAIN5), ('sec-6', '陆 无不知已舍', CHAIN6),
                             ('sec-7', '柒 欲无减', CHAIN7), ('sec-8', '捌 精进无减', CHAIN8),
                             ('sec-9', '玖 念慧解脱四无减', CHAIN9), ('sec-10', '拾 三业随智慧行', CHAIN10),
                             ('sec-11', '拾壹 钵衣·十四难·有无', CHAIN11), ('sec-12', '拾贰 三世智慧无碍', CHAIN12),
                             ('sec-13', '拾叁 迦旃延之辩·结劝', CHAIN13)]:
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十六）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 26  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十六</b>（十八不共法）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷二十四十力、卷二十五四无所畏，本卷<b>十八不共法</b>——佛功德三部曲的收束：三十六法中唯此十八，二乘「<b>始终都无分</b>」。下卷起释大慈大悲，转入四无量心。</p>
  </div>
  <div class="icard">
    <h3>本卷怎么读？</h3>
    <p>体例是「列名—逐法释—难—答」，本卷问难最密（约四十问，多为真问难：经文矛盾、外道讥嫌、小乘论师自辨）。两个必看故事：<b>纴针</b>（我是乐欲福德无厌足人）与<b>大身鹿渡众兽</b>（最后一兔即须跋陀）；两个对喻：<b>天乐应物</b>与<b>瓶水满则无声</b>。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>本卷无【经】/【论】交替；两处偈颂入偈声部。右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；顶部开关可展开<b>白话对照</b>，段末「译」可单段展开。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（90 分钟）</h3>
    <p>① 壹（10 分钟）→ ② 贰—陆（20 分钟：三无失＋无异想＋无不定心）→ ③ 柒捌精读（20 分钟：纴针＋大身鹿）→ ④ 玖拾拾壹选读（25 分钟：六无减＋钵衣十四难）→ ⑤ 拾贰拾叁（15 分钟：三世无碍＋迦旃延之辩）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">不共＝常无失、始终无分</div><div class="sub">不以暂不失为不共</div><div class="tap">点击展开</div></div>
    <div class="back">前十八法（十力四无畏四无碍）二乘有少分；后十八法始终都无分。常无失故名为不共，不以暂不失为不共——声闻于「常无失」中无分；真不共法皆以智慧为义，不说自然果报法。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">功德已尽，欲心不息</div><div class="sub">纴针 · 大身鹿渡众兽</div><div class="tap">点击展开</div></div>
    <div class="back">佛为目闇比丘纴针，自言「我是乐欲福德无厌足人」——虽更无功德可得，欲心亦不休。前世大身鹿跨岸令众兽蹈背而渡，皮肉尽坏忍之至死，最后一兔即须跋陀——精进无减，世世不息。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">有我无我皆是实</div><div class="sub">二种空入般若相</div><div class="tap">点击展开</div></div>
    <div class="back">无我是实（法印）；取无我相着无我是边、破我不取无我是中道。说无我示众生空、说无有法示法空；有我为在家人说、无我为出家人说——如无名指亦长亦短，二种说法皆入般若波罗蜜相。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="前十八法（十力、四无所畏、四无碍）声闻辟支佛有少分——舍利弗善通法性、宾头卢师子吼第一；后十八法始终都无分。常无失故名为不共，不以暂不失为不共。"><b>问一</b>三十六法皆是佛法，何以独以十八为「不共」？</div>
  <div class="qz" data-a="定有种种义：常摄心善法中住即是定；欲界中有定，入定可说法；声闻入定则无说，佛在定亦能说法亦能游行（密迹经心密）——如天乐无心尚能应物，何况佛有心。"><b>问二</b>灭尽定中不能起身口业，佛常在定，云何能游行说法？</div>
  <div class="qz" data-a="无我是实（法印）；但取无我相着无我是边，破我不取无我、自然舍离是中道。随顺世俗说有我、依第一实相说无我——如无名指观中指则短、观小指则长，长短皆实。"><b>问三</b>佛处处说有我、处处说无我，何者为实？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十七</b>　大慈大悲释论——四无量心中之大慈（与乐）大悲（拔苦）：缘无量众生、悲心三昧、大悲与声闻慈悲之别。佛功德门之后，菩萨行门的正式展开。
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
<div class="credits">生成自 split/25.md 双语对勘版与 split/25.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十六（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d26-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d26-trans')}catch(e){}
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
<title>大智度论 · 卷二十六 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十六：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷二十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">十八法列名 — 三无失 — 无异想 — 无不定心 — 无不知已舍 — 六无减 — 三业随智慧行 — 钵衣十四难 — 三世无碍 — 迦旃延之辩</div>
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
