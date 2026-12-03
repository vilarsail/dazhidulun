#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十九 教学页生成脚本（依 dialogue-theater-page skill）

用法：
    python3 study/build_19.py split/19.md split/19.notes.md study/19.html

数据：
    split/19.md        原文＋白话逐段对照
    split/19.notes.md  ① 术语　释义……（40 条）
输出：
    study/19.html      单文件自包含教学页（一卷一页）

卷十九结构（通读 split/19.md 后手工标注）：
    章壹   三十七品通三乘——何以于菩萨道中说声闻法；九地学而不取证；
           龙王降雨喻；仰射空中喻（方便箭射般若箭）；世间即是涅槃
    章贰   何以说三十七——众生心种种（药师喻）；一法至四法度人；
           信力大故一时说；十法为根本；念处乃至道名义
    章叁   三十七品次第——次第之辩（应先说道？）；入道行进图至入涅槃城
    章肆   四念处·身念处——四观破四颠倒；五种不净各配一偈；身是众苦生处；
           身亦有乐之难；不自在故无我
    章伍   受念处——三种受；乐受皆从颠倒生；一斗蜜投大河；
           无漏乐之辩二回合（羊近于虎喻）
    章陆   心念处——谁受是乐；心一念不住（新衣喻）；心无常最易得
    章柒   法念处·无我之辩——心属谁谁使心；神我之辩二回合（神无相故无）
    章捌   三种念处·阿毗昙分别——性共缘三念处；四句料简
    章玖   内外之辩——内外身受心法四问四答；内苦外苦四百四病
    章拾   四正勤·四如意足——正勤正道之名；美食得盐喻；二足好马喻；四种定
    章拾壹 五根五力·七觉·八道（声闻分别）——五种邪命；八道三分；配诸地
    章拾贰 摩诃衍·菩萨四念处——行厕·身车识牛；无作智门；心性本净客尘所染
    章拾叁 菩萨五根五力——旋火轮·空拳诳小儿；善知众生诸根；天魔不沮坏
    章拾肆 菩萨七觉分·八圣道——真喜·戏论尽舍；正思惟断一切思惟分别；
           去业之辩四回合（一切业空是名正业）；过二乘地入菩萨位

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：观死尸、疥病、药师等譬喻皆嵌于论段中不转「缘」；
仅「或说一法度众生」佛与比丘问答独立成段、整段标「缘」。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    HERE_DIR = os.path.dirname(os.path.abspath(__file__))
    BASE = os.path.dirname(HERE_DIR)
    SRC = os.path.join(BASE, 'split', '19.md')
    NOTES = os.path.join(BASE, 'split', '19.notes.md')
    OUT = os.path.join(BASE, 'study', '19.html')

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

# ---------------- 2. 语义标注层 ◆ 卷十九（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：三十七品通三乘（8 目）——
CHAIN1 = [
    ('菩萨应学一切道', '答曰：菩萨摩诃萨，应学一切善法',
     '菩萨应学一切善法一切道：干慧地乃至佛地九地应学而不取证，佛地亦学亦证。'),
    ('经中何曾限之', '复次，何处说三十七品',
     '《般若·摩诃衍品》佛自说四念处乃至八圣道分是摩诃衍；三藏中亦不说三十七品独是小乘法。'),
    ('龙王降雨喻', '佛以大慈故，说三十七品',
     '佛以大慈说涅槃道，随众生愿因缘各得其道——如龙王降雨普雨天下，雨无差别，根大者多受。'),
    ('义推非菩萨道？', '答曰：菩萨虽久住生死中',
     '菩萨虽久住生死，亦应知实道非实道——以实法行诸波罗蜜，学是法而未具足六度故不取证。'),
    ('仰射空中喻', '如佛说：“譬如仰射空中',
     '般若箭射三解脱门空中，复以方便箭射般若箭令不堕——不疾取涅槃的名画面。'),
    ('忍苦须实智', '复次，若如汝所说菩萨久住',
     '久住生死受种种苦，非实智云何能忍？以般若力转世间为道果涅槃——不住法住般若中。'),
    ('世间即是涅槃', '复次，声闻、辟支佛法中',
     '声闻法不说世间即涅槃（智慧不深入）；菩萨法说世间即是涅槃——色即是空，空即是涅槃。'),
    ('不厌世间不乐涅槃', '菩萨摩诃萨得是实相故',
     '得实相故不厌世间不乐涅槃；三十七品是实智之地——本章总纲收束。'),
]

