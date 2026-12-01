#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十八 教学页生成脚本（依 dialogue-theater-page skill）

用法：
    python3 study/build_18.py split/18.md split/18.notes.md study/18.html

数据：
    split/18.md        原文＋白话逐段对照
    split/18.notes.md  ① 术语　释义……（49 条）
输出：
    study/18.html      单文件自包含教学页（一卷一页）

卷十八结构（通读 split/18.md 后手工标注）：
    章壹   释般若波罗蜜·总定义——云何名般若（知诸法实相慧）；何以名波罗蜜
           （因中说果）；菩萨慧眼未净云何得实相（入海喻、暗室二灯喻）；
           云何是诸法实相（非常非无常）＋〈赞般若波罗蜜偈〉四十句
    章贰   般若相义·摩诃与三乘智慧——四大人皆从般若生故称摩诃；智慧三种
           （学·无学·非学非无学）；声闻辟支佛之别（国王游园悟道）；佛道智慧
    章叁   破外道·戒定慧与空观——着我见无罪福；以我心逐禅；观空取空相；
           无想定强灭心；非想处细微有想（尺蠖喻）；外道经听杀盗淫妄对比佛法
    章肆   入佛法三门——蜫勒门（随相门·对治门）、阿毗昙门、空门（生空法空）
    章伍   空门攻防——无常之辩三回合（世间无常何以也是邪见：对治悉檀非第一义）；
           论力梵志五百难与义品偈；摩诃衍空门与邪见五重拣别；田舍人盐喻
    章陆   一相与种种相——双知是名般若；地相之辩四回合（无相破诸相亦自灭）；
           百二法门至一百七十八沙门果
    章柒   实相独名——世俗·外道·声闻皆说实相，何以独名般若波罗蜜（二回合）
    章捌   行者云何得般若——方便说法如梯如船；五度次第；一度多度皆得
           （几度之辩二回合）；无所得二种

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：国王游园悟道、摩诃男问死二事皆嵌于「答曰」段内，
不整段转「缘」声部；田舍人盐喻独立成段、整段标「缘」。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    HERE_DIR = os.path.dirname(os.path.abspath(__file__))
    BASE = os.path.dirname(HERE_DIR)
    SRC = os.path.join(BASE, 'split', '18.md')
    NOTES = os.path.join(BASE, 'split', '18.notes.md')
    OUT = os.path.join(BASE, 'study', '18.html')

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

# ---------------- 2. 语义标注层 ◆ 卷十八（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：释般若波罗蜜（5 目）——
CHAIN1 = [
    ('云何名般若波罗蜜', '答曰：诸菩萨从初发心求一切种智',
     '定义：菩萨从初发心求一切种智，于其中间知诸法实相慧——是名般若波罗蜜。'),
    ('何以名波罗蜜：因中说果', '答曰：佛所得智慧是实波罗蜜',
     '佛所得智慧是实波罗蜜；菩萨行智慧求度彼岸，因中说果亦名波罗蜜——在佛心中变名一切种智。'),
    ('慧眼未净，云何得实相', '答曰：此义后品中当广说',
     '入海喻：始入者与尽源底者深浅虽异，俱名为入——菩萨势弱不能深入，佛则穷尽其底。'),
    ('暗室二灯喻', '如后品中说譬喻',
     '前灯与闇共住而能照物，后灯倍复明了——菩萨智慧虽与烦恼习合而得实相，佛智尽习如后灯。'),
    ('云何是诸法实相', '答曰：众人各各说诸法实相',
     '实相不可破坏、常住不异、无能作者——舍一切观、灭一切言语，不生不灭如涅槃相；下接赞偈。'),
]

