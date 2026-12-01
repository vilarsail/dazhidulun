#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十四（十力释论）教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_24.py split/24.md split/24.notes.md study/24.html

卷二十四结构（通读 split/24.md 后手工标注）：
    章壹   开卷经句与声闻法次第之辩——【经】十力一句；为何先说九相八念
           （六度先已说）；具足而不取证（畏杖偈「一切」之通）；应具足与
           当学之别（二医喻：小医大医）
    章贰   十力列名·说法因缘——十力逐一列名；为闻者自庆与菩萨勤修说；
           念佛三昧·佛二十一名号；三昧王三昧现瑞释疑；破幻术谤；商主
           宝山喻慰喻菩萨；无量力但说十（十力分职）；初力总摄九力
    章叁   第一力·是处非处——《多性经》佛口自说；论议师广说无是处清单；
           五识心识细辨；良医喻可度不可度（首罗·舍利弗）
    章肆   第二力·业报——业三处摄、报在三世；善恶心受报三时报；必受报业
           （琉璃王灭圣众·薄拘罗不死·佛五百乘车）；待事（弗迦罗婆王千叶
           金莲）；业如债主如画师；《分别业经》行恶生善处；临终心之难
    章伍   第三力·禅定净垢——禅摄色界定、解脱摄一切定；垢净转治；
           行定的时与处；禅定失住增益
    章陆   第四力·上下根——利钝中根判果；软语苦语五根转增；先因力
           今缘力（鸯掘摩罗·四禅比丘增上慢）
    章柒   第五力·种种欲——佛弟子各有所好；三毒相三门对治
    章捌   第六力·性智力——欲与性之别；心性流转链；度生方案全表；
           众生精神画像；五道四生总摄
    章玖   第七至处道·第八宿命——至处道诸家异说；通明力三层次；
           通变为明；初夜得明（国王生子喻）；云何为力
    章拾   第九生死·第十漏尽——天眼四层见境；梵王声闻佛差别；半头遍头
           清净；漏尽同异（三时断与一心断）；二种解脱；热铁丸喻；九十八使
    章拾壹 十力收束三辩——何者最胜（无碍解脱为根本）；今世无人能得何故
           说（断疑·师子吼）；自赞之难（商主导师喻·日月自明）；力义

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
本卷【经】/【论】仅开卷一处，短经文出经文卡；无序言。
标注取舍（宁保守）：「必受报业」与《分别业经》两块叙事密度最高标「缘」；
其余譬如十九处皆嵌在论释段内不另标；「漏尽智力」者，问曰：……一段
原文标签与问难连书，解析后为「论」声部起回合，问难签不能生效（记录于报告）。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 无参运行使用默认路径（与 build_18/19/20/21 一致，供 apply_fix 复验门调用）
    _HERE = os.path.dirname(os.path.abspath(__file__))
    _BASE = os.path.dirname(_HERE)
    SRC = os.path.join(_BASE, 'split', '24.md')
    NOTES = os.path.join(_BASE, 'split', '24.notes.md')
    OUT = os.path.join(_HERE, '24.html')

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

# ---------------- 2. 语义标注层 ◆ 卷二十四（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊶）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：开卷经句与声闻法次第之辩（3 目）——
CHAIN1 = [
    ('先已说六度，声闻法次行', '答曰：六波罗蜜',
     '十力等佛无上法理应先说，何故先说九相八念？——六度先已说；三十七品等声闻法次第行，为过二乘地、教化二乘人令入佛道。'),
    ('具足而不取证·畏杖偈', '答曰：“具足”者',
     '菩萨「具足」声闻法＝了了观知而不取证；如佛偈「一切畏杖痛」是就畏杖处说一切——「具足」亦非取证着法。'),
    ('应具足与当学·二医喻', '答曰：声闻法有量有限',
     '声闻法有量有限故言「应具足」，佛法甚深无量故言「当学般若」——如二医：小医知数十种病，大医无病不知、无药不识。'),
]