# —— 章贰链：何以说三十七（6 目）——
CHAIN2 = [
    ('四念处足矣，何以三十七', '答曰：四念处虽具足能得道',
     '众生心种种、结使种种、所乐所解种种——佛法一实一相，为众生故八万四千法聚分别说。'),
    ('对症下药·药师喻', '以有众生厌苦着乐',
     '厌苦着乐者为说四谛，多念乱心者为说四念处——如药师不得以一药治众病。'),
    ('一法乃至四法度人', '或说一法度众生',
     '「非汝物莫取」一语度一比丘；或以定慧二法、戒定慧三法、四念处四法度人。'),
    ('信力大故一时说', '复次，诸菩萨摩诃萨信力大故',
     '为度一切众生，佛一时说三十七品——众药和合足疗一切病，如佛无量力但说十力。'),
    ('十法为根本', '是三十七品，十法为根本',
     '信、戒、思惟、精进、念、定、慧、除、喜、舍十法，开出三十七品。'),
    ('名义：念处乃至道', '是诸法，念随顺智慧缘中',
     '念处·正勤·如意足·根·力·觉·道——七个名字各是何义，一气读完。'),
]

# —— 章叁链：三十七品次第（4 目）——
CHAIN3 = [
    ('入道行进：念处→正勤→如意足', '如行者到师所',
     '如行者到师所听法：先用念持法（念处），从法求果精进行（正勤），摄心调柔（如意足），心调柔已生五根。'),
    ('五根五力', '诸法实相，甚深难解',
     '信精进念定慧五根；增长能遮烦恼如大树遮水，转入深法是名为力。'),
    ('七觉分：三分调心', '得力已，分别道法有三分',
     '择法精进喜三法，心没时令起；除定舍三法，心散时摄令定；念觉在二处如守门人。'),
    ('入涅槃城名为道', '得是法安隐具足已',
     '欲入涅槃无为城故行是诸法，是时名为道——三十七品次第到此走完。'),
]

# —— 章肆链：四念处·身念处（11 目）——
CHAIN4 = [
    ('何等是四念处', '答曰：身念处，受、心、法念处',
     '身念处、受念处、心念处、法念处——本卷主体四念处自此逐一分释。'),
    ('四观破四颠倒', '观四法四种：观身不净',
     '凡夫于不净计净、苦计乐、无常计常、无我计我——四念处正为破四颠倒而立，不少不多。'),
    ('云何得四念处·五种不净', '答曰：行者依净戒住',
     '依净戒住、一心精进，观身五种不净：生处、种子、自性、自相、究竟——各配一偈。'),
    ('生处不净', '云何名生处不净',
     '不净物和合名女身，识种入二藏中间，如在屎尿坑中——「是身为臭秽，不从花间生」。'),
    ('种子不净', '是名生处不净。种子不净者',
     '妄想邪忆念风吹淫欲火，识种子在赤白精中住——「不从净白生，但从尿道出」。'),
    ('自性不净', '是名种子不净。自性不净者',
     '薄皮之内不净充满，天衣天食亦为不净——「倾海洗此身，不能令香洁」。'),
    ('自相不净', '是名自性不净。自相不净者',
     '九孔常流不净——「如漏囊盛物」。'),
    ('究竟不净', '是名自相不净。究竟不净者',
     '投火为灰、虫食为屎、在地则腐、在水则膀胀；又香美净水入大海变咸苦——身海喻收五不净。'),
    ('身是众苦生处', '行者思惟：是身虽复不净',
     '不净已可厌，复无常；无常已可厌，复大苦——内苦老病死、外苦刀杖寒热，皆从身出。'),
    ('身亦有乐？', '答曰：四圣谛苦，圣人知实是苦',
     '以止大苦故以小苦为乐——如应死之人得刑罚代命甚大欢喜；新苦为乐、疥病向火，皆非实乐。'),
    ('不自在故无我·身念处结', '如是等种种因缘，知身苦相',
     '身实无我：病风之人不能俯仰、病咽塞者不能语言——不自在故审知无我，是名身念处。'),
]