# —— 章贰链：摩诃与三乘智慧（9 目）——
CHAIN2 = [
    ('般若何以独称摩诃', '答曰：“摩诃”，秦言大',
     '摩诃言大、般若言慧、波罗蜜言到彼岸——佛、菩萨、辟支佛、声闻四大人皆从般若生，故名大。'),
    ('能与涅槃大果报', '复次，能与众生大果报',
     '般若能与涅槃大果报，无量无尽常不变异；余五度离般若但与世间果报，不得名大。'),
    ('何者是智慧：三种', '答曰：般若波罗蜜摄一切智慧',
     '般若摄一切智慧：声闻、辟支佛、佛智慧——分学、无学、非学非无学三种。'),
    ('三种智细目', '非学非无学智者',
     '干慧地至世第一法为非学非无学；苦法智忍至金刚三昧为学智；尽智无生智为无学智。'),
    ('声闻辟支佛之别', '答曰：道虽一种，而用智有异',
     '道虽一种用智有异：辟支佛无佛世独出智慧不从他闻——国王游园见林毁坏而悟无常，得道飞去。'),
    ('辟支佛二种', '复次，辟支佛有二种',
     '一名独觉，二名因缘觉；因缘觉如上说。'),
    ('小大辟支佛', '独觉辟支迦佛有二种',
     '小辟支佛本是学人满七生自悟，与阿罗汉无异；大辟支佛百劫作功德，九种罗汉中智慧利胜。'),
    ('佛道智慧：愿为根源', '求佛道者，从初发心作愿',
     '从本愿随行，中间所有智慧总相别相一切尽知——三种智慧尽到其边，故言到智慧边。'),
    ('何以但言三乘智慧', '答曰：三乘是实智慧',
     '三乘是实，余皆虚妄，菩萨虽知不专行——牛乳攒则成酥、驴乳攒则成尿；外道语初闻似好，久则不妙。'),
]

# —— 章叁链：破外道（8 目）——
CHAIN3 = [
    ('外道皆着我见', '一切外道皆着我见',
     '实有我应堕二种：坏相如牛皮、不坏相如虚空——常则不受苦乐，何须避祸就福；无常则无罪福。'),
    ('外道禅定智慧云何', '答曰：外道以我心逐禅',
     '以我心逐禅，多爱见慢、不舍一切法，故无实智慧。'),
    ('观空而取空相', '答曰：外道虽观空而取空相',
     '外道虽观空而取空相，知诸法空而不自知我空，爱着观空智慧故。'),
    ('无想定：强令心灭', '答曰：无想定力，强令心灭',
     '无想定强令心灭非实智慧力，于此生涅槃想堕颠倒——如无梦睡时心想不行，悟则还有。'),
    ('非想非非想：细微有想', '答曰：是中有想，细微故不觉',
     '非想处实有细微想；如尺蠖屈安后足进前足，上无所复依——恐惧失我，畏堕无所得中。'),
    ('外道经听杀盗淫妄', '复次，外道经中有听杀',
     '天祠咒杀无罪、急难听盗听邪淫、为师父母听妄语、寒乡听饮酒——外道戒如是。'),
    ('佛法中则不然', '佛法中则不然',
     '慈心等视乃至蚁子不夺命、一针一缕不取、戏笑不得妄语、一切酒一切时不得饮。'),
    ('生灭烦恼之大异', '汝等外道与佛法悬殊',
     '外道法是生诸烦恼处，佛法是灭诸烦恼处——是为大异；下文由「种种异说」转入三门。'),
]

# —— 章肆链：入佛法三门（9 目）——
CHAIN4 = [
    ('佛语种种异说不相违', '诸佛法无量，有若大海',
     '佛法随众生意种种说法，或说有说无、说常说无常——智者入三门观一切佛语皆实不相违背。'),
    ('三门总目', '何等是三门？一者、蜫勒门',
     '一蜫勒门、二阿毗昙门、三空门——本卷义理骨架至此立起。'),
    ('蜫勒门：随相对治', '答曰：蜫勒有三百二十万言',
     '大迦栴延所造，三百二十万言后撰为三十八万四千言——入蜫勒门论议则无穷。'),
    ('随相门·七佛通诫偈', '随相门者，如佛说偈',
     '「诸恶莫作，诸善奉行，自净其意，是诸佛教」——说自净其意则诸心数法已说，同相同缘故。'),
    ('随相门·马星比丘偈', '如佛于四谛中，或说一谛',
     '「诸法从缘生」一偈但说三谛，道谛已在中不相离——如一人犯事，举家受罪。'),
    ('对治门·四倒三毒', '对治门者，如佛但说四颠倒',
     '说病则知药：四倒即四念处义；三毒摄一切结使，对以三分八正道，即摄三十七品。'),
    ('阿毗昙门：一一分别', '云何名阿毗昙门',
     '佛自说诸法义名，弟子集述解义——从世间第一法乃至无余涅槃，一一分别相义。'),
    ('空门·生空', '空门者，生空',
     '《频婆娑罗王迎经》：色生时但空生、灭时但空灭——无吾我无人无神，凡夫逐名求实。'),
    ('空门·法空与六十二见', '法空者，如《佛说大空经》',
     '「是老死」「谁老死」皆邪见；身即神、身异神同为邪见；《梵网经》六十二见——常无常皆邪见，知诸法皆空是为实。'),
]

