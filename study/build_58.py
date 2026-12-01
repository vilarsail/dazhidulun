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

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用，卷 6/62 先例）
    SRC = os.path.join(_BASE, 'split', '58.md')
    NOTES = os.path.join(_BASE, 'split', '58.notes.md')
    OUT = os.path.join(_BASE, 'study', '58.html')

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

# ---------------- 2. 语义标注层 ◆ 每卷重写（通读原文后手工标注） ----------------
# 锚点规则：取原文段首 6–15 字，必须截在该段首个术语角标（①等）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 本卷单元链（三品四组经论，逐单元领读）：（标签, 锚点, 领读）
CHAIN = [
    # —— 壹 劝受持（经）——
    ('天劝帝释·受持因缘', '尔时，三千大千世界',
     '诸天劝帝释受持般若：善法具足、增益诸天减损阿修罗——三宝不断，万法现世。'),
    ('佛敕帝释·退魔度亡', '尔时，佛告释提桓因',
     '阿修罗欲斗，诵般若恶心即灭；天子五死相现，闻般若还生本处。'),
    ('闻经耳·三世佛皆学', '“复次，憍尸迦！若有善男子',
     '闻般若经耳，渐当得无上觉——三世诸佛皆学此般若，摄一切善法。'),
    ('帝释白佛·般若三咒', '释提桓因白佛言：“世尊',
     '帝释先叹：般若是大明咒、无上明咒、无等等明咒——除不善法，能与善法。'),
    ('佛印可·明咒生万法', '佛语释提桓因',
     '三世诸佛皆因此明咒得道；十善、禅定、六度乃至佛果皆从明咒出。'),
    ('满月星宿·喻佛菩萨', '“憍尸迦！菩萨摩诃萨因缘故',
     '佛如满月，菩萨如星宿——生死夜中一切知见，皆佛菩萨般若之力。'),
    ('方便力·不证二乘', '“菩萨摩诃萨以是方便力',
     '行六度十八空而不证二乘——成就众生净佛世界，皆从般若生。'),
    ('今世功德·帝释重问', '“复次，憍尸迦！若善男子、善女人，闻般若',
     '受持般若得今世后世功德；帝释问何等人得——佛答：不中毒死兵刃水火。'),
    ('官事不起·王臣欢喜', '“复次，憍尸迦！若有官事起',
     '诵般若力，官不谴责、王臣欢喜——常怀慈悲喜舍向众生故。'),
    ('今世功德结·问后世', '“憍尸迦！若善男子、善女人，受持',
     '今世功德种种竟；帝释问：何等是后世功德？'),
    ('后世功德·受身完具', '“是善男子、善女人，终不离十善道',
     '不堕恶道、不生下贱，三十二相、化生佛国——随愿游诸佛界。'),
    ('劝受持·结归萨婆若', '“以是故，憍尸迦！善男子',
     '应受持读诵供养，常不离萨婆若心——今世后世功德成就。'),
    # —— 贰 明咒之释（论）——
    ('三重赞·信转深', '释曰：佛是法王',
     '佛赞、帝释赞、诸天赞——多众赞叹，令人信心转深。'),
    ('佛可天赞·敕帝释', '尔时，佛可诸天赞',
     '佛印可天赞，敕帝释受持：阿修罗恶心即灭，两阵相对时读诵即退。'),
    ('何不常诵之问', '问曰：若尔者',
     '既然如此何不常诵，令恶心根本不生？——诸天着福乐，不净业故有怨敌。'),
    ('五死相·闻法还生', '诸天命欲终时',
     '华鬘萎、掖汗、蝇着身、他天坐处、不乐本坐——闻般若实相，心清净还生本处。'),
    ('大明咒·何以名咒', '此中因缘，如经说',
     '外道咒术利益人民、役使鬼神——帝释故以「咒」为喻问佛。'),
    ('问·般若何以名大明咒', '问曰：释提桓因何以故名',
     '帝释何以称般若为咒？——下文逐层回答。'),
    ('道德之乐·非烦恼乐', '贵咒术故，是以帝释',
     '般若能常与众生道德乐；余咒乐是烦恼因缘，堕三恶道。'),
    ('灭着之咒·何况贪恚', '复次，余咒术能随',
     '余咒随贪恚作恶；般若灭禅定佛道涅槃诸着——何况贪恚粗病。'),
    ('离老病死·立众大乘', '复次，是咒能令人',
     '此咒令人离老病死、立于大乘——故名大咒、无上。'),
    ('无等等·超三仙咒', '先有仙人所作咒术',
     '他心咒、飞行咒、住寿咒——无等咒中，般若过出无量，名无等等。'),
    ('佛因无等·咒是佛作', '复次，诸佛法名无等',
     '诸法无等，般若是佛因故名无等等；咒是佛作，故名无等等咒。'),
    ('经自说·舍恶与善', '复次，此经中自说三咒',
     '经中自结：是咒能舍一切不善法，能与一切善法。'),
    ('佛顺其叹·广其所赞', '佛顺其所叹故',
     '佛印「如是如是」，更广其赞：因般若出生十善道乃至诸佛。'),
    ('生死夜中·星月之力', '是般若波罗蜜，属菩萨故',
     '无佛之世，菩萨说法度人着人天乐，渐令得涅槃——菩萨智慧皆般若力。'),
    ('不证二乘·方便之力', '复次，是菩萨虽行',
     '行三十七品十八空，知不可取而不证二乘，还起善法教化——方便般若力。'),
    # —— 叁 今世功德（论续）——
    ('重说之由·为后来者', '若是人能受持般若',
     '今世功德：不中毒死等；问：先已说今何以更说？——为后来者重说。'),
    ('问·先已说何以重说', '问曰：先已说不横死',
     '不横死已说过，何必再说？——一会未毕，后来者更须闻。'),
    ('自作他作·刀毒水火', '复次，刀、毒、水、火',
     '刀毒水火分他作自作——先说他加，今说不自伤；四百四病证之。'),
    ('四百四病·四大侵身', '“四百四病”者',
     '四大各起百一病：冷热各二百二——地坚难消故起热病。'),
    ('宿业必受·佛不能救', '“除其业报”者',
     '因缘和合无作者，必受业报佛不能救——般若亦不例外。'),
    ('官事随起随灭', '官事起者，诵般若',
     '诵般若力，官事随起皆灭。'),
    ('问·人不能便何以重说', '问曰：先说“人不能得便',
     '先说人不能得便，今何以再说？——先未说国王大臣；今兼说不自伤。'),
    ('后世功德·化生佛国', '“后世功德”者',
     '世世不离十善、受身完具、似佛三十二相、化生现在佛国。'),
    ('结劝·不离萨婆若心', '是故行者应闻',
     '应闻受持乃至正忆念，不离萨婆若心——得今世后世功德。'),
    # —— 肆 梵志来难（经·梵志品）——
    ('外道求短·帝释诵念', '尔时，诸外道梵志',
     '外道梵志来欲求佛短；帝释心念诵般若——梵志遥绕佛，复道还去。'),
    ('舍利弗疑·佛说般若力', '时舍利弗',  # ㉝阻断，取4字
     '舍利弗问何因缘绕佛还去？——佛告：帝释诵念般若力故。'),
    ('无一念善心·守护般若', '“舍利弗！我不见是诸外道',
     '外道但持恶心来求佛短——三千大千诸天声闻菩萨皆守护般若：皆从般若生故。'),
    ('恒沙诸佛·皆护般若', '“复次，舍利弗！十方',
     '十方恒沙世界诸佛八部皆守护般若——皆从般若中生。'),
    ('恶魔四兵·帝释辨伪', '尔时，恶魔心念',
     '魔化作四种兵来乱——帝释辨其严饰非人王所有，诵念般若。'),
    ('诵念退魔', '释提桓因即时诵念',
     '魔闻所诵，渐渐复道还去——般若之力，现证二验。'),
    ('散华发愿·般若久住', '尔时，会中四天王诸天子',
     '诸天化华散佛发愿：般若久住阎浮提，则三宝久住、经卷所住即为照明。'),
    ('拥护受持者·视如佛', '尔时，诸天子化作天华',
     '诸天誓言：受持般若者魔不能恼——我等视是人即是佛、若次佛。'),
    ('帝释·一切智互求', '释提桓因白佛言：“世尊！善男子',
     '帝释释因：一切智从般若求、般若从一切智求——不二不别，故视如佛。'),
    ('佛印可·不二不别', '佛告释提桓因：“如是',
     '佛印可：诸佛一切智即般若波罗蜜——从般若中生故。'),
    # —— 伍 守护与印证（论·梵志品）——
    ('现证验·感致众魔', '释曰：上品中说闻',
     '上品说魔不得便，今现证验故，以威神感致众魔外道。'),
    ('狂人中伤虚空', '是以外道梵志作是念',
     '外道欲破毕竟空论——譬如狂人中伤虚空，徒自疲苦。'),
    ('帝释利根·即时诵念', '尔时，帝释如佛',
     '帝释无量福德、天利根深信，即时诵念——外道遥绕而去。'),
    ('问·何以绕佛', '问曰：何以不直还',
     '何以不直去，方绕佛？——诈现供养免怯弱之名；般若神力远处降伏。'),
    ('舍利弗怜愍·不蒙度', '舍利弗本是梵志',
     '舍利弗见外道空还，心少怜愍——何因缘来，竟不蒙度？'),
    ('必死之病·良医难救', '佛言：“是般若波罗蜜力',
     '佛答：梵志无一念善心、求诸法定相故不中度——如必死之病，良药难救。'),
    ('常守护般若·魔亦如是', '“舍利弗！说般若波罗蜜时',
     '说般若时一切世间持恶来者不得便——诸佛菩萨天常守护：我等从般若生。'),
    ('见证欢喜·印可发愿', '是时，会中诸天子',
     '先闻功德今见证验，心大欢喜化华发愿——佛即印可。'),
    ('如佛·次佛', '诸天于佛前自誓言',
     '如佛：法性身阿鞞跋致得无生忍乃至十地；次佛：肉身菩萨能说般若正义。'),
    ('帝释赞·两种求', '尔时，帝释以先世',
     '一切种智从般若求：果时般若变成种智；般若从一切智求：佛能说般若故。'),
    ('乳酪之喻·因果不离', '譬如乳变为酪',
     '乳变为酪，离乳无酪，亦不言乳即是酪——因果不相离，故不二不别。'),
    # —— 陆 般若为尊导（经·阿难称誉品）——
    ('阿难问·般若为尊导', '尔时，慧命阿难白佛言',
     '阿难问：何以不称五度独称般若？——不回向萨婆若，布施不名波罗蜜。'),
    ('云何回向萨婆若', '阿难白佛言：“世尊！云何布施',
     '云何回向？——以无二法、以不生不可得回向萨婆若，是名波罗蜜。'),
    ('问·云何不二法', '阿难白佛言：“世尊！云何以',
     '云何无二法？——佛答：色不二法，乃至菩提不二法。'),
    ('色色相空·不二不别', '佛言：“色、色相空',
     '色色相空：檀与色不二不别，乃至菩提与檀亦不二不别——故独称般若。'),
    ('大地生种·般若生度', '“阿难！譬如地',
     '五度如种依地而生——四念处乃至一切种智，皆依般若得生。'),
    # —— 柒 功德未尽（经+论）——
    ('帝释·功德未尽', '尔时，释提桓因白佛言',
     '帝释：受持般若即受三世诸佛无上道——般若萨婆若互求，万法世出世间皆现。'),
    ('无量五众·为如佛', '尔时，佛告释提桓因：“憍尸迦！善男子',
     '佛答：不离萨婆若心，戒定慧解脱解脱知见五众成就——是人如佛。'),
    ('胜二乘·百千万分', '“复次，憍尸迦！是善男子',
     '声闻辟支佛五众不及受般若者百分千分——于二乘地解脱更不求大乘故。'),
    ('书持供养·二世功德', '“复次，憍尸迦！若有善男子、善女人书持',
     '书持经卷恭敬供养，亦得今世后世功德。'),
    ('帝释守护愿', '世尊！是善男子',
     '帝释发愿：受持供养般若不离萨婆若心者，我常当守护。'),
    ('阿难之力·不数问空', '释曰：阿难虽多闻',
     '阿难能分别空而未离欲，不数问空事——今佛赞般若，故问尊导。'),
    ('问·常说何以言不称', '问曰：佛从初以来常说',
     '佛常说六度名，阿难何言不称说？——虽说名字，皆为入般若故。'),
    ('导师第一·出三界到三乘', '佛语阿难：一切有为法中',
     '有为法中智慧第一——般若示导出三界到三乘；无般若果报有尽。'),
    ('回向·观毕竟空', '若布施等善法',
     '观施等不二不生灭、毕竟空寂，名回向萨婆若——福报无尽。'),
    ('问·何以还以不二解', '问曰：佛何以不答',
     '佛何以不答不二因缘？——阿难但问何法不二，故答色等不二。'),
    ('大地喻·三义释', '佛欲令是义了了易解故',
     '持种、和合、成办三义释大地喻：从发心至佛地。'),
    ('问·何以言功德未尽', '问曰：帝释何以故言',
     '帝释何以言功德未尽？——般若无量故功德无量，中间魔事傍及异事，还欲续闻。'),
    ('深爱福德·听无厌足', '帝释深爱福德果报',
     '帝释乐闻般若功德，听无厌足——自说互求因缘。'),
    ('发心度生·集诸功德', '行者若受持般若',
     '受持发心为度众生——十善乃至十八不共法现于世间。'),
    ('无量戒众·毕竟无畏施', '戒众者，是菩萨',
     '于无量众生中施最所爱乐的寿命（不杀）——世世施无畏，故戒众无量。'),
    ('二种供养·深心为胜', '若人书写、供养般若',
     '问：书持轻微云何得二世功德？——供养有二：效他与深心；知功德深心供养故得。'),
    ('种种门入·一心为胜', '是般若有种种门入',
     '闻持是智慧精进门，书写供养是信精进门——一心深信则供养经卷胜。'),
    ('如意宝珠·般若无咎', '复次，有如如意宝珠',
     '无记宝珠随福所感，何况般若诸佛之母第一宝——不得果者人不一心、先世重罪，般若无咎。'),
    # —— 捌 诸天来听（经）——
    ('诸天来听·益其胆力', '佛告释提桓因：“憍尸迦！是善男子',
     '欲读诵说般若时，无量诸天来听——法师疲极，天益胆力便能更说。'),
    ('心无怯弱·住空护持', '于四部众中说般若',
     '四部众中说法无怯、论难无畏——住内空无法有法空，不见能难受难者。'),
    ('不没不畏', '“复次，善男子、善女人受持',
     '受持般若不没不畏不怖——不见有法能没者怖者。'),
    ('华香供养·今世功德', '华香供养乃至幡盖',
     '花香幡盖供养，亦得今世功德。'),
    ('为父母所爱·八部爱敬', '“复次，憍尸迦！善男子、善女人，受持',
     '书持供养者：父母爱、宗亲念、沙门敬、诸佛菩萨爱敬、天魔梵阿修罗亦爱敬。'),
    ('六度不断·降伏难论', '“是人行檀波罗蜜',
     '行六度十八空三昧陀罗尼无有断绝——亦能降伏难论毁谤。'),
    ('诸天来礼·受读供养', '“复次，憍尸迦！善男子、善女人，书持',
     '书持经卷处，四天王乃至净居诸天发心者皆来，见般若受读供养礼拜。'),
    ('法施已·满足供养', '“是善男子、善女人应作是念',
     '八部来见般若受读供养——我则法施已。'),
    ('护持·除宿命重罪', '“憍尸迦！三千大千世界中',
     '诸天护持，诸恶不能得便——除其宿命重罪。'),
    ('天来·今世功德', '“憍尸迦！是善男子、善女人，亦得是今世功德',
     '发心诸天来处即今世功德——天为救护安乐一切众生故来。'),
    # —— 拾壹 光明妙香·善梦安稳（经）——
    ('云何知天来', '云何当知：诸四天王天',
     '帝释问云何知天来？——见大净光明、闻异妙香，必知大德天来。'),
    ('净洁感天·小鬼避去', '善女人，行净洁故',
     '行净洁故诸天来；小鬼不堪威德即去——故般若住处应然灯烧香严饰。'),
    ('说法无疲·梦中见佛', '“复次，憍尸迦！善男子、善女人说法',
     '说法无疲身轻心乐，卧觉安隐无恶梦——梦见诸佛说法、菩萨论义。'),
    ('见涅槃塔·不贪四事', '“复见十方无数百千万亿',
     '梦见诸佛涅槃起七宝塔——不贪饮食衣服卧具汤药，四供养心轻。'),
    ('禅定起·天益气力', '“譬如比丘坐禅',
     '如比丘出定心与定合不贪饮食——诸天以味精益气力，十方诸佛八部亦然。'),
    ('不能受持·当书持供养', '“如是，憍尸迦！善男子',
     '欲得今世功德应受持不离萨婆若心；不能受持者，书持经卷恭敬供养。'),
    ('胜供十方佛', '“憍尸迦！若善男子、善女人闻是',
     '受持书持供养般若，胜供十方诸佛及弟子、起七宝塔——下文论释何以故。'),
    # —— 玖 天来之验（论）——
    ('天来三益·甘露沾洽', '问曰：天上自有般若',
     '天自有般若，何以来益胆力？——怜愍众生、恶鬼远去、令众信敬；或言甘露沾洽。'),
    ('问·一切说者皆得益乎', '问曰：一切说般若者',
     '一切说般若者皆得天益乎？——不也：一心求道折伏结使、处净衣洁，天乃欢喜。'),
    ('无定可难·备有诸法', '说法者虽不多读',
     '深入般若故不怯不没——般若中无定法可执可难；且备有诸法，不若有则多阙。'),
    ('功德薰身·威德可敬', '烦恼折薄，诸福德',
     '烦恼折薄福德薰身故威德可敬——身是功德住处，虽丑陋犹为人爱重。'),
    ('问·父母爱念何足称', '问曰：若诸佛、沙门',
     '父母爱念何足称道？——菩萨于恭顺倍复殊胜；不谗毁、恤孤穷，皆般若力。'),
    ('功德远闻·降伏问难', '是人功德远闻故',
     '功德名闻故天人爱敬——供养般若故世世六度不断，问难悉能降伏。'),
    ('山河鬼神·随从共来', '复次，诸天为供养',
     '山河城郭鬼神皆属四天王——四天来故随从共来，并为利益善男子。'),
    ('大光明·异妙香', '天帝破肉眼人疑',
     '帝释代肉眼人问：云何知天来？——见大光明、闻殊异香、住处净洁故。'),
    ('外净则天喜', '问曰：人身不净内充',
     '身内不净，外净何益？——外无不净则天喜；如王来民避，大天威德小鬼自去。'),
    ('近善远恶·身心轻便', '行者若欲令大德天来',
     '近恶鬼令人渐恶，如近瞋人喜瞋——恶缘远离，卧安觉安，梦但见佛。'),
    ('取相福田薄·无相供养胜', '问曰：般若波罗蜜在佛身中',
     '般若在佛身中，何供佛不如供般若？——供佛取人相则福田大功德薄；依般若不取二相故福大。'),
    ('般若是佛母亦佛师', '复次，般若波罗蜜，是一切',
     '般若是十方诸佛母、亦诸佛师——三十二相光明神通皆其力；胜供非不敬佛。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 本卷九处设问为论主自问自答，不立回合组——以带 chain 的问卡呈现
QCARD_ANCHORS = [
    '问曰：若尔者', '问曰：先已说不横死', '问曰：先说“人不能得便',
    '问曰：何以不直还', '问曰：佛何以不答', '问曰：帝释何以故言',
    '问曰：天上自有般若', '问曰：一切说般若者', '问曰：若诸佛、沙门',
    '问曰：人身不净内充', '问曰：般若波罗蜜在佛身中',
]
ROUND_GROUPS = []

# 问难（非论主设问）：本卷以设问为主，仅三处真疑难标问难
NANnan = {
    '问曰：今世、后世功德深重', '问曰：人身不净内充', '问曰：般若波罗蜜在佛身中',
}

# 本卷无本生叙事（外道绕佛、魔兵退散皆经文场景，按经声部呈现）
STORIES = []
CUES = ()

PREF_LEADS = {}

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

def qcard_html(b, chain_no=None, chain_label=None, note=''):
    """小问卡：与大问卡同族样式的细粒度问题卡（本卷问卡即链条单元，带 rail）"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    chain_attr, rail = '', ''
    if chain_no:
        chain_attr = f' id="ch-{chain_no}"'
        rail = (f'<span class="rail" title="因缘 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="qcard{nan} has-trans"{chain_attr}><span class="qk">{qk}</span>{rail}'
            f'{note_html}<p class="orig">{inner}</p>'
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

    # —— 卷内定位：四组【经】/【论】标记（劝受持/梵志/阿难称誉×2）——
    jing_mk = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【经】']
    lun_mk  = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【论】']
    assert len(jing_mk) == 4 and len(lun_mk) == 4, f'经论标记数异常: {len(jing_mk)}/{len(lun_mk)}'
    i_end = len(blocks) - 1
    assert blocks[i_end]['orig'].strip() == '大智度论卷第五十八', blocks[i_end]['orig'][:30]

    chain_idx = [find(blocks, a) for _, a, _ in CHAIN]
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}

    def voice_of(i, b):
        o = b['orig']
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, chain_map=None):
        chain_map = chain_map or {}
        jing_next = False   # 【经】后持续为经声部，直至【论】才复位
        for i in range(s, e + 1):
            b = blocks[i]
            o = b['orig']
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True
                continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False
                continue
            if jing_next:
                no, lab, note = chain_map.get(i, (None, None, ''))
                if len(o) <= 60 and not no:
                    H.append(lemma_card_html(b))
                else:
                    H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if o.startswith('大智度论释') or o.startswith('◎大智度论释') \
               or o.startswith('圣者龙树造') or o.startswith('后秦龟兹国') \
               or o.strip() == '大智度论卷第五十八':
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i in qcard_set and b['orig'].startswith('问曰：'):
                no, lab, note = chain_map.get(i, (None, None, ''))
                H.append(qcard_html(b, no, lab, note))
                continue
            v = voice_of(i, b)
            no, lab, note = chain_map.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))

    chain_map = {idx: (n + 1, lab, lead) for n, ((lab, _, lead), idx) in enumerate(zip(CHAIN, chain_idx))}
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    # 卷题 + 造译者行
    emit_range(0, jing_mk[0] - 1)

    SECS = [
        ('sec-1', '壹', '劝受持 · 三宝不断', '经文 · 劝受持品', jing_mk[0], lun_mk[0] - 1,
         '诸天劝帝释受持般若：三宝不断、万法现世；佛敕帝释以般若退阿修罗、度五死相诸天；闻经耳者渐当成佛——三世诸佛皆从此学。'),
        ('sec-2', '贰', '明咒 · 满月与星宿', '论释', lun_mk[0], 0, ''),
        ('sec-3', '叁', '今世功德 · 重说与四百四病', '论释', 0, jing_mk[1] - 1, ''),
        ('sec-4', '肆', '梵志来难 · 魔兵自退', '经文 · 梵志品', jing_mk[1], lun_mk[1] - 1,
         '外道梵志欲求佛短，帝释诵念般若，梵志绕佛还去；恶魔化四兵，帝释辨伪诵念，魔亦退散；诸天散华，愿般若久住阎浮提。'),
        ('sec-5', '伍', '守护与印证', '论释', lun_mk[1], jing_mk[2] - 1,
         '龙树释现证验：外道中伤虚空徒自疲苦；何以绕佛？诈现供养；舍利弗疑而佛说般若力——乳酪之喻明「般若与一切智不二不别」。'),
        ('sec-6', '陆', '般若为尊导', '经文 · 阿难称誉品', jing_mk[2], lun_mk[2] - 1,
         '阿难问：何以独称般若？——不回向萨婆若，五度不名波罗蜜；色色相空，不二不别；五度如种，般若如地。'),
        ('sec-7', '柒', '无量戒众 · 二种供养', '论释', lun_mk[2], jing_mk[3] - 1,
         '帝释叹功德未尽：受持般若即受三世佛道；无量戒众从毕竟无畏施来；书持供养分效他与深心二种——如意宝珠喻。'),
        ('sec-8', '捌', '诸天来听 · 法施已办', '经文 · 阿难称誉品', jing_mk[3], lun_mk[3] - 1,
         '说法者诸天益胆，论难无畏；书持经卷处诸天八部皆来礼敬供养——「我则法施已」；光明妙香为验，善梦安稳，胜供十方佛。'),
        ('sec-9', '玖', '天来之验 · 供养取相', '论释', lun_mk[3], i_end,
         '龙树释诸天来意与验相：外净则天喜、小鬼避去；供养在心——取相供佛福田大而功德薄，无相供养般若福大；般若是诸佛母、亦诸佛师。'),
    ]
    # 贰/叁 同属劝受持品论释，按「是般若波罗蜜，属菩萨故」分界
    i_mid = find(blocks, '是般若波罗蜜，属菩萨故')
    for sid, num, title, meta, s, e, lead in SECS:
        if sid == 'sec-2':
            e = i_mid - 1
        if sid == 'sec-3':
            s = i_mid
        lead = lead or (
            '龙树释「大明咒」三义与诸天供养：外道咒术随贪恚作恶，般若灭诸着；佛如满月，菩萨如星宿。'
            if sid == 'sec-2' else
            '今世功德再释：不横死、免官事、四百四病不侵——刀毒水火分自作他作，除其宿业；重说为后来者。')
        H.append(f'<section class="chapter" id="{sid}">'
                 f'<div class="ch-head"><span class="num">{num}</span><h2>{title}</h2>'
                 f'<span class="meta">{meta}</span></div>'
                 f'<p class="lead">{lead}</p>')
        emit_range(s, e, chain_map)
        H.append('</section>')

    H.append(OUTRO_HTML)
    chain_links = ''.join(
        f'<a class="ol-ch" href="#ch-{n+1}">{n+1}　{lab}</a>'
        for n, (lab, _, _) in enumerate(CHAIN))
    H.append(FOOT_HTML.replace('OL_CHAIN', chain_links))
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 58  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十八</b>（劝受持 · 梵志 · 阿难称誉）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷五十八</b>，含三品：<b>劝受持品</b>、<b>梵志品</b>、<b>阿难称誉品</b>。一句话：般若当受当持——受持者今世后世功德无尽，诸天八部常来守护，供养般若胜供十方佛。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>（佛与帝释、阿难的对话现场）；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进。<span class="fu-demo">复次</span>表示再补充一条理由。本卷九处设问皆为龙树自问自答，已升级为问卡。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-jing"></i>经 · 经文</span>
      <span><i class="sw sw-verse"></i>偈 · 诗体颂文</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 三品经文各连读一遍（15 分钟）→ ② 精读三个譬喻：<b>满月星宿</b>、<b>大地生种</b>、<b>乳酪喻</b> → ③ 论释选读：四百四病、二种供养 → ④ 末节「胜供之辩」——为何供般若胜供佛。</p>
  </div>
</div>
</details></details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">三宝从般若立</div><div class="sub">受持般若则三宝不断</div><div class="tap">点击展开</div></div>
    <div class="back">佛种、法种、僧种不断故，六度、四念处乃至须陀洹乃至佛，皆现于世——般若是一切善法的总持，三世诸佛皆从此学。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若是咒之王</div><div class="sub">大明咒 · 无上咒 · 无等等咒</div><div class="tap">点击展开</div></div>
    <div class="back">外道咒术随贪恚作恶；般若灭禅定佛道涅槃诸着，何况贪恚粗病——能常与众生道德乐，故为大咒、无上、无等等。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无相供养福大</div><div class="sub">取相供佛，福田大而功德薄</div><div class="tap">点击展开</div></div>
    <div class="back">供养在心：供佛若取人相，人毕竟不可得，福田虽大功德薄少；依般若不取人法二相，用是心供养故福德大——般若是诸佛母、亦诸佛师。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="闻般若实相——诸法虚诳、无常空寂——信是佛法，心清净故还生本处；且世世受福乐，渐成无上道。"><b>问一</b>天人五死相现，何以还生本处？</div>
  <div class="qz" data-a="不回向萨婆若，布施不名檀波罗蜜——色色相空，檀与色不二不别；五度如种依地而生，般若为尊导，故独称誉。"><b>问二</b>阿难问何以独称般若？</div>
  <div class="qz" data-a="供佛若取人相，人毕竟不可得——福田虽大而功德薄少；依般若不取人法二相，用是心供养故福德大（非不敬佛）。"><b>问三</b>供养十方佛，何以不如供养般若？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十九「校量舍利品」</b>　一卷般若经卷与佛全身舍利，供养孰福多？——「般若是佛真身」的著名校量，将在下一卷展开。
</div>
</section></section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 劝受持 · 经</a>
  <a class="ol-sec" href="#sec-2">贰 明咒 · 满月星宿</a>
  <a class="ol-sec" href="#sec-3">叁 今世功德</a>
  <a class="ol-sec" href="#sec-4">肆 梵志来难 · 经</a>
  <a class="ol-sec" href="#sec-5">伍 守护与印证</a>
  <a class="ol-sec" href="#sec-6">陆 般若为尊导 · 经</a>
  <a class="ol-sec" href="#sec-7">柒 无量戒众</a>
  <a class="ol-sec" href="#sec-8">捌 诸天来听 · 经</a>
  <a class="ol-sec" href="#sec-9">玖 天来之验</a>
  OL_CHAIN
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/58.md 双语对勘版与 split/58.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十八</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d58-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d58-trans')}catch(e){}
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
</html></html>'''

HTML_HEAD = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>大智度论 · 卷五十八 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第五十八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">劝受持 — 大明咒 — 梵志魔兵自退 — 般若为尊导 — 诸天来听 — 胜供十方佛</div>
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