# —— 章伍链：受念处（6 目）——
CHAIN5 = [
    ('何以贪身：乐受故', '得是身念处观已，复思惟众生',
     '六情六尘和合生六识，识中三种受：苦、乐、不苦不乐——一切众生好乐恶苦，「不知涅槃常乐处」。'),
    ('乐受皆从颠倒生', '行者观是乐受，以实知之',
     '世间乐受皆从颠倒生，无有实者——入海遭风、临阵斗战、豪贵为色欲降身，皆为着乐贪心。'),
    ('乐少故名为苦', '以是故，知乐受能生种种苦',
     '虽佛说三种受有乐受，乐少故名为苦——如一斗蜜投之大河，则失气味。'),
    ('无漏乐是实乐？', '答曰：非是苦也！虽佛说无常',
     '无常即苦为有漏法说；无漏法心不着，虽无常不生忧悲——若无漏乐是苦，佛不别说道谛。'),
    ('下贱乐生着，上妙乐何不生着', '答曰：无漏乐上妙而智慧多',
     '无漏乐智慧多故能离着；有漏乐爱结使多，爱为着本——羊近于虎，得好草美水而不能肥。'),
    ('受念处结', '如是种种因缘，观世间乐受是苦',
     '观乐受是苦、苦受如箭、不苦不乐受无常坏败——三受中不生欲着恚痴，是名受念处。'),
]

# —— 章陆链：心念处（5 目）——
CHAIN6 = [
    ('谁受是乐：心受', '行者思惟：以乐故贪身',
     '以乐故贪身，谁受是乐？——从心受；而心无常生灭一念不住：过去已灭、未来不生、现在疾逝。'),
    ('现在心一念住应受乐？', '答曰：我已说去疾',
     '去疾故不觉受乐——答得很短，重头戏在下一条。'),
    ('诸法无有住时', '复次，诸法无常相故无住时',
     '若心一念住，第二念亦应住，是为常住——如新衣初着日若不故，十岁应常新；与新俱有，微故不觉。'),
    ('云何知有为法无常', '答曰：我先已说，今当更答',
     '属因缘故无常、相常随逐、二种老二种死常随逐——一切有为法皆无常。'),
    ('心无常最易得·心念处结', '于有为法中，心无常最易得',
     '知身无常犹差，以心为常是大惑——心须臾过去如幻事，实相不可得，是名心念处。'),
]

# —— 章柒链：法念处·无我之辩（2 目）——
CHAIN7 = [
    ('心属谁？谁使心？', '行者思惟：是心属谁',
     '观已不见有主：因缘和合故不自在，不自在故无自性，无自性故无我——若无我，谁当使心？'),
    ('神无知的相，云何使心', '若汝以心属神',
     '除心则神无所知，无所知云何使心；若神自能知，何用心为——如火性能烧物，不假于人。'),
]

# —— 章捌链：三种念处·阿毗昙分别（5 目）——
CHAIN8 = [
    ('三种念处总目', '是四念处有三种',
     '性念处、共念处、缘念处——三种分法自此展开，是全卷最「阿毗昙」的一段。'),
    ('性念处', '云何为性念处',
     '观身智慧是身念处……唯取智慧自性，单刀直入。'),
    ('共念处', '云何名共念处',
     '观身为首因缘生道，若有漏若无漏——把前因后果打包成套。'),
    ('缘念处', '云何为缘念处',
     '以所缘境分：十入及法入少分是身念处，六受、六识、想行众及三无为各有所属。'),
    ('阿毗昙分别·四句料简', '是性念处，智慧性故无色',
     '无色不可见无对、有漏无漏、三世摄、相应因……乃至四句料简——如《千难》中广说。'),
]

# —— 章玖链：内外之辩（2 目）——
CHAIN9 = [
    ('别相总相：内外俱观', '行者求是内身，有净、常',
     '内观不得外观，外观不得总观——别相总相了不可得，所观已竟。'),
    ('内苦外苦·四百四病', '二种苦：内苦、外苦',
     '身痛头痛四百四种病为身苦，忧愁瞋怖嫉妒疑为心苦；王者恶贼逼害、风雨寒热雷电为外苦。'),
]