# —— 章伍链：空门攻防（9 目）——
CHAIN5 = [
    ('论力梵志：五百难', '复次，毗耶离梵志',
     '论力受雇与佛论，夜撰五百难问「一究竟道为众多」；佛指身后摇扇的鹿头比丘——彼已先归佛，梵志惭愧；义品偈破胜负心。'),
    ('摩诃衍空门：性常自空', '如是等处处声闻经中',
     '声闻经中处处说空；摩诃衍空门则一切诸法性常自空，不以智慧方便观故空。'),
    ('观空人与邪见异一', '复次，邪见人多行众恶',
     '邪见人断诸善事；观空人善法尚不欲作，何况作恶。'),
    ('不取空相不戏论', '复次，邪见人，言诸法皆空',
     '邪见人取空相戏论、口说空而爱处生爱；观空人不取相、心不动，如虚空烟火不能染。'),
    ('真空从慈爱因缘生', '复次，邪见人言无所有',
     '邪见「无所有」不从爱因缘出；真空名从爱因缘生——四无量心所缘不实，犹不与真空等。'),
    ('正见邪见：水火甘露', '复次，是见名为邪见',
     '邪见后世入地狱，真空智慧后世得作佛——水火之异、甘露毒药之别。'),
    ('空空三昧', '复次，真空中有空空三昧',
     '真空中有空空三昧，空亦复空；邪见空虽有空而无空空三昧。'),
    ('真空须先修功德·盐喻', '复次，观真空人',
     '真空人先有无量布施持戒禅定然后得真空；邪见但以忆想分别邪心取空——田舍人纯食盐，咸苦伤口。'),
    ('三门总结：不得般若则堕', '若人入此三门',
     '入三门则知佛法义不相违背；不得般若：入阿毗昙堕有、入空门堕无、入蜫勒堕有无。'),
]

# —— 章陆链：一相与种种相（12 目）——
CHAIN6 = [
    ('一相种种相双知', '复次，菩萨摩诃萨行般若',
     '虽知一相亦知种种相，虽知种种相亦知一相——双向洞察，是名般若波罗蜜。'),
    ('观诸法有相', '答曰：菩萨观诸法相',
     '菩萨观诸法有相：因是有，诸法中有心生——一切「有」由此立。'),
    ('无法中心云何生', '答曰：若言无，是事即是',
     '若言「无」，这个「无」的概念本身即是有法——说无即堕有。'),
    ('观一相：无相', '复次，菩萨观一切法一相',
     '一相所谓无相：如牛中无羊相、羊中无牛相——诸法各各无他相，推之一切皆无。'),
    ('观一切法一', '复次，菩萨观一切法一，因是一法',
     '诸法各各有一相，合众一故名为二三——一为实，二三为虚。'),
    ('有因·无因二门', '复次，菩萨观诸法有所因',
     '有所因故有（生灭相故无常）；推因无穷，若无穷则无因——一切法无因故空。'),
    ('一切法有相', '复次，菩萨观一切法有相',
     '地坚重、水冷湿、火热照、风轻动——方位时间罪福缚解，乃至佛相，一切各有相。'),
    ('一切法无相：因缘和合', '复次，菩萨观一切法皆无相',
     '地是色香味触四法和合，不但色名地——不得以四为地，亦不得离四为地。'),
    ('不合不散一相', '复次，菩萨观一切法不合',
     '观一切法不合不散、无色无形、无示无说，一相所谓无相。'),
    ('种种相：百二法门', '云何观种种相',
     '一切法摄入二法门：名色、可见不可见、有漏无漏、有为无为——百二法门如千难品说。'),
    ('二三乃至十九法门', '复次，有二法：忍辱、柔和',
     '二法门（忍辱柔和、世谛第一义谛、有余无余涅槃…）三法门四法门乃至十九离地、一百六十二道、一百七十八沙门果——种种无量异相悉能知之。'),
    ('入自性空·银变金', '菩萨摩诃萨知是诸法已',
     '令诸法入自性空而无所著，过二乘地入菩萨位；以方便力分别诸法种种名字度众生——如工巧人以药力令银变金。'),
]