# —— 章贰链：十力列名·说法因缘（7 目）——
CHAIN2 = [
    ('十力列名', '是处不是处如实知',
     '【论】一口气列十力名目：是处非处、业报、禅定解脱三昧、上下根、种种欲、种种性、至处道、宿命、天眼、漏尽。'),
    ('为念佛者说·佛名号', '复次，有声闻人及菩萨',
     '答前问：声闻闻之自庆信心、入尽苦道；菩萨闻之勤修当得大功德果——说法为闻者利益。承此说念佛三昧：不唯念佛身，当念佛功德法身——从「一切智人」到「世尊」，二十一名号皆依十力等功德立。'),
    ('法会现瑞·释疑', '复次，佛在王舍城',
     '佛说般若入三昧王三昧放光动地，众生疑佛有何等力——佛言我有诸法实相智力，是力十种，能作如是感动变化。'),
    ('破幻术谤', '复次，佛弟子世世殖善根',
     '佛弟子堕外道闻谤「佛是幻术诳人」生疑——佛自誓：我实有十力四无所畏度众生，非幻诳也。'),
    ('慰喻菩萨·商主喻', '复次，诸菩萨修菩萨道',
     '菩萨苦行难办欲生懈怠——佛言行十力当得无量果报，如商队首领慰喻商人「得至宝山，当得七宝」。'),
    ('无量力但说十·分职', '答曰：诸佛虽有无量力',
     '佛有无量力何以但说十？——十力各司其职：判可度不可度、判三障、判着味、判根深浅……漏尽力令得涅槃，度生足矣。'),
    ('初力摄九·因果遍知', '复次，是处不是处力，定知',
     '是处非处力定了知因果实，中总摄九力；为度众生故于初力中分别出九种——众生现前见谷从种出尚不能知，佛于内外因缘果报了了遍知。'),
]

# —— 章叁链：第一力·是处非处（4 目）——
CHAIN3 = [
    ('《多性经》：无是处相', '如《多性经》中说是处不是处相',
     '女身作转轮圣王无是处、二转轮圣王一时出世无是处、恶业得乐报无是处、五盖覆心离修七觉得涅槃无是处——佛口自说。'),
    ('论议师广说无是处', '诸论议师辈，依是佛语',
     '诸论师依佛语更广其清单：贤圣堕恶道无是处、见谛所断结使更生无是处、五逆人得道无是处、破僧不悔欲见佛无是处……'),
    ('五识细辨·无是处', '无明不能生诸行',
     '二心一时生、五识能分别取相、眼能入禅定、凡夫第六识离我行——皆无是处；心识法相的「无是处」清单至此最细。'),
    ('良医喻：可度不可度', '佛知是处无是处，分别筹量',
     '佛知是处无是处：可度者为说法、不可度者为作因缘——如良医知病可治不可治；声闻或误度如首罗、或失度如舍利弗所不度。'),
]

# —— 章肆链：第二力·业报（7 目）——
CHAIN4 = [
    ('一切业相·三世受报', '“业报智力”者，身口所作业',
     '身口作业、无作业、戒业恶业，佛略说三处摄——过去业报在过去现在未来的七种组合，纤悉皆知。'),
    ('善恶心受报·三时报', '复次，善心中受善',
     '善心中可受善恶无记业报；乐苦业受乐苦报；现报、生报、后报三时各别。'),
    ('必受报业·三大实例', '必受报业，不可得离',
     '必受报业待时待人待处、不求自来——琉璃王杀七万二千得道人目连不能救、薄拘罗投火汤水不死、佛叶中生粳米百味羹。'),
    ('待事受报·千叶金莲', '或待事者，依是事得受业报',
     '业报有待事而受：弗迦罗婆王池生千叶金莲、大会快乐多人出家得道；佛知造业处精细至何国何城何里何舍。'),
    ('业如债主·业如画师', '知善不善所用事物',
     '刀杖教敕、戒相禅支，种种善恶业因缘；业于亿千万世随逐众生如债主随人，能与种种身如工画师作种种像。'),
    ('《分别业经》：行恶生善处', '复次，如《分别业经》中',
     '行恶人好处生、行善人恶处生——罪业未熟善业先熟故；或临终一念善恶心心数法生，亦转生处。'),
    ('临终心力猛利·第二力', '答曰：是心虽时顷少',
     '临终心虽时顷少而猛利如火如毒——垂死心决定猛健故胜百岁行力，如入阵不惜身命名健；是名第二力。'),
]