# —— 章拾链：四正勤·四如意足（6 目）——
CHAIN10 = [
    ('性正勤·共正勤', '四正勤有二种',
     '性正勤：为道故四种精进；共正勤：以精进为首因缘生道。'),
    ('断二不善，集二善', '性正勤者，为道故四种精进',
     '已生令断、未生不令生、未生令生、已生令增长——精进法于四念处多故，得名正勤。'),
    ('正勤·正道之名', '答曰：四种精进，心勇发动',
     '心勇发动畏错误故言正勤；行道趣法畏堕邪法故言正道——「正」字何来的答案。'),
    ('如意足：美食得盐', '行四正勤时，心小散故',
     '心小散故以定摄心，名如意足——如美食少盐无味，得盐则味足如意。'),
    ('二足得好马好车', '又如人有二足',
     '慧如二足，定如好马好车，如意所至——智定力等，所愿皆得。'),
    ('四种定：欲精进心思惟', '答曰：彼虽有定，智慧、精进力多',
     '念处正勤中已有定何以不名如意足？——智进力多定力弱故；欲、精进、心、思惟四种为主得定。'),
]

# —— 章拾壹链：五根五力·七觉·八道·声闻分别（8 目）——
CHAIN11 = [
    ('五根五力', '五根者，信道及助道善法',
     '信、精进、念、定、慧五根；增长不为烦恼所坏是名为力——与心常共相应，有则正定，无则邪定。'),
    ('七觉，如先说义', '七觉，如先说义',
     '七觉分义前已说（三分调心），此处问的是阿毗昙法说。'),
    ('七觉阿毗昙分别', '答曰：今当更说，如四念处义',
     '无色不可见无对、无漏有为、三世摄、相应因——如四念处义分别，如《千难》中广说。'),
    ('八圣道分·慧分定分', '八圣道分，如先说',
     '正见如四念处慧根慧力择法觉说；正思惟、正方便、正念、正定各指前文。'),
    ('正语正业正命', '正语、正业、正命，今当说',
     '除四种邪命摄口业是正语；正业亦如是；离五种邪命是正命。'),
    ('五种邪命', '答曰：一者、若行者为利养故',
     '诈现异相、自说功德、占相吉凶、高声现威、称说供养——五种骗吃骗喝的手段。'),
    ('八道三分：戒定慧', '是八正道有三分',
     '正语正业正命为戒分，正念正定正方便为定分，正见正思惟为慧分；戒分是色性，如阿毗昙广说。'),
    ('三十七品配诸地', '是三十七品，初禅地具有',
     '初禅三十七全具；未到地除喜觉、二禅除正行、三四禅三十五、三无色三十二、有顶与欲界二十二——声闻法中分别义至此。'),
]

# —— 章拾贰链：摩诃衍·菩萨四念处（7 目）——
CHAIN12 = [
    ('菩萨身念处：行厕·身车', '答曰：菩萨摩诃萨行四念处',
     '观内身如病如痈、九孔流出是为行厕；骨干肉涂筋缠皮裹——二世因缘成身车，识牛所牵周旋往反。'),
    ('不应惜身命·无作智门', '菩萨自念：我不应惜身命',
     '身相不合不散不来不去不生不灭——无我无我所故空，空故无相，无相故无作，得入无作智门。'),
    ('菩萨身念处结', '菩萨如是观身实相时',
     '离诸染欲着，心常系念在身循身观——如是名为菩萨身念处；外身内外身亦如是。'),
    ('菩萨受念处', '菩萨云何观诸受',
     '诸受无所从来灭无所至——三世求不可得，空无相无作入解脱门；苦乐来时心不受不着。'),
    ('菩萨心念处', '菩萨云何观心念处',
     '心三相生住灭而实无生：不在内外中间、无性无相——心性本净，客烦恼着故名不净；观心不生，不分别垢净而得心清净。'),
    ('菩萨法念处', '菩萨云何观法念处',
     '一切法不在内外中间、三世不可得——如虚空如幻，诸法性净不相污染；一相异相俱不可得，观一切法空无我。'),
    ('正勤如意足亦如是', '四正勤，四如意足，亦如是应分别',
     '四正勤四如意足亦应分别观空无处所——四念处的空观贯通全三十七品。'),
]