# —— 章柒链：实相独名（1 目）——
CHAIN7 = [
    ('菩萨舍诸观，直观实相', '诸菩萨从初发心，弘大誓愿',
     '菩萨弘誓大慈求实相：舍净不净、常无常、乐苦、我无我诸观——不着不得，周遍清净，是名般若波罗蜜。'),
]

# —— 章捌链：行者云何得般若（10 目）——
CHAIN8 = [
    ('无相无得，云何能得', '答曰：佛以方便说法',
     '佛以方便说法，如所说行则得——如绝崖险道假梯能上、深水因船得渡。'),
    ('初发心：不独取涅槃', '初发心菩萨，若从佛闻',
     '闻一切法毕竟空，涅槃最安隐——然我欲度脱一切众生，云何独取涅槃？当具足行布施等五度。'),
    ('五度次第功德', '财施因缘故得大富',
     '财施得大富、法施得大慧；持戒生尊贵；忍辱得威德；精进得金刚身；禅是般若依止处——依禅般若自然而生。'),
    ('开善门：檀尸罗忍', '复次，知欲界中多以悭',
     '悭贪闭诸善门，行檀破之；欲令常开故行尸罗；未离欲故行忍辱——三事能开福门。'),
    ('求实相须一心精进', '又知是福德果报无常',
     '福报无常还复堕苦，故求实相——如贯龙王宝珠一心观察；正使肌骨枯朽，终不懈退。'),
    ('因布施得般若', '若人发阿耨多罗三藐三菩提',
     '观布施相不一不异、非常非无常——因布施实相解一切法，是名因布施得般若。'),
    ('因持戒·法忍得般若', '或有持戒不恼众生',
     '取相生着则起诤竞——观罪者不罪者心无憎爱，是为行尸罗得般若；法忍：无打者骂者亦无受者。'),
    ('精进·禅定中生般若', '精进常在一切善法中',
     '精进助成智慧；实相不可以见闻念知能得——依禅定一心观实相，是名禅定中生般若；一谛四谛例，六度或一一行或合行。'),
    ('不行不得：善恶皆毒', '复次，若菩萨不行一切法',
     '诸行皆虚妄：不善法近有过，善法着者久后生忧苦——如美食恶食俱有杂毒，二不应食。'),
    ('无所得二种', '答曰：无所得有二种',
     '一者世间求不如意是无所得；二者实相中受决定相不可得——随世间心说有所得，诸佛心中则无所得。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)+len(CHAIN8)

# 嵌套辩诤回合：无常之辩、空与邪见之辩、地相之辩、实相独名之辩、几度之辩（共 14 回合）
ROUND_GROUPS = [
    ('无常之辩', [
        ('问曰：若言“神常”，应是邪见', '四句常无常，何者邪见？',
         '答：若一切法实皆无常，佛云何说「世间无常是名邪见」——可知非实是无常。'),
        ('问曰：佛处处说观有为法', '佛常说无常，云何堕邪见？',
         '答：佛处处说无常亦处处说不灭——摩诃男问死生何处，佛言如树常东向曲，斫之必东倒。'),
        ('问曰：若无常不实，佛何以说无常', '无常既不实，佛何以说？',
         '答：破常颠倒故说无常，是对治悉檀非第一义——诸法实相非常非无常，空中亦无无常。'),
    ], '复次，毗耶离梵志'),
    ('空与邪见之辩', [
        ('问曰：若一切诸法性，常自空', '真空无所有，岂非邪见？',
         '答：邪见人不言无今世但言无后世，如草木自生自灭——不知观自相皆空，是为异。'),
        ('问曰：邪见有二种', '观空与破果邪见何异？',
         '答：邪见人于诸法断灭令空；摩诃衍人知诸法真空，不破不坏。'),
        ('问曰：是邪见三种', '与第三邪见何异？',
         '答：邪见破诸法令空；观空人知诸法真空不破不坏——申前答，下起五重拣别。'),
    ], '复次，邪见人，言诸法皆空'),
    ('地相之辩', [
        ('问曰：我不以四为地', '地寄四法中住？',
         '答：若从四法生地，地与四法异如子异父母——异则应更有异根异识知；无异根识则无有地。'),
        ('问曰：若上说地相有失', '依阿毗昙：地种坚相？',
         '答：若地但是色先已说失——水中月镜中像有色无坚，坚则身根触知故；风风种不分，地及地种亦不应异。'),
        ('问曰：是四大各各不相离', '地中地多故以地为名？',
         '答：不然——若火中有四大应都是热；不热则不名火，热则舍自性；细不可知与无无异。'),
        ('问曰：不应言无相', '无相即是相？',
         '答：以无相破诸法相，无相亦自灭相——如前火木然诸薪已亦复自然，故修无相无相三昧。'),
    ], '复次，菩萨观一切法不合'),
    ('实相独名之辩', [
        ('问曰：若诸法性真空', '真空何以说种种名字？',
         '答：不说空是可得可着——不可得空无所挂碍，知空还能分别诸法度脱众生，是般若力。'),
        ('问曰：一切世俗经书', '外道声闻亦说实相，何独般若？',
         '答：世俗为安国全家故非实；外道堕邪见心爱着；声闻智慧不具足、不为众生、不求佛法。'),
    ], '诸菩萨从初发心，弘大誓愿'),
    ('几度之辩', [
        ('问曰：要行五波罗蜜', '必五度全修方得般若？',
         '答：波罗蜜二种——相应随行则一度中具五，如四大共合以多者受名；随时别行则一、二度亦得。'),
        ('问曰：若尔者，佛何以说三行', '诸行虚妄，佛何以说三行？',
         '答：行无行故名为圣行——圣行不离三解脱门；梵行天行取众生相，后皆有失。'),
    ], '若无所得、无所行'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：佛一切诸烦恼及习已断',   # 疑难：菩萨慧眼未净云何得实相（声闻立场）
    '问曰：汝言“外道观空”',         # 直驳论主「不舍一切法」之判
    '问曰：外道有无想定',           # 代外道辩护
    '问曰：无想定其失如是',         # 代外道举非想定自救
    '问曰：若言“神常”，应是邪见',   # 为「世间无常非邪见」辩护
    '问曰：佛处处说观有为法',       # 引佛语难「无常堕邪见」
    '问曰：若一切诸法性，常自空',   # 难空与邪见无异
    '问曰：邪见有二种',             # 难观空与破果邪见何异
    '问曰：是邪见三种',             # 难与第三邪见何异
    '问曰：我不以四为地',           # 难者自辩地寄四法中住
    '问曰：若上说地相有失',         # 引阿毗昙地相驳论主
    '问曰：是四大各各不相离',       # 护阿毗昙「地中地多故以地为名」
    '问曰：不应言无相',             # 难「无相即是相」
    '问曰：一切世俗经书',           # 难：外道声闻亦说实相何以独名般若
    '问曰：若尔者，佛何以说三行',   # 引佛语三行难「诸行皆虚妄」
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('复次，毗耶离梵志', '论力汝当知'),           # 论力梵志五百难·鹿头梵志·义品偈
    ('譬如田舍人初不识盐', '咸苦伤口'),           # 田舍人盐喻
]
CUES = ()

PREF_LEADS = {}

# 节开篇问（升级为问卡）
QCARD_ANCHORS = [
    '问曰：何以独称般若波罗蜜',   # 章贰开篇：般若何以独称摩诃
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
                H.append('<div class="caption">—— 大智度论卷第十八 终 ——</div>')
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十八）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 18  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十八</b>（般若波罗蜜）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>六度之目。施戒忍进禅五度已备，本卷起释第六度<b>般若波罗蜜</b>——经文一句<b>「于一切法不着故，应具足般若波罗蜜」</b>。前半立名义（摩诃之称、三乘智慧、诸法实相），后半是空门攻防（无常之辩、空与邪见之辩、地相之辩）与修行入口（五度次第、无所得）。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：三门与盐喻</h3>
    <p>佛语种种异说何以不相违？——<b>蜫勒、阿毗昙、空</b>三门各是一条入路；不得般若则阿毗昙堕有、空门堕无、蜫勒堕有无。「空」与「邪见」的五重拣别（不破不坏、不取空相、从慈爱生、有空空三昧、先修功德）与<b>田舍人盐喻</b>，是全卷最好记的画面。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷问难极多（虚线边的「问·难」多为外道、阿毗昙师立场）。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹总定义与赞偈（15 分钟，偈可诵一遍）→ ② 贰三乘智慧选读（10 分钟）→ ③ 肆三门精读（15 分钟）→ ④ <b>伍空门攻防</b>精读（20 分钟，无常之辩＋盐喻）→ ⑤ 陆柒略读（10 分钟）→ ⑥ 捌五度与无所得（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">因中说果</div><div class="sub">菩萨行亦名波罗蜜</div><div class="tap">点击展开</div></div>
    <div class="back">佛所得智慧是实波罗蜜；菩萨行智慧求度彼岸，因中说果亦名波罗蜜——在佛心中变名一切种智。入海喻：始入与尽源底俱名为入；暗室二灯：前灯与闇共住而能照物，佛如后灯倍复明了。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三门各有堕</div><div class="sub">蜫勒 · 阿毗昙 · 空</div><div class="tap">点击展开</div></div>
    <div class="back">入三门则知佛语不相违背；不得般若：入阿毗昙门则堕有中，入空门则堕无中，入蜫勒门则堕有无中。空与邪见五异：不破不坏、不取空相、从慈爱生、有空空三昧、先修功德——田舍人纯食盐，咸苦伤口。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无所得为得</div><div class="sub">对治悉檀非第一义</div><div class="tap">点击展开</div></div>
    <div class="back">破常颠倒故说无常，是对治悉檀非第一义；诸法实相非常非无常，空中亦无无常。无所得有二种：世间求不如意；实相中受决定相不可得——随世间心说有所得，诸佛心中则无所得。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="入海喻：始入者与尽源底者深浅虽异俱名为入；暗室二灯喻：前灯虽与闇共住而能照物，佛智慧尽诸烦恼习如后灯倍复明了。"><b>问一</b>菩萨慧眼未净，云何能得诸法实相？</div>
  <div class="qz" data-a="破常颠倒故说无常，是对治悉檀非第一义悉檀；诸法实相非常非无常，诸法空中亦无无常——故说「世间无常」亦是邪见。"><b>问二</b>「世间无常」为何也是邪见？佛又为何说无常？</div>
  <div class="qz" data-a="邪见断灭令空、取空相戏论、不从爱因缘出、无空空三昧、不先修功德；观空人知诸法真空不破不坏——如盐当筹量多少和之令美，云何纯食盐。"><b>问三</b>观空人的「空」与邪见的「空」有何不同？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十九</b>　般若波罗蜜名义既立，卷十九转入<b>三十七品</b>（三十七道品）总释——四念处、四正勤、四如意足、五根、五力、七觉分、八圣道：三乘共行之法门，菩萨摩诃萨如何以般若导之。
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
<div class="credits">生成自 split/18.md 双语对勘版与 split/18.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十八（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d18-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d18-trans')}catch(e){}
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
<title>大智度论 · 卷十八 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十八：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第十八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">云何般若波罗蜜 — 摩诃与三乘智 — 破外道 — 三门：蜫勒·阿毗昙·空 — 无常之辩 — 一相种种相 — 无所得</div>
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