# —— 章伍链：第三力·禅定净垢（3 目）——
CHAIN5 = [
    ('禅摄色界定·解脱摄一切定', '“禅定解脱三昧净垢分别智力”者',
     '「禅」名四禅摄一切色界定，「解脱」摄一切定；禅定三昧解脱名目虽繁皆名为定——定名心不散乱。'),
    ('垢净分别·转治', '“垢”名爱见慢等诸烦恼',
     '垢是定中杂爱见慢，净是真定如真金；分别者一心不一心、难入易入、转治不转治——淫欲中修慈、瞋人修不净、愚痴思惟边无边。'),
    ('行定的时与处·第三力', '是定中应分别时及住处',
     '身瘦羸非行定时、多人处非行定处（菩萨苦行时自知不能生禅定）；佛知禅定失、住、增益、到涅槃——是名第三力。'),
]

# —— 章陆链：第四力·上下根（3 目）——
CHAIN6 = [
    ('利钝中根·判果判定', '“知众生上下根智力”者',
     '佛知众生利钝中根：是人今生但得初果、但得初禅乃至灭尽定；时解脱、不时解脱；谁堪声闻第一、谁具足六度当得菩提。'),
    ('软语苦语·五根转增', '如是知已，或为略说得度',
     '知根已或略说广说得度、或软语苦语教；是人有余根应令增生信根；利根被遮如鸯掘摩罗、钝根无遮如周利般陀伽。'),
    ('先因力今缘力·第四力', '是人先因力大',
     '是人先因力大、是人今缘力大；欲缚得解、欲解得缚——鸯掘摩罗欲杀母害佛反得解脱，四禅比丘增上慢还入地狱；是名第四力。'),
]

# —— 章柒链：第五力·种种欲（2 目）——
CHAIN7 = [
    ('佛弟子各有所好', '好五欲，如孙陀罗难陀等',
     '好五欲如难陀、好名闻如提婆达、好头陀如迦叶、好多闻如阿难——佛弟子各各有所好，凡夫亦各有所喜。'),
    ('三毒相三门对治', '答曰：如《禅经》中说三毒相',
     '多淫欲人不净门治、多瞋人慈心门治、多愚痴人因缘门治；善欲随心如船顺流，恶欲苦切语如以榍出榍——是名第五力。'),
]

# —— 章捌链：第六力·性智力（5 目）——
CHAIN8 = [
    ('欲与性之别', '“性智力”者，佛知世间种种别异性',
     '「性」是积习深心、「欲」是随缘而起，习欲成性；佛知众生如是性如是欲、从是处来、可度不可度、定不定。'),
    ('心性流转链', '复次，佛知是众生种种性相',
     '所著生欲→欲染心→染心趣向→贵重常觉观→觉观为戏论→常念发行→作业果报——一条心性流转的微细链条。'),
    ('度生方案全表', '复次，佛用是种种性智力',
     '今世后世可度、佛度声闻度共度、赞叹折伏可度、将迎弃舍可度……佛为每一众生开出的度化方案，如一张全表。'),
    ('众生精神画像', '是邪见，是正见',
     '是着断是着常、是多欲是多瞋是多痴、是覆慧是衣裓慧是广慧……众生的精神画像分类至此最密。'),
    ('五道四生总摄·第六力', '复次，佛知：是欲界众生',
     '三界五道四生、有色无色有想无想、短命长命、向道得果——佛以如是分别知世间种种别异性，是名第六力。'),
]