# —— 章拾叁链：菩萨五根五力（7 目）——
CHAIN13 = [
    ('信根：旋火轮', '云何为菩萨所行五根',
     '信一切法从因缘生，如旋火轮如梦如幻；信诸法无所有如空拳诳小儿——而信持戒禅定智慧解脱解脱知见。'),
    ('精进根', '精进根者，昼夜常行精进',
     '除五盖摄护五根，深经欲得欲知欲行——亦不恶不善、不爱善法，得等精进直进不转。'),
    ('念根', '念根者，菩萨常一心念',
     '一心念苦集尽道、念诸法不生不灭——不令声闻辟支佛心得入，是为念根。'),
    ('定根', '定根者，菩萨善取定相',
     '善知入定住定出定，于定不着不味——自在游戏诸禅定，不专随禅定行，出入无碍。'),
    ('慧根', '慧根者，菩萨为尽苦',
     '观三界无常为三毒火所烧，转依空无相无作解脱门——于世间无忧，于涅槃无喜，是名慧根。'),
    ('善知众生诸根', '菩萨得是五根，善知众生诸根相',
     '知染欲离欲、瞋恚离瞋、钝根利根、正定邪定不定……一大段「知根」神技。'),
    ('五力：天魔不沮坏', '于知众生根中，得自在方便力',
     '五根增长破烦恼度众生得无生法忍，是名五力；天魔外道不能沮坏，是名为力。'),
]

