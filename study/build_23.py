#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十三 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_23.py split/23.md split/23.notes.md study/23.html

数据：
    split/23.md        原文＋白话逐段对照
    split/23.notes.md  ① 术语　释义……（50 条）
输出：
    study/23.html      单文件自包含教学页（一卷一页）

卷二十三结构（通读 split/23.md 后手工标注）：
    章壹   十想总纲·无常想——【经】十想；智念想三名义之别；无常想
           定义；国王宝女喻（少分知无常与禽兽无异）；具足无常想
           （一念生住灭不可得，无常亦不可得）；遮常见故说非实有；
           有余无余二种无常相；无常想即圣道别名
    章贰   苦想——无常故苦；爱著者苦无所著无苦；身苦心苦（二箭
           双射）；道虽无常不名苦（佛涅槃时三人三态）；涂疮喻；
           河水着毒喻
    章叁   无我想——苦即无我；我相不可得；出入息等皆识相非我相；
           无心定如人出行家非无主；我常无常二俱破；观门分别故三异
    章肆   食厌想——观食从不净因缘生；一钵饭汗多；贪着堕地狱；
           婆罗门白髓饼故事；见道三想·修道四想·无学三想
    章伍   世间不可乐想·死想·断离尽想——众生八苦之患；土地恶；
           总观别观；断离尽缘涅槃相（伐大树不可以一下断）；
           有余无余二涅槃配三想
    章陆   十一智——法比他心世·苦集灭道·尽无生如实十一智逐一定义；
           所缘、相摄、根相应、三三昧相应、十想相应、行相；
           无漏心中次第修智；世智假智（栋梁名屋）；如实智唯佛有
           （十方诸水入大海但名大海）
    章柒   三三昧——三摩提秦言正心行处（蛇入竹筒则直）；觉观是
           三昧贼；粗心相名觉细心相名观；三种粗觉善觉细觉；
           三法三地；上妙者三昧乃至首楞严
    章捌   三根——未知欲知根·知根·知已根（九根和合三道转名）；
           利解了了自在相名根；如入胎二根喻；菩萨位：无生法忍→
           受记→金刚三昧→阿耨多罗三藐三菩提

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；本卷【经】/【论】标记出现
四次（十想、十一智、三三昧、三根），分隔条与经文卡由模板机制自动处理；
重复标记用 find_from「自某块起向后」查找。多行偈颂仍按偈声部渲染。
标注取舍（宁保守）：国王宝女喻、舍利弗病苦等嵌在问段之内不另标「缘」；
佛涅槃时三态一段义理叙事参半，保持「论」声部；白髓饼为全卷独立故事
标「缘」。问难判定见 NANnan 注。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '23'
SRC   = os.path.join(BASE, 'split', '23.md')
NOTES = os.path.join(BASE, 'split', '23.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '23.html')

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

# ---------------- 2. 语义标注层 ◆ 卷二十三（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：十想总纲·无常想（9 目）——
CHAIN1 = [
    ('无常想：新新生灭', '观一切有为法无常',
     '与智慧相应的无常观即是「想」：新新生灭、属因缘、不增积；生无来处、灭无去处。'),
    ('圣者亦尽：风中灯喻', '如是舍利弗、目犍连',
     '舍利弗目犍连、转轮圣王、诸天圣德皆尽——世间转坏如风中灯、险岸树、漏器盛水。'),
    ('少分知无常与禽兽无异', '答曰：如是见无常',
     '见无常反生贪着，是知无常少分、不具足——与禽兽见无常无异；故佛言当具足修。'),
    ('具足：生住灭不可得', '答曰：观有为法念念生',
     '观有为法如风吹尘、如火焰随灭——因无常入空门，一念中生住灭相不可得，无常亦不可得。'),
    ('遮常见故说，非实有无常', '答曰：凡夫人生邪见故',
     '为灭常见故说无常，不为无常是实故说——外道但以形离五欲，佛说观无常正相故解脱。'),
    ('有余无余二种无常相', '复有二种观无常相',
     '人物灭尽唯有名在是有余、名亦灭是无余；亦有身死尽灭与新新生灭二种分判。'),
    ('持戒多闻定头陀孰重', '复次，有言：持戒为重',
     '或贵戒、或贵闻、或贵定、或贵头陀——各以所行为贵不复勤求涅槃；观诸法无常是为真涅槃道。'),
    ('无常想即圣道别名', '复次，无常想，即是圣道别名',
     '佛种种异名说道：四念处、四谛、无常想——善修无常想能断三界爱使，即名为道。'),
    ('有漏无漏·九地十一地', '是无常想，或有漏、或无漏',
     '正得无常是无漏、初学是有漏；摩诃衍中菩萨教化众生故亦有漏亦无漏——无漏九地、有漏十一地。'),
]

# —— 章贰链：苦想（10 目）——
CHAIN2 = [
    ('苦想：无常故苦', '“苦想”者，行者作是念',
     '一切有为法无常故苦——由无常想次第生苦想。'),
    ('爱著者苦，无所著无苦', '答曰：诸法虽无常',
     '诸法虽无常，爱著者生苦、无所著者无苦——圣人无为无漏法不着故非苦。'),
    ('身苦心苦：二箭双射', '答曰：有二种苦',
     '圣人智慧力故无复忧愁嫉妒等心苦；先业四大之身犹有老病饥渴身苦——如了知负债偿之不以为苦。'),
    ('凡夫内三毒外寒热', '答曰：凡夫人受苦时',
     '凡夫受苦时心生愁恼为瞋使所使——内受三毒苦、外受寒热鞭杖，如人内热盛外热亦盛。'),
    ('五识相应苦名身苦', '复次，五识相应苦',
     '五识相应苦及杖楚寒热名身苦，余残名心苦——圣人末后身所受亦微少。'),
    ('道虽无常非苦', '答曰：无常即是苦，为五受众',
     '无常即是苦为五受众故说；道能灭苦、不生诸着、与空无我智和合——但是无常而非苦。'),
    ('佛涅槃时三人三态', '佛取涅槃时，阿难等',
     '未离欲人涕泣忧愁、阿那含惊愕、阿罗汉其心不变但言世间眼灭疾——道虽无常非苦因缘。'),
    ('灭五受众名乐：涂疮喻', '若五受众中实有乐',
     '随其所嗜乐心生乐、无定也——乐若实定不待心着，如火实热不待着而热；以乐无定故名苦。'),
    ('颠倒乐如河水着毒', '复次，世间颠倒乐',
     '世间颠倒乐能得今世后世无量苦果报——如大河水中着少毒不能令水异；天人堕地狱忆乐无益。'),
    ('苦想摄缘如无常想', '是苦想摄、缘，如无常想',
     '苦想所摄所缘如无常想——种种分别苦，名为苦想。'),
]

# —— 章叁链：无我想（8 目）——
CHAIN3 = [
    ('苦即无我：无自在故', '“无我想”者，苦则是无我',
     '五受众中尽皆是苦相、无有自在——若有我自在者，不应令身有苦。'),
    ('我相不可得：如烟知火', '复次，我相不可得故无我',
     '一切法有相故则知有：见烟觉热知有火——此我无相故，知无我。'),
    ('出入息等皆识相', '答曰：是诸相皆是识相',
     '出入息、视眴、寿命心、苦乐爱憎皆是识相——若我常遍，死人也应有出入息！'),
    ('无心定：家非无主', '答曰：无心定等',
     '无心定识暂无不久必还生，识不舍身——如人出行，不得言其家无主。'),
    ('我常无常二俱破', '复次，若有我者，我有二种',
     '我若是常则无后身、亦无解脱；若无常则随身灭、亦无罪福——常断二边俱不得。'),
    ('舍我我所即涅槃', '如是，我及知者、不知者',
     '不得我相故知一切法无我——无我亦无我所心，我我所离故无缚，无缚则是涅槃。'),
    ('观门分别故有三异', '答曰：是一事，所谓受有漏法',
     '无常苦无我是一事（受有漏法），观门分别故三异——无常不入三界、苦知其过、无我舍世间。'),
    ('三想别：厌·怖·出拔', '复次，无常生厌心',
     '无常生厌、苦生畏怖、无我出拔令解脱——无常断爱、苦断我慢、无我断邪见。'),
]

# —— 章肆链：食厌想（7 目）——
CHAIN4 = [
    # 该段首术语角标⑮紧贴第 4 字后，锚点只能截 4 字（已尽规则上限）
    ('食从不净因缘生', '“食厌想',
     '观食从不净因缘生：肉从精血生为脓虫住处、酥酪血变所成与烂脓无异——入口与唾和合其状如吐。'),
    ('一钵饭汗多：用功甚重', '复次，思惟此食',
     '垦植耘除舂磨炊煮用功甚重——一钵之饭作夫流汗集合，食少汗多；宿昔之间变为屎尿。'),
    ('贪着当堕地狱啖铁丸', '行者自思：“如此弊食',
     '贪着弊食当堕地狱啖烧铁丸、出作畜生偿其宿债——观食生厌，因食厌故于五欲中皆厌。'),
    ('离食欲则五欲皆舍', '行者亦如是，着是饮食',
     '着饮食欢喜乐啖不观不净，后受苦报悔将何及——断五欲则五下分结亦断。'),
    ('见道三想·修道四想', '答曰：佛法有二种道',
     '见道用三想破邪见得圣果犹未离欲；为离欲故次说食厌等四想——初三想示见谛道、中四想示修道、后三想示无学道。'),
    ('为度欲故说四想', '初习身念处中',
     '初习身念处虽有食厌想功用少故不说——今为须陀洹斯陀含度欲故，无我想次第说。'),
    ('收束：是名食厌想', '如是等种种因缘恶罪',
     '观食种种因缘恶罪不复乐着——是名食厌想。'),
]

# —— 章伍链：不可乐·死·断离尽（10 目）——
CHAIN5 = [
    ('不可乐想：八苦之患', '“一切世间不可乐想”者',
     '念世间乐事生乐想、念众恶罪事生厌想——恶事有二：众生、土地；众生有八苦之患。'),
    ('众生之罪：三毒面面观', '众生之罪，淫欲多故',
     '淫欲多不别好丑与禽兽无异、瞋恚多不畏恶道、愚痴多如构角求乳、悭贪憍慢邪见各有一病。'),
    ('善好者少，弊恶者多', '复次，世间众生，善好者少',
     '善行者贫贱、富贵者不善、布施者无财、富者悭惜——见默然谓憍高、见质直共欺诳：世间无一可乐。'),
    ('土地恶：众苦随之', '土地恶者，一切土地',
     '一切土地多衰无吉：寒热饥渴、疾病恶疫、老病死畏无处不有——身所去处众苦随之。'),
    ('上二界退堕：极高处堕', '众生、土地有如是恶',
     '欲界恶事如是；上二界死时退时大生懊恼甚于下界——譬如极高处堕，摧碎烂坏。'),
    ('总观别观·法观众生观', '答曰：有二种观',
     '前三想总观呵一切法，此想别观众生罪恶——前无漏道此有漏道，前见谛道今思惟道。'),
    ('死想不净想指前文', '“死想”者，如死念中说',
     '死想如念死中说、不净想如身念处中说——本卷略指前文不广释。'),
    ('断离尽：缘涅槃相', '“断想”、“离想',
     '断诸结使名断想、离结使名离想、尽结使名尽想——三想皆缘涅槃相。'),
    ('伐大树不可以一下断', '答曰：如前一法三种说',
     '一如无常即苦苦即无我，世间罪恶深重故三种呵——如伐大树不可以一下断；涅槃微妙故种种赞。'),
    ('有余无余配三想', '复次，断三毒故名为“断”',
     '断三毒名断、离爱名离、灭苦不生名尽——断想有余涅槃、尽想无余涅槃、离想二涅槃方便门。'),
]

# —— 章陆链：十一智（16 目）——
CHAIN6 = [
    ('法智比智他心智世智', '“法智”者，欲界系法中',
     '法智缘欲界系法及其因灭道；比智于色无色界亦如是；他心智知现在他心；世智是有漏智。'),
    ('苦集灭道四智', '“苦智”者，五受众',
     '观五受众无常苦空无我得苦智；观因集生缘得集智；观灭止妙出得灭智；观道正行达得道智。'),
    ('尽智无生智如实智', '“尽智”者，我见苦已',
     '尽智：见苦已断集已证灭已修道已；无生智：不复更见断证修；如实智：总相别相如实正知。'),
    ('各智所缘', '是法智缘欲界系法',
     '世智缘一切法、苦集智缘五受众、灭智缘尽、道智缘无漏五众、尽无生智俱缘四谛。'),
    ('一有漏八无漏一分别', '十智，一有漏，八无漏',
     '前十智中世智有漏、八智无漏、他心智当分别——缘有漏心是有漏，缘无漏心是无漏。'),
    ('九智八根相应', '九智，八根相应',
     '九智与八根相应（除慧忧苦根）；世智十根相应除慧根。'),
    ('三三昧相应', '法智、比智、苦智，空三昧',
     '法比苦三智与空三昧相应；法比灭尽无生五智与无相三昧相应；八智与无作三昧相应。'),
    ('十想相应', '法智、比智、世智、苦智',
     '六智与无常苦无我想相应；世智与中四想相应；五智与后三想相应。'),
    ('行相：十六·四·十四', '法智、比智：十六相',
     '法比智十六相、他心智四相、四谛智各四相、尽无生智十四相除空无我相。'),
    ('无漏心中次第修智', '初入无漏心，成就一世智',
     '初入无漏心成就世智，第二心增苦法智、第四增比智……第十六心未来修六智——次第井然。'),
    ('如实智：后品广说', '“如实智”分别相',
     '如实智分别相此般若后品广说——先按下不表。'),
    ('异解：法智比知三世', '复次，有人言：“法智',
     '有人言：法智知欲界五众及十二因缘流转，比智譬如见现在火热能烧、比知过去未来火亦如是。'),
    ('世智假智：栋梁名屋', '“世智”者，名为假智',
     '答前问：知他心心数法，何以但名知他心？——心是主故，说心则心数法已摄。承此说世智假智：圣人于实法中知、凡夫但假名中知——如栋梁椽壁名为屋。'),
    ('深义：苦智知苦不生', '复次，“苦智”名知苦相',
     '苦智知苦相实不生、集智知法离无和合、灭智知法常寂灭、道智知法常清净——更深一层的智义。'),
    ('如实智唯佛有', '“如实智”者，十种智所不能知',
     '十智各各相各各缘各各有观法；如实智中无相无缘灭诸观法——十智中有法眼慧眼，如实智唯佛眼。'),
    ('十水入海：失本名字', '十智，阿罗汉、辟支佛',
     '十智三乘共有、如实智唯佛有不诳法——十智入如实智失本名字，如十方诸水入大海但名大海。'),
]

# —— 章柒链：三三昧（7 目）——
CHAIN7 = [
    ('三摩提：蛇入竹筒则直', '一切禅定摄心',
     '一切禅定摄心皆名三摩提，秦言正心行处——心从无始来常曲不端，得此则端直，如蛇入竹筒。'),
    ('觉观是三昧贼', '答曰：是觉观娆乱三昧',
     '三昧相应心数法二十，独说觉观——以其娆乱三昧：虽善而是三昧贼，难可舍离。'),
    ('觉观生三昧亦坏三昧', '有人言：心有觉观者无三昧',
     '觉观力小微时可得三昧但不牢固——如风能生雨亦能坏雨；三种善觉观生初禅，觉观过甚心散还失。'),
    ('粗心相名觉，细心相名观', '答曰：粗心相名“觉”',
     '粗心相名觉、细心相名观；初缘中心发相名觉、后分别筹量好丑名观。'),
    ('三种粗觉·善觉·细觉', '有三种粗觉：欲觉，瞋觉',
     '欲瞋恼三粗觉妨三昧、出要无瞋无恼三善觉开三昧门、亲里国土不死三细觉——觉观过多还失三昧。'),
    ('三法三地广分别', '无觉无观法者，离觉观法',
     '有觉有观法摄欲界未到地初禅、无觉有观法摄禅中间、无觉无观法摄色心不相应行及无为——三地亦尔。'),
    ('上妙者三昧：乃至首楞严', '于中上妙者是三昧',
     '从空等三三昧乃至金刚三昧、首楞严三昧、三昧王三昧——略说三三昧义竟。'),
]

# —— 章捌链：三根（7 目）——
CHAIN8 = [
    ('九根和合：三道转名', '“未知欲知根”者，无漏九根',
     '信等五根加喜乐舍意九根和合——见谛道名未知欲知根、思惟道转名知根、无学道名知已根。'),
    ('利解了了自在相名根', '答曰：利解了了自在相',
     '利解了了自在相是名为根——余十九根根相不具足故不取；三根利能直入涅槃。'),
    ('十想助道求涅槃', '答曰：十想皆是助道',
     '十想皆是助道求涅槃法故应具足；信等五根虽善不尽求涅槃——不断善根者成就五根。'),
    ('五根清净三根已摄', '复次，若五根清净变为无漏',
     '五根清净变无漏则三根中已摄；三根必有意根、三受必有一受——故但说三根。'),
    ('摄属与所缘：六地九地', '是三根，受众、行众、识众摄',
     '三根属受行识三众；未知欲知根在六地、知根知已根在九地——缘四谛，六想相应。'),
    ('如入胎二根：五根成能知', '复次，未知欲知根名诸法实相',
     '如人初入胎唯身命二根如段肉，五根成就能知五尘——菩萨初发心未具五根不能知实相，五根成则能知。'),
    ('菩萨位：无生忍·金刚三昧', '依是根入菩萨位',
     '依根入菩萨位乃至未得无生法忍是未知欲知根；得忍受记乃至十地道场金刚三昧是知根；断烦恼习得菩提是知已根。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)+len(CHAIN8)

# 嵌套辩诤回合：智想之别、无常想之辩、苦想之辩、无我想之辩、食厌不可乐之辩、
# 十一智之辩、三三昧之辩、三根之辩
ROUND_GROUPS = [
    ('智想之别', [
        ('问曰：是一切行法', '同一行法，何以名智名念名想？',
         '答：初习名念（为不失故）、转相转心名想、决定知无所疑名智——三个名字是三个深浅。'),
    ], '观一切有为法无常'),
    ('无常想之辩', [
        ('问曰：菩萨何以故行是无常想', '菩萨何以行无常想？',
         '答：众生着常颠倒受众苦——无常想能教化众生莫着常颠倒；苦谛为初、无常行又为其初。'),
        ('问曰：有人见无常事至', '知无常反更坚着，何以破结使？',
         '答：如是见无常是少分不具足，与禽兽无异——当具足修（国王宝女为十头罗刹所渡之喻）。'),
        ('问曰：何等是', '何等是具足无常想？',
         '答：观有为法如风吹尘火焰随灭——因无常入空门，一念生住灭相不可得，无常亦不可得。'),
        ('问曰：若无无常', '无常亦不可得，佛何以苦谛中说？',
         '答：为灭凡夫常见故说，不为无常是实故说——外道形离五欲，佛说观无常正相故解脱。'),
    ], '复有二种观无常相'),
    ('苦想之辩', [
        ('问曰：若有为法无常故苦者', '圣人无漏有为法亦应当苦？',
         '答：诸法虽无常，爱著者生苦、无所著者无苦。'),
        ('问曰：有诸圣人虽无所著', '舍利弗等圣人亦有病苦，云何无苦？',
         '答：二种苦——圣人心苦已尽，身苦犹有而薄；如了知负债偿之不以为苦。'),
        ('问曰：苦受是心心数法', '苦受在心不在身，云何但受身苦？',
         '答：凡夫受苦为瞋使所使内受三毒苦——如二箭双射；贤圣但有身苦更无余苦。'),
        ('问曰：若“无常即是苦”者', '道亦是苦，云何以苦离苦？',
         '答：道能灭苦、不生诸着、与空无我智和合——但是无常而非苦；阿罗汉偈「待时至而去」。'),
        ('问曰：是五受众为一切皆苦', '五受众一切皆苦？佛何说三种受？',
         '答：五受众一切皆苦——凡夫以五欲为乐如人涂疮大痛息故以为乐；三种受为世间故说。'),
    ], '是苦想摄、缘'),
    ('无我想之辩', [
        ('问曰：有出入气', '出入息视眴寿命是我相，云何无我？',
         '答：是诸相皆是识相——若我常遍，死人也应有视眴出入息！'),
        ('问曰：若入无心定中', '无心定中息亦出入，何以皆识相？',
         '答：识暂无不久必还生、识不舍身——如人出行，不得言其家无主。'),
        ('问曰：是无常、苦、无我', '三想是一事还是三事？',
         '答：是一事（受有漏法），观门分别故三种异——无常不入三界、苦知过患、无我舍世间。'),
    ], '“食厌想'),
    ('食厌不可乐之辩', [
        ('问曰：无常、苦、无我想', '有漏四想次第应在前，何以后说？',
         '答：见道用三想破邪见犹未离欲——为离欲故次说食厌等四想；初三想见谛道、中四想修道、后三想无学道。'),
        ('问曰：无常想、苦想、无我想', '不可乐想与前三想有何等异？',
         '答：总观与别观——前呵一切法，此观众生罪恶不同；前无漏道此有漏道。'),
        ('问曰：若尔者', '一想便足，何以说三（断离尽）？',
         '答：世间罪恶深重故三种呵——如伐大树不可以一下断；涅槃微妙故种种赞。'),
    ], '是三想有漏、无漏故'),
    ('十一智之辩', [
        ('问曰：若知他心心数法', '知心心数法，何以但名知他心？',
         '答：心是主故但名知他心——说心则心数法已摄。'),
        ('问曰：五受众亦无常', '何以但说苦智，不说无常空无我智？',
         '答：为苦谛故说苦智、集谛故说集智——四谛各各立名。'),
        ('问曰：五受众有种种恶', '何以但说苦谛，不说无常谛空无我谛？',
         '答：众生多着乐畏苦故，佛呵世间一切皆是苦欲令舍离——无常空无我中众生不大畏。'),
    ], '复次，佛说法中五受众有异名'),
    ('三三昧之辩', [
        ('问曰：三昧相应心数法', '心数法二十，何以但说觉观？',
         '答：觉观娆乱三昧故说——虽善而是三昧贼，难可舍离。'),
        ('问曰：觉、观有何差别', '觉与观有何差别？',
         '答：粗心相名觉、细心相名观——初缘中心发相名觉，后分别筹量好丑名观。'),
        ('问曰：经说三种法', '经说三法三地，何以但说三三昧？',
         '答：妙而可用者取——于中上妙者是三昧，乃至首楞严三昧王三昧。'),
    ], '有觉有观法者，欲界'),
    ('三根之辩', [
        ('问曰：何以故于二十二根', '二十二根中何以但取三根？',
         '答：利解了了自在相是名为根——余十九根根相不具足；三根利能直入涅槃。'),
        ('问曰：十想亦有漏、亦无漏', '十想亦有漏无漏，何以说应具足？',
         '答：十想皆是助道求涅槃法——信等五根虽善，不尽求涅槃。'),
    ], '是三根，受众、行众、识众摄'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：有人见无常事至',       # 难：知无常反生结使，何破之有
    '问曰：若无无常',             # 难：无常不可得，佛何以苦谛中说
    '问曰：若有为法无常故苦者',   # 难：圣人无漏法亦应苦——攻苦想立义
    '问曰：若“无常即是苦”者',     # 难：以苦离苦自相矛盾
    '问曰：是五受众为一切皆苦',   # 难：与佛说三种受相违
    '问曰：有出入气',             # 我论者难：出入息等我相宛然
    '问曰：若入无心定中',         # 我论者再难：无心定中息寿犹存
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('譬如一婆罗门修净洁法', '弃舍缘事驰还本国'),        # 婆罗门白髓饼
]
CUES = ()

PREF_LEADS = {}

QCARD_ANCHORS = []

# ---------------- 3. 定位（与模板一致，另加 find_from 处理重复标记） ----------------
def find(blocks, anchor):
    for i, b in enumerate(blocks):
        o = b['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit('锚点未找到: ' + anchor)

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找"""
    for i in range(start, len(blocks)):
        if blocks[i]['orig'].strip() == anchor:
            return i
    raise SystemExit('锚点未找到(自后查找): ' + anchor)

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
    kind = ' nan' if is_nan else ''
    vtag = '问难' if is_nan else VOICE[voice]
    chain_attr, rail = '', ''
    if chain_no:
        chain_attr = f' id="ch-{chain_no}"'
        rail = (f'<span class="rail" title="单元 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论初品中十想')            # 卷首标题
    i_zhi    = find(blocks, '大智度初品中十一智')            # 十一智小节标题
    i_fa     = find(blocks, '【经】')                        # 壹章起：十想【经】
    i_ku     = find(blocks, '“苦想”者，行者作是念')          # 贰章起：苦想
    i_wu     = find(blocks, '“无我想”者，苦则是无我')        # 叁章起：无我想
    i_shi    = find(blocks, '“食厌想')                       # 肆章起：食厌想
    i_buk    = find(blocks, '“一切世间不可乐想”者')          # 伍章起：不可乐想
    i_j2     = find_from(blocks, '【经】', i_zhi + 1)        # 十一智【经】
    i_s3     = find_from(blocks, '【经】', i_j2 + 1)         # 三三昧章起
    i_s4     = find_from(blocks, '【经】', i_s3 + 1)         # 三根章起
    i_volend = find(blocks, '大智度论卷第二十三')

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

    caption_set = {i_title, i_zhi}

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'      # 偈颂仍按偈声部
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
            if (i in caption_set or o.startswith('龙树菩萨造')
                    or o.startswith('圣者龙树造') or o.startswith('后秦龟兹国')):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第二十三 终 ——</div>')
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

    # —— 壹 十想总纲·无常想 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>十想总纲 · 无常想</h2>
    <span class="meta">九目 + 五回合 · 约{chars(i_fa, i_ku)}千字</span></div>
    <p class="lead">【经】十想一句，【论】先辨<b>智·念·想</b>三名义（初习名念、转心名想、决定知名智），再入<b>无常想</b>：国王宝女喻示「少分知无常与禽兽无异」，具足无常想则观一念中生住灭相不可得——<b>因无常入空门，无常亦不可得</b>。无常想即圣道别名。</p>''')
    emit_range(i_title, i_ku - 1)
    H.append('</section>')

    # —— 贰 苦想 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>苦想 · 身苦心苦</h2>
    <span class="meta">十目 + 五回合 · 约{chars(i_ku, i_wu)}千字</span></div>
    <p class="lead">无常故苦。舍利弗等圣人也有病苦，何以说无苦？——<b>二种苦</b>：心苦已尽、身苦犹有而薄，如二箭双射唯中一箭。道虽无常不名苦（佛涅槃时阿罗汉「其心不变」）；世间乐如<b>涂疮之乐、河水着毒</b>。</p>''')
    emit_range(i_ku, i_wu - 1)
    H.append('</section>')

    # —— 叁 无我想 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>无我想 · 我相不可得</h2>
    <span class="meta">八目 + 三回合 · 约{chars(i_wu, i_shi)}千字</span></div>
    <p class="lead">苦即无我：五受众中无自在故。他宗举<b>出入息、视眴、寿命心</b>为我相，论主答：皆是<b>识相非我相</b>——若我常遍，死人也应有出入息！我常无常二俱破；<b>我我所离故无缚，无缚则是涅槃</b>。末以观门分别收束：一事三名。</p>''')
    emit_range(i_wu, i_shi - 1)
    H.append('</section>')

    # —— 肆 食厌想 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>食厌想 · 视食如秽</h2>
    <span class="meta">七目 + 一回合 · 约{chars(i_shi, i_buk)}千字</span></div>
    <p class="lead">观食从不净因缘生：一钵之饭<b>食少汗多</b>，宿昔变为屎尿。全卷独立故事压阵：<b>婆罗门白髓饼</b>——脓水和饼日日饱食，真相一出两拳打头驰还本国。见道三想、修道四想、无学三想——十想分属三道。</p>''')
    emit_range(i_shi, i_buk - 1)
    H.append('</section>')

    # —— 伍 不可乐·死·断离尽 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>世间不可乐想 · 断离尽想</h2>
    <span class="meta">十目 + 三回合 · 约{chars(i_buk, i_zhi)}千字</span></div>
    <p class="lead">不可乐想别观众生与土地：众生<b>八苦之患</b>、善好者少弊恶者多；土地寒热饥渴疾病无处不有。死想、不净想指前文。断、离、尽三想皆缘涅槃相——<b>如伐大树，不可以一下断</b>；断想有余涅槃、尽想无余涅槃、离想二涅槃方便门。</p>''')
    emit_range(i_buk, i_zhi - 1)
    H.append('</section>')

    # —— 陆 十一智 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>十一智 · 三乘与佛智</h2>
    <span class="meta">十六目 + 三回合 · 约{chars(i_zhi, i_s3)}千字</span></div>
    <p class="lead">【经】十一智一名，【论】先逐一定义（法、比、他心、世、苦、集、灭、道、尽、无生、如实），再以所缘、相摄、根相应、三昧相应、行相织成名相网。眼目在末：<b>十智三乘共有，如实智唯佛独有</b>——十智入如实智失本名字，如十方诸水入大海但名大海。</p>''')
    emit_range(i_zhi, i_s3 - 1)
    H.append('</section>')

    # —— 柒 三三昧 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>三三昧 · 觉观之有无</h2>
    <span class="meta">七目 + 三回合 · 约{chars(i_s3, i_s4)}千字</span></div>
    <p class="lead">一切禅定摄心皆名三摩提，秦言正心行处——<b>如蛇常曲，入竹筒中则直</b>。三三昧以觉观有无分判：有觉有观、无觉有观、无觉无观。觉观虽善而是<b>三昧贼</b>：能生三昧亦能坏三昧，如风能生雨亦能坏雨。</p>''')
    emit_range(i_s3, i_s4 - 1)
    H.append('</section>')

    # —— 捌 三根 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>三根 · 三个无漏阶位</h2>
    <span class="meta">七目 + 二回合 · 约{chars(i_s4, i_volend + 1)}千字</span></div>
    <p class="lead">二十二根中独取三根：<b>利解了了自在相</b>是名为根。未知欲知根（见谛道）→知根（修道）→知已根（无学道）。菩萨位配属：<b>得无生法忍受记是知根之始，坐道场得金刚三昧、证阿耨多罗三藐三菩提是知已根之成</b>。</p>''')
    emit_range(i_s4, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 十想总纲·无常想', CHAIN1), ('sec-2', '贰 苦想·身苦心苦', CHAIN2),
                             ('sec-3', '叁 无我想·我相不可得', CHAIN3), ('sec-4', '肆 食厌想', CHAIN4),
                             ('sec-5', '伍 不可乐·断离尽想', CHAIN5), ('sec-6', '陆 十一智', CHAIN6),
                             ('sec-7', '柒 三三昧·觉观', CHAIN7), ('sec-8', '捌 三根', CHAIN8)]:
        sec_links += f'<a class="ol-sec" href="#{sid}">{stitle}</a>'
        if chs:
            sec_links += chain_links(chs, off)
            off += len(chs)
    sec_links += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    H.append(FOOT_HTML.replace('OL_SECS', sec_links))
    html_out = ''.join(H)
    open(OUT_PATH, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT_PATH}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

# ---------------- 5. 页面模板（文案 ◆ 卷二十三已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十三）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 23  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十三</b>（十想）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷二十一说过「九相如缚贼，十想如斩杀」——本卷正是<b>十想释论</b>：无常、苦、无我（见谛道三想）、食不净、一切世间不可乐（修道想）、死、不净、断、离、尽（无学三想）。后半卷连排三个阿毗昙式名相品：<b>十一智、三三昧、三根</b>。下一卷释十力。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：一串连环钥匙</h3>
    <p>无常→苦→无我是<b>同一件事的三种观门</b>（无常不入三界、苦知其过、无我舍世间）。食厌想有全卷唯一的叙事（白髓饼）。十一智的收束极美：<b>十智入如实智失本名字，如十方诸水入大海</b>。三三昧蛇入竹筒喻、三根配菩萨位，为卷二十四「十力」铺路。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替四次（十想、十一智、三三昧、三根），短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰叁十想精读（30 分钟，抓「一事三名」与身苦心苦之辩）→ ② 肆伍（15 分钟，白髓饼故事）→ ③ 陆十一智（20 分钟，直奔末尾「十水入海」）→ ④ 柒捌速读（15 分钟，蛇入竹筒 + 三根配菩萨位）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">无常想即圣道别名</div><div class="sub">具足修：无常亦不可得</div><div class="tap">点击展开</div></div>
    <div class="back">少分知无常与禽兽无异（国王宝女喻）；具足修则观有为法如风吹尘、一念中生住灭相不可得——因无常入空门，空中一切法不可得，无常亦不可得。佛说无常为遮常见，不为无常是实。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">圣人但受身苦</div><div class="sub">身苦心苦，二箭双射</div><div class="tap">点击展开</div></div>
    <div class="back">苦有二种：圣人心苦已尽（无复忧愁嫉妒瞋恚），身苦犹有而薄——如了知负债偿之不以为苦。凡夫失所爱物身心俱苦如二箭双射；贤圣但有身苦更无余苦。道虽无常不名苦——能灭苦故。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">十水入海，但名大海</div><div class="sub">如实智唯佛独有</div><div class="tap">点击展开</div></div>
    <div class="back">十智阿罗汉辟支佛菩萨共有，如实智唯佛有不诳法；十智入如实智中失本名字，唯有一实智——譬如十方诸流水皆入大海，舍本名字，但名大海。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="那是少分知无常、不具足，与禽兽见无常无异（国王宝女喻）；具足修是观有为法念念生灭如风吹尘，入空门——一念生住灭相不可得，无常亦不可得。"><b>问一</b>有人知无常反而更贪着，怎么办？何谓「具足无常想」？</div>
  <div class="qz" data-a="苦有二种：圣人心苦已尽、身苦犹有而薄（如了知负债偿之不苦）；凡夫身心俱苦如二箭双射。另：道虽无常不名苦——能灭苦、不生诸着、与空无我智和合。"><b>问二</b>舍利弗等圣人也有病苦，怎么说「无苦」？「道亦是苦」之难如何答？</div>
  <div class="qz" data-a="十智各各相各各缘各各有观法，如实智无相无缘灭诸观法，唯佛有不诳法；十智入如实智失本名字，如十方诸水入大海但名大海——十智中有法眼慧眼，如实智唯佛眼。"><b>问三</b>十一智中为什么「如实智」唯独佛有？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十四</b>　十力释论——佛的十种智力（是处非处智、业报智、诸禅解脱智、上下根智、种种欲智、种种性智、一切至处道智、宿命智、天眼智、漏尽智）；三乘共有诸智之上，佛功德门的正式开场。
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
<div class="credits">生成自 split/23.md 双语对勘版与 split/23.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十三（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d23-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d23-trans')}catch(e){}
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
<title>大智度论 · 卷二十三 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十三：纸面排印风 ============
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
/* 经→论交替（本卷【经】/【论】交替四次） */
.divider{display:flex;align-items:center;gap:12px;margin:26px 0 12px;font-size:.76rem;letter-spacing:.28em}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--line)}
.divider span{padding:1px 10px 1px 14px;border-radius:999px;border:1px solid}
.divider.d-jing span{color:var(--bronze);border-color:var(--bronze)}
.divider.d-lun span{color:var(--cinnabar);border-color:var(--cinnabar)}
.v-jing .who{background:var(--bronze);color:#fdfaf2}
.v-jing{background:#f6f1df;border-left:2px solid var(--bronze);padding-left:13px}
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
.qcard.nan{border-top-style:dashed}
.qcard.nan .qk{letter-spacing:.12em}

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
  <h1>大智度论<span class="vol">卷第二十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">十想（无常·苦·无我·食厌·不可乐·断离尽） — 十一智 — 三三昧 — 三根</div>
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