# —— 章玖链：第七至处道·第八宿命（4 目）——
CHAIN9 = [
    ('至处道：诸家异说', '“一切至处道智力”者',
     '业即是道？无漏三昧？第四禅？身念处？一切圣道？——诸论师异说，佛悉遍知诸道至处，是名第七力。'),
    ('通·明·力三层次', '“宿命智力”者，宿命有三种',
     '宿命有通、明、力三层：凡夫但有通，声闻亦通亦明，佛通明力具足——凡夫知宿命所经，不知业因缘相续。'),
    ('通变为明', '声闻人知集谛故',
     '声闻知集谛故了了知业因缘相续；先得宿命通后入见谛道，第八无漏心断见故通变为明——明名见根本。'),
    ('初夜得明·国王生子喻', '答曰：是时非明',
     '佛本为菩萨时先得宿命智，云何说「我初夜得初明」？——尔时但名通，后夜知集因缘故通变为明；如王子生于未王时，追说「王子彼时生」。'),
]

# —— 章拾链：第九生死·第十漏尽（6 目）——
CHAIN10 = [
    ('天眼见生死处', '“生死智力”者，佛用天眼',
     '佛用天眼见众生生死处：凡夫极多见四天下，声闻傍见小千世界，辟支佛百千世界，诸佛无量无边。'),
    ('梵王声闻佛差别', '答曰：大梵王自于千世界中',
     '大梵王立于千世界中央则遍见，在边立则不见；声闻在所住处常见千世界——佛天眼欲见尽见。'),
    ('半头遍头·三昧中天眼', '复次，得天眼人中最第一者',
     '阿泥卢豆天眼半头清净，佛遍头清净；声闻住何三昧中得天眼即住彼中能见，心入余三昧天眼则灭——佛不尔，是名第九力。'),
    ('漏尽同异·三时断一心断', '答曰：虽漏尽是同',
     '漏尽虽同，智慧分别大差别：声闻思惟所断结生住灭三时断，佛一生分时尽断；一心中得一切智、坏一切障、得一切佛法。'),
    ('二种解脱·热铁丸喻', '复次，诸声闻人有二种解脱',
     '声闻烦恼解脱、法障解脱有分限，佛一切解脱；佛智慧烧一切烦恼智力不减，如热铁丸着少绵上火势不减。'),
    ('九十八使唯佛知·第十力', '复次，声闻但知自尽漏',
     '佛独知众生心中九十八使、一百九十六缠；独知苦法智苦比智中断尔所结使性——声闻少知少说皆随佛语，是名第十力。'),
]

# —— 章拾壹链：十力收束三辩（5 目）——
CHAIN11 = [
    ('何者最胜·无碍解脱为本', '答曰：各各于自事中大',
     '十力何者最胜？如水能渍、火能烧，各各于自事中大；初力摄十、漏尽办涅槃——论者言皆以无碍解脱为根本为增上。'),
    ('断疑·破谤·师子吼', '答曰：断人十力中疑故',
     '今生无人能得，佛何故说十力？——断十力中疑、令心决定坚牢、令四众欢喜；外道谤「智慧缩没」，佛自誓如师子吼转梵轮。'),
    ('自赞之难·商主导师喻', '答曰：佛虽无我、无所著',
     '自赞自毁赞他毁他四语智者不行，佛何故自说十力？——大悲度生非为自赞：如导师语贾客我是实语人、如良医言我有良药。'),
    ('功德深远·日月自明', '复次，佛功德深远',
     '佛功德深远若不自说无有知者；有可度者必应为说；如日月出时不念「我照天下当有名称」，既出必自有名。'),
    ('力义：能有所办', '“力”名能有所办',
     '用十力增益智慧故能破论议师、能好说法、能摧伏不顺、于诸法中得自在如大国主——声闻法略说十力义至此收束。'),
]