# —— 章拾肆链：菩萨七觉分·八圣道（8 目）——
CHAIN14 = [
    ('菩萨七觉分空', '七觉分者，菩萨于一切法',
     '不忆不念是念觉分；善不善无记不可得是择法觉分……七觉分以空观重讲一遍。'),
    ('三觉略说之由', '答曰：七觉分中，念、慧、精进',
     '念慧精进定四觉五根五力中已广说，今但说喜、除、舍三觉。'),
    ('喜觉·真喜', '菩萨行喜觉分，观是喜非实',
     '喜从因缘生、可着法，着则坏时生忧——如闇中饥渴食不净物，昼日观知乃觉其非；于实智慧中生喜是为真喜。'),
    ('除觉舍觉·戏论尽舍', '得是真喜，先除身粗',
     '除身粗心粗乃至一切法相；舍无常苦空生灭诸观——有实爱着、虚恚憎，生忧喜处，云何不舍？'),
    ('正思惟：断一切思惟分别', '八圣道分者，正见、正方便',
     '知一切思惟皆是邪思惟，乃至思惟涅槃思惟佛亦如是——过诸思惟分别，是为正思惟。'),
    ('正语·正业', '正语者，菩萨知一切语',
     '语中无语相，知诸语实相是为正语；一切业虚妄无实无作相——下接去业之辩四回合。'),
    ('正命·不见命非命', '正命者，一切资生活命之具',
     '住不戏论智中，不取正命不舍邪命——不见命不见非命，行如是实智慧名正命。'),
    ('收束：过二乘地入菩萨位', '若菩萨摩诃萨能观是三十七品',
     '能观是三十七品，过声闻辟支佛地入菩萨位，渐渐得成一切种智——全卷收束。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)+len(CHAIN8)+len(CHAIN9)+len(CHAIN10)+len(CHAIN11)+len(CHAIN12)+len(CHAIN13)+len(CHAIN14)

# 嵌套辩诤回合：次第之辩、无漏乐之辩、神我之辩、内外之辩、去业之辩（共 13 回合）
ROUND_GROUPS = [
    ('次第之辩', [
        ('问曰：应先说道', '应先说道，何以先说念处？',
         '答：不颠倒——三十七品是初欲入道时名字：念处持法、正勤发功、如意足调心，次第而进。'),
    ], '问曰：何等是四念处'),
    ('无漏乐之辩', [
        ('问曰：若世间乐，颠倒因缘故苦', '无漏乐应是实乐？',
         '答：非是苦——无常即苦为有漏法说；无漏心不着故不名苦，若无漏乐是苦佛不别说道谛。'),
        ('问曰：有二种乐：有漏乐', '下贱乐生着，上妙乐何不生着？',
         '答：无漏乐智慧多故能离着；有漏乐爱结使多，爱为着本——羊近于虎，得好草美水不能肥。'),
    ], '如是种种因缘，观世间乐受是苦'),
    ('神我之辩', [
        ('问曰：应有我！', '应有我使心，如主使将？',
         '答：更有使我者则无穷、则有两神；若无更上者，但心使身即可——要那个我为？'),
        ('问曰：火虽有烧力，非人不用', '心虽有识相，非神不使？',
         '答：诸法有相故有，神无相故无——出入息是身相、苦乐是心相，云何以身心为神相？'),
    ], '是四念处有三种'),
    ('内外之辩', [
        ('问曰：何等为内身？何等为外身', '内外已摄尽，何以复说内外观？',
         '答：内自身外他身——观死尸取相自观亦尔是内外；见端正女人即观不净是外，自知我身亦尔是内。'),
        ('问曰：身念处可得内外', '诸受是外入摄，云何有内受？',
         '答：身受外心受内；五识相应受外、意识相应受内；粗受外细受内——四百四病内外苦分疏。'),
        ('问曰：心是内入摄', '云何言观外心？',
         '答：缘外法故名为外心；意识内心五识外心；摄心入禅内心、散乱心外心。'),
        ('问曰：法念处是外入摄', '云何言观内法？',
         '答：缘内法心数法是内法；缘外法及无为、心不相应行是外法。'),
    ], '四正勤有二种'),
    ('去业之辩', [
        ('问曰：若一切业皆空', '业皆空，何以佛说善恶无记？',
         '答：诸业中尚无有一何况有三——已过处无去业、未至处无去业、现在去时亦无去业。'),
        ('问曰：已过处则应无', '今去处应是有去！',
         '答：今去处亦无去——去业与今去处相与共缘，离一不可得。'),
        ('问曰：若尔者，有何咎', '两个实体有何过错？',
         '答：一时有二去业、二去者；不去者亦不去，更无第三去者。'),
        ('问曰：不去者不去应尔', '去者何以言不去？',
         '答：除去业去者不可得、除去者去业不可得——一切业空是名正业；不造不休常有正业。'),
    ], '正命者，一切资生活命之具'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：三十七品是声闻、辟支佛',   # 难：何以于菩萨道中说声闻法
    '问曰：三十七品，虽无处说独是声闻、辟支',  # 难：以义推之非菩萨道（锚须截在段首24字内）
    '问曰：四念处则能具足得道',       # 难：若广应无量，此则不然
    '问曰：身非但是苦性，亦从身有乐', # 难：无身谁当受乐
    '问曰：若世间乐，颠倒因缘故苦',   # 难：无漏乐应是实乐
    '问曰：有二种乐：有漏乐',         # 难：下贱乐生着上妙乐不生着
    '问曰：过去、未来不应受乐',       # 难：现在心一念住时应受乐
    '问曰：应有我！',                 # 凡夫外道立我：主使将、各各有我心
    '问曰：火虽有烧力，非人不用',     # 护神我说
    '问曰：身念处可得内外',           # 引阿毗昙「诸受外入摄」难内受
    '问曰：心是内入摄',               # 引内入摄难观外心
    '问曰：法念处是外入摄',           # 引外入摄难观内法
    '问曰：先虽说义，非以阿毗昙',     # 难七觉未以阿毗昙法说
    '问曰：若一切业皆空',             # 引佛说善恶无记三业难
    '问曰：已过处则应无',             # 护今去处有去
    '问曰：若尔者，有何咎',           # 护二去业无过
    '问曰：不去者不去应尔',           # 护去者有去
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('或说一法度众生', '或以四法：四念处'),       # 「非汝物莫取」一语度比丘
]
CUES = ()

PREF_LEADS = {}

# 节开篇问（升级为问卡）
QCARD_ANCHORS = [
    '问曰：何等是四念处',         # 章肆开篇
    '问曰：摩诃衍所说三十七品义云何',  # 章拾贰开篇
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
    assert len(TERMS) >= 38, f'注释解析异常: {len(TERMS)}'   # 本卷 notes 实有 38 条（①—㊳），按实际放宽断言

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
                H.append('<div class="caption">—— 大智度论卷第十九 终 ——</div>')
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

# ---------------- 5. 页面模板（文案 ◆ 卷十八已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十九）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 19  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十九</b>（三十七品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>六度已毕（卷十七禅、卷十八般若），本卷释经文<b>「应具足四念处、四正勤、四如意足、五根、五力、七觉分、八圣道分」</b>——三十七道品。前半以声闻法分别义通说（身受心法四念处次第展开），末四章以<b>摩诃衍空观重讲</b>：「正思惟断一切思惟分别」。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：道品地图＋空观重装版</h3>
    <p><b>十法为根本</b>（信戒思惟精进念定慧除喜舍）；三十七品次第是初入道的行进图（念处持法→…→入涅槃城名为道）；三种念处（性·共·缘）与内外之辩是阿毗昙式细读；去业之辩四回合是本卷最锋利的刀。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷偈颂多为不净观诸偈，紫色「偈」段宜慢读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰叁通三乘与次第（20 分钟）→ ② <b>肆身念处</b>五种不净精读（20 分钟）→ ③ 伍陆柒受心法念处与无我之辩（20 分钟）→ ④ 捌玖阿毗昙分别选读（10 分钟）→ ⑤ <b>拾贰至拾肆摩诃衍空观</b>精读（20 分钟）；去业之辩勿跳过。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">学而不取证</div><div class="sub">九地皆学，佛地亦证</div><div class="tap">点击展开</div></div>
    <div class="back">干慧地乃至佛地，九地应学而不取证；如仰射空中箭箭相柱——以般若箭射三解脱门空中，复以方便箭射般若箭，令不堕涅槃地。世间即是涅槃，智慧深入诸法故。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">四念处正对四颠倒</div><div class="sub">不净·苦·无常·无我</div><div class="tap">点击展开</div></div>
    <div class="back">凡夫于不净计净、于苦计乐、于无常计常、于无我计我——四念处正为破此而立，不少不多。身五不净（倾海洗此身不能令香洁）、受一斗蜜投大河、心一念不住、法无我使心。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">一切业空是名正业</div><div class="sub">去业之辩四回合</div><div class="tap">点击展开</div></div>
    <div class="back">已过处、未至处、今去处求去业不可得；去业与今去处相与共缘，离一不可得——二去业二去者亦有过。诸业平等，不造不休，如是智人常有正业。正思惟亦尔：断一切思惟分别。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="菩萨应学一切道，九地学而不取证；摩诃衍品中佛自说四念处乃至八圣道分是摩诃衍；且菩萨法中说世间即是涅槃，智慧深入诸法故——不疾取涅槃，以方便箭射般若箭。"><b>问一</b>三十七品何以在菩萨道中说？</div>
  <div class="qz" data-a="无常即苦为有漏法说；无漏法心不着，虽无常不生忧悲，故不名苦。又无漏乐智慧多故能离着——如羊近于虎，虽得好草美水而不能肥。"><b>问二</b>无漏乐何以不是苦、亦不生着？</div>
  <div class="qz" data-a="去业与今去处相与共缘：除去业则今去处不可得，除去者则去业不可得；若二体并存则一时有二去业二去者。故已过、未至、今去处皆无去业——一切业空是名正业。"><b>问三</b>「今去处」为什么没有「去业」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十</b>　三十七品余义再铺开，随后进入<b>八背舍</b>等禅观法门——不净观九相、八胜处、十遍处的入路；菩萨观空而不废行法，般若与道品的合流将更见筋骨。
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
<div class="credits">生成自 split/19.md 双语对勘版与 split/19.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十八（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d19-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d19-trans')}catch(e){}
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
<title>大智度论 · 卷十九 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十九：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第十九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">三十七品通三乘 — 四念处五种不净 — 无我之辩 — 三种念处 — 摩诃衍空观 — 去业之辩</div>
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