ALL_CHAINS = (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN7+CHAIN8+CHAIN9+CHAIN10+CHAIN11)
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 本卷以「一问一答」为主，每场辩论成一组（组内一回或多回）。
ROUND_GROUPS = [
    ('声闻法次第之辩', [
        ('问曰：是十力、四无所畏等', '佛无上法，何以先说九相八念？',
         '答：六度先已说；三十七品等声闻法次第行——为过二乘地、教化二乘人令入佛道。'),
        ('问曰：若菩萨具足三十七品', '具足了声闻法，云何不入声闻位？',
         '答：具足观知而不取证——如佛偈「一切畏杖痛」是就畏杖处说一切。'),
        ('问曰：从六波罗蜜至三无漏根', '此后何以改言「当学般若」？',
         '答：声闻法有量有限故言应具足，佛法甚深无量故言当学——小医大医之别。'),
    ], '佛有十力者'),
    ('说十力之辩', [
        ('问曰：是十力，菩萨未得', '未得何以前说？',
         '答：声闻闻之自庆信心入尽苦道，菩萨闻之勤修当得大功德果——说法为闻者利益。'),
        ('问曰：佛有无量力', '无量力为何但说十力？',
         '答：度人因缘说十力足成办其事——十力各司其职：判可度、判三障、判着味……漏尽力令得涅槃。'),
    ], '复次，是处不是处力，定知'),
    ('初力之辩', [
        ('问曰：何等为是“处不是处力”', '何等是处非处力？',
         '答：佛知一切诸法因缘果报定相——从是因缘生如是果报，从是因缘不生如是果报。'),
    ], '“业报智力”者'),
    ('临终心之辩', [
        ('问曰：熟、不熟义可尔', '临终一念，云何胜终身行力？',
         '答：是心虽时顷少而猛利如火如毒——垂死心决定猛健故胜百岁行力，如入阵不惜身命。'),
    ], '“禅定解脱三昧净垢分别智力”者'),
    ('宿命之辩', [
        ('问曰：若佛本为菩萨时', '菩萨先得宿命智，何言初夜得明？',
         '答：尔时但名通，后夜知集因缘故通变为明——如王子生于未王时，追说「王子彼时生」。'),
        ('问曰：“通”、“明”义如是', '通明义已明，云何为力？',
         '答：佛用是明知己身及众生无量无边世宿命因缘所更，种种悉遍知，是为力。'),
    ], '“生死智力”者'),
    ('天眼之辩', [
        ('问曰：大梵王亦能见千世界', '梵王亦见千世界，有何等异？',
         '答：梵王立于千世界中央则遍见，在边立则不见；声闻在所住处常见千世界——佛欲见尽见。'),
    ], '“漏尽智力”者'),
    ('漏尽之辩', [
        ('“漏尽智力”者，问曰：九力', '漏尽既同，佛与小乘何异？',
         '答：漏尽虽同，智慧分别大差别——声闻三时断，佛一生分时尽断；一心中得一切智。'),
    ], '问曰：是十力何者最胜'),
    ('三毒之辩', [
        ('问曰：何等是多欲', '多欲多瞋多痴，何相可辨？',
         '答：如《禅经》说三毒相——多淫欲人不净门治、多瞋人慈心门治、多愚痴人因缘门治。'),
    ], '“性智力”者'),
    ('自说之辩', [
        ('问曰：是十力何者最胜', '十力何者最胜？',
         '答：如水能渍、火能烧，各各于自事中大——论者言皆以无碍解脱为根本为增上。'),
        ('问曰：若是十力独是佛事', '今生无人能得，何故说？',
         '答：断十力中疑、令心决定坚牢、令四众欢喜；外道谤「智慧缩没」，佛自誓如师子吼。'),
        ('问曰：好人法，一事智慧', '无我之人何故自赞十力？',
         '答：大悲度生非为自赞——如导师语贾客我是实语人、如良医言我有良药。'),
    ], '“力”名能有所办'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：熟、不熟义可尔',       # 临终心之难：一念如何胜终身行力
    '问曰：若佛本为菩萨时',       # 初夜得明之难：与前说相违
    '问曰：好人法，一事智慧',     # 自赞之难：无我者何故自赞
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
# 宁保守：本卷譬如十九处多嵌在论释段内不标；仅两块叙事密度最高者标「缘」。
STORIES = [
    ('必受报业，不可得离', '必受报业，不可得离'),        # 琉璃王·薄拘罗·叶中生粳米
    ('复次，如《分别业经》中', '复次，如《分别业经》中'),  # 行恶生善处的经中对话
]
CUES = ()

PREF_LEADS = {}

QCARD_ANCHORS = []   # 节开篇问卡；本卷问难皆在回合内，无需另加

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
    i_title  = find(blocks, '大智度论初品十力释论')            # 卷首标题
    i_author = find(blocks, '圣者龙树造')
    i_jing   = find(blocks, '【经】')
    i_lun    = find(blocks, '【论】')
    i_shili  = find(blocks, '佛有十力者')                      # 贰章起：十力列名
    i_heudeng= find(blocks, '问曰：何等为是“处不是处力”')      # 叁章起：初力
    i_yebao  = find(blocks, '“业报智力”者')                    # 肆章起：第二力
    i_chanding = find(blocks, '“禅定解脱三昧净垢分别智力”者')  # 伍章起：第三力
    i_xiagen = find(blocks, '“知众生上下根智力”者')            # 陆章起：第四力
    i_zhongyu= find(blocks, '“知众生种种欲智力”者')            # 柒章起：第五力
    i_xing   = find(blocks, '“性智力”者')                      # 捌章起：第六力
    i_shengsi= find(blocks, '“生死智力”者')                    # 玖章起：第七八力
    i_loujin = find(blocks, '“漏尽智力”者')                    # 拾章起：第九十力
    i_zuisheng = find(blocks, '问曰：是十力何者最胜')          # 拾壹章起：收束
    i_volend = find(blocks, '大智度论卷第二十四')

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
                H.append('<div class="caption">—— 大智度论卷第二十四 终 ——</div>')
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

    # —— 壹 开卷经句·声闻法次第之辩 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>开卷经句 · 声闻法次第之辩</h2>
    <span class="meta">三目 + 三回合 · 约{chars(i_jing, i_shili)}千字</span></div>
    <p class="lead">【经】一句「欲遍知佛十力……当习行般若波罗蜜」开卷。【论】先答次第之问：佛无上法理应先说，何故先说九相八念？——六度先已说，声闻法次第行；菩萨「具足」声闻法而不取证——如佛先行六年苦行再呵苦行，人说方信。</p>''')
    emit_range(i_title, i_shili - 1)
    H.append('</section>')

    # —— 贰 十力列名·说法因缘 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>十力列名 · 说法因缘</h2>
    <span class="meta">七目 + 二回合 · 约{chars(i_shili, i_heudeng)}千字</span></div>
    <p class="lead">十力逐一列名后连说五重因缘：为念佛者说功德法身（二十一名号）、法会现瑞释疑、破「幻术诳人」之谤、商主宝山喻慰喻苦行菩萨。再答「无量力何以但说十」——<b>十力分职，度生足矣</b>；末点明初力总摄九力。</p>''')
    emit_range(i_shili, i_heudeng - 1)
    H.append('</section>')

    # —— 叁 第一力·是处非处 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>第一力 · 是处非处智力</h2>
    <span class="meta">四目 + 一回合 · 约{chars(i_heudeng, i_yebao)}千字</span></div>
    <p class="lead">第一力详解：《多性经》「女身作转轮王无是处」等佛口自说；论议师更广其清单——贤圣堕恶道、五逆得道、破僧不悔欲见佛，皆无是处；五识心识细辨最密。收以<b>良医喻</b>：可度者说法，不可度者结缘。</p>''')
    emit_range(i_heudeng, i_yebao - 1)
    H.append('</section>')

    # —— 肆 第二力·业报 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>第二力 · 业报智力</h2>
    <span class="meta">七目 + 一回合 · 约{chars(i_yebao, i_chanding)}千字</span></div>
    <p class="lead">业以三处摄、报在三世；<b>必受报业不求自来</b>——琉璃王灭七万二千得道人目连不能救、薄拘罗三投不死、佛叶中生粳米。《分别业经》「行恶人好处生」引出临终一念之难：心力猛利如火如毒，胜百岁行力。</p>''')
    emit_range(i_yebao, i_chanding - 1)
    H.append('</section>')

    # —— 伍 第三力·禅定净垢 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>第三力 · 禅定净垢智力</h2>
    <span class="meta">三目 + 无回合 · 约{chars(i_chanding, i_xiagen)}千字</span></div>
    <p class="lead">「禅」摄色界定、「解脱」摄一切定；垢净之辨在<b>转治</b>——淫欲修慈、瞋人修不净。身瘦羸非行定时，如菩萨苦行时自知不能生禅定。</p>''')
    emit_range(i_chanding, i_xiagen - 1)
    H.append('</section>')

    # —— 陆 第四力·上下根 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>第四力 · 上下根智力</h2>
    <span class="meta">三目 + 无回合 · 约{chars(i_xiagen, i_zhongyu)}千字</span></div>
    <p class="lead">佛知谁今生但得初果、谁当得菩提；略说广说、软语苦语因根而施。<b>欲缚得解、欲解得缚</b>——鸯掘摩罗欲杀母害佛反得解脱，四禅比丘增上慢还入地狱。</p>''')
    emit_range(i_xiagen, i_zhongyu - 1)
    H.append('</section>')

    # —— 柒 第五力·种种欲 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>第五力 · 种种欲智力</h2>
    <span class="meta">二目 + 一回合 · 约{chars(i_zhongyu, i_xing)}千字</span></div>
    <p class="lead">佛弟子各有所好——难陀好五欲、提婆达好名闻、迦叶好头陀、阿难好多闻；三毒相各以<b>不净、慈心、因缘</b>三门对治，如船顺流、以榍出榍。</p>''')
    emit_range(i_zhongyu, i_xing - 1)
    H.append('</section>')

    # —— 捌 第六力·性智力 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>第六力 · 性智力</h2>
    <span class="meta">五目 + 无回合 · 约{chars(i_xing, i_shengsi)}千字</span></div>
    <p class="lead">「性」是积习深心、「欲」是随缘而起。所著生欲→欲染心→趣向→觉观→戏论→作业果报——<b>一条心性流转链</b>；佛据此开可度方案全表，众生精神画像分至最密。</p>''')
    emit_range(i_xing, i_shengsi - 1)
    H.append('</section>')

    # —— 玖 第七至处道·第八宿命 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>第七至处道 · 第八宿命</h2>
    <span class="meta">四目 + 二回合 · 约{chars(i_shengsi, i_loujin)}千字</span></div>
    <p class="lead">至处道诸家异说：业即是道？第四禅？身念处？佛悉遍知。宿命有<b>通、明、力</b>三层——凡夫但有通，声闻亦通亦明，佛具足力；「初夜得明」以国王生子喻会通。</p>''')
    emit_range(i_shengsi, i_loujin - 1)
    H.append('</section>')

    # —— 拾 第九生死·第十漏尽 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>第九生死 · 第十漏尽</h2>
    <span class="meta">六目 + 二回合 · 约{chars(i_loujin, i_zuisheng)}千字</span></div>
    <p class="lead">天眼四层见境：凡夫四天下、声闻小千、辟支佛百千、佛无量世界；阿泥卢豆半头清净，佛遍头清净。漏尽虽同，智慧大别——<b>声闻三时断，佛一生分时尽断</b>；九十八使唯佛遍知。</p>''')
    emit_range(i_loujin, i_zuisheng - 1)
    H.append('</section>')

    # —— 拾壹 十力收束三辩 ——
    H.append(f'''<section class="chapter" id="sec-11">
    <div class="ch-head"><span class="num">拾壹</span><h2>十力收束 · 三辩与力义</h2>
    <span class="meta">五目 + 三回合 · 约{chars(i_zuisheng, i_volend)}千字</span></div>
    <p class="lead">收束三辩：十力何者最胜（<b>皆以无碍解脱为根本</b>）；今世无人能得何故说（断疑、破谤、师子吼）；自赞之难（大悲度生非为名，<b>如日月出时自然有名</b>）。末结「力」义：能有所办。</p>''')
    emit_range(i_zuisheng, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 开卷经句·次第之辩', CHAIN1), ('sec-2', '贰 十力列名·说法因缘', CHAIN2),
                             ('sec-3', '叁 第一力·是处非处', CHAIN3), ('sec-4', '肆 第二力·业报', CHAIN4),
                             ('sec-5', '伍 第三力·禅定净垢', CHAIN5), ('sec-6', '陆 第四力·上下根', CHAIN6),
                             ('sec-7', '柒 第五力·种种欲', CHAIN7), ('sec-8', '捌 第六力·性智力', CHAIN8),
                             ('sec-9', '玖 第七至处道·第八宿命', CHAIN9), ('sec-10', '拾 第九生死·第十漏尽', CHAIN10),
                             ('sec-11', '拾壹 十力收束', CHAIN11)]:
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十四）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 24  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十四</b>（十力）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷二十三以三根「菩萨位」收束声闻法，本卷起进入<b>佛功德门</b>第一品——<b>十力</b>。开卷经句：菩萨欲遍知佛十力、四无所畏、四无碍智、十八不共法、大慈大悲，当习行般若波罗蜜。下一卷释四无所畏，再下卷释十八不共法——佛独有的功德序列由此展开。</p>
  </div>
  <div class="icard">
    <h3>本卷怎么读？</h3>
    <p>体例是「<b>列名—逐力详解</b>」：先一口气列十力名目，再每一力以「问曰…答曰…」展开，内部套路固定：<b>定义→举例→『是名第几力』收束</b>。两个故事必看：必受报业三则（琉璃王、薄拘罗、叶中生粳米）与《分别业经》「行恶人好处生」。术语角标可点击，段末「译」可展开白话。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>本卷【经】/【论】仅开卷一处，短经文出「经文卡」。右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰精读（25 分钟：次第之辩＋十力分职）→ ② 叁肆精读（25 分钟：无是处清单＋业报故事）→ ③ 伍—拾选读（每力抓领读，20 分钟）→ ④ 拾壹收束三辩（10 分钟：最胜·自说·力义）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">十力分职，度生足矣</div><div class="sub">无量力但说十</div><div class="tap">点击展开</div></div>
    <div class="back">是处非处力判可度不可度、业报力判三障、禅定力判着味、根力判深浅、欲性力知所乐所趣、至处道力选解脱门、宿命力知从来、生死力知生处、漏尽力令证涅槃——佛虽有无量力，说十力足成办度生事。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">必受报业，不待因缘</div><div class="sub">琉璃王 · 薄拘罗 · 叶中生粳米</div><div class="tap">点击展开</div></div>
    <div class="back">必受报业或待时、待人、待处，不待技能功勋，不求自来——如琉璃王灭七万二千得道人目连不能救、薄拘罗投火汤水不死。恶熟善未熟则行恶生善处（《分别业经》）；临终一念猛利如火如毒，胜百岁行力。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">佛自说十力非自赞</div><div class="sub">日月出时，必自有名</div><div class="tap">点击展开</div></div>
    <div class="back">自赞自毁赞他毁他四语智者不行；佛大悲度生故说——如导师语贾客「我是实语人」、如良医言「我有良药」。功德深远若不自说无有知者；十力皆以无碍解脱为根本、为增上。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="度人因缘故说十力，足成办其事——十力各司其职：判可度不可度、判业障报障、判着味不着味、判根上下、知所乐所趣、选解脱门、知先所从来、知生处好丑、令得涅槃。"><b>问一</b>佛有无量力，为何但说十力？</div>
  <div class="qz" data-a="罪业未熟、宿世善业已熟故；或临终善心心数法生。临终心虽时顷少而猛利如火如毒，决定猛健故胜百岁行力——如人入阵，不惜身命，名为健。"><b>问二</b>「行恶人好处生，行善人恶处生」，佛怎么解释？</div>
  <div class="qz" data-a="大悲为度众生故说，不为自赞——如商队导师见恶贼诳贾客，言「我是实语人」；如良医言「我有良药」；如日月既出必自有名，非为名称而照。"><b>问三</b>无我、无所著的人，为何还自赞十力？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十五</b>　四无所畏释论——佛于大众中作师子吼的四无所畏：正遍知无畏、漏尽无畏、说障道无畏、说尽苦道无畏。十力是「能有所办」，无所畏是「众中不惧」——两者互为表里。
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
<div class="credits">生成自 split/24.md 双语对勘版与 split/24.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十四（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d24-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d24-trans')}catch(e){}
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
<title>大智度论 · 卷二十四 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十四：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第二十四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">开卷经句 — 声闻法次第之辩 — 十力列名与分职 — 无是处清单 — 业报故事 — 逐力详解 — 自说三辩</div>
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
