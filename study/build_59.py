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
    SRC = os.path.join(_BASE, 'split', '59.md')
    NOTES = os.path.join(_BASE, 'split', '59.notes.md')
    OUT = os.path.join(_BASE, 'study', '59.html')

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
    lines = [l.replace('◎', '') for l in open(SRC, encoding='utf-8').read().split('\n')]
    # 段首「◎【经】」与段尾「◎」（分段工具残留）统一剥除（卷 31/34/50/56/57 先例）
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
# 本卷单元链（一品三段经论交替，逐单元领读）：（标签, 锚点, 领读）
CHAIN = [
    # —— 壹 舍利与经卷 · 初校（经）——
    ('佛问·二分取何', '佛告释提桓因',
     '满阎浮提佛舍利与般若经卷二分取一——帝释宁取经卷：舍利从般若生，般若熏修故得供养恭敬。'),
    ('舍利弗难·般若无相', '尔时，舍利弗',
     '般若不可取、无色无形，汝云何欲取？——不为取舍、增减、聚散、损益、垢净而出。'),
    ('帝释顺答·不二法相', '释提桓因语舍利弗',
     '般若不行二法，不二法相即般若乃至檀波罗蜜——佛赞「善哉」印可。'),
    ('法性实际·无二无别', '“憍尸迦！若人欲得法性',
     '欲得法性、实际、不可思议性二相者，即是欲得般若二相——无二无别。'),
    ('善法堂喻·八部来礼', '释提桓因白佛言：“世尊！一切世间',
     '帝释自说因缘：常坐善法堂为诸天说法；书经之处天龙八部皆来礼拜——般若中生诸佛及众生乐具。'),
    ('诵经无怖·不见怖畏相', '“复次，世尊！我若受持',
     '心深入法中，乃至不见怖畏相——般若无相无貌、无言无说。'),
    ('有相则佛不应知', '“世尊！般若波罗蜜，若当有相',
     '反证：若般若有相，佛不应知一切法无相——实是无相，故佛知之、说之、得菩提。'),
    ('不堕三涂·世世见佛', '“复次，世尊！若有人受持',
     '受持供养般若者不堕恶道二乘，从一佛界至一佛界，常见诸佛。'),
    ('满三千界·重校取般若', '“复次，世尊！满三千大千',
     '校量境由阎浮提广至三千大千世界——见般若经卷与见现在佛等无异。'),
    # —— 贰 初校之释（论）——
    ('问·对校之由', '问曰：上以起七宝塔',
     '前已以七宝塔校量，今何以复以舍利对经卷？——塔是舍利住处；舍利虽不及般若，满阎浮提而般若妙故，但明经卷。'),
    ('出家贪智·在家贪福', '复次，出家人多贪智慧',
     '佛何以问帝释？出家人贪智慧、在家人贪福德——帝释福乐果报最大，于在家最为尊胜。'),
    ('帝释自说·芥子舍利', '释提桓因言：“我于二分中',
     '不敢轻慢舍利：供养芥子许舍利功德已无量——菩萨受身便有舍利，成佛时般若熏修故人所恭敬。'),
    ('问·舍利弗何以难', '问曰：舍利弗知释提桓因',
     '明知世谛故说，何以故难？——帝释在家烦恼所缚而能说般若，是事希有；难欲令其更问深义。'),
    ('帝释之意·无二相', '释提桓因意，于一切法中',
     '不以舍利为小、不以般若为大；为利益新发意菩萨，致以世谛如是说。'),
    ('佛赞·善说无二相', '是时，佛赞释提桓因',
     '能分别诸法，亦能善说般若之相（无二相），故佛赞叹。'),
    ('佛自说喻·法性作二', '佛此中自说譬喻',
     '欲分别法性、实际作二分者，即欲分别般若波罗蜜作二分。'),
    ('帝释闻法·心清净', '帝释自说般若',
     '自说又闻佛重说，其心清净深信欢喜——一切世间所应礼敬。'),
    ('己身喻佛·坐处喻经', '又此中以己身为喻',
     '己身喻佛、般若经卷喻坐处——诸天礼坐处即礼帝释，故二分中取般若。'),
    ('受持无怖·般若令人无畏', '复次，世尊！我若受持般若',
     '论结经意：不见怖畏相何况实怖——诸法无相无言故，般若能令人得无相法，故无所畏。'),
    ('不堕二乘·常供诸佛', '受持供养般若者',
     '不堕三恶趣及二乘道，世世不离诸佛——般若是一切世间所应供养。'),
    ('广增至三千界', '复次，佛开其初',
     '佛初开示以舍利满阎浮提，帝释既悟二事胜负，为众生故广增至三千大千世界。'),
    # —— 叁 负债人与摩尼宝（经）——
    ('三事示现·说经等无异', '“复次，世尊！如佛住三事示现',
     '佛住三事示现说十二部经，与受持般若等无异——般若中生三事示现及十二部经。'),
    ('供恒沙佛·书经福等', '“复次，世尊！若有供养十方',
     '供养恒河沙诸佛与书经卷恭敬供养，其福正等——十方诸佛皆从般若生。'),
    ('正住不退·离诸衰病', '“复次，世尊！善男子、善女人，闻',
     '闻般若受持演说者不堕恶道二乘——正住阿鞞跋致地故；般若远离一切苦恼衰病。'),
    ('书经离怖', '“复次，世尊！若有善男子',
     '书经受持、亲近、供养、恭敬、尊重、赞叹者，是人离诸恐怖。'),
    ('负债人喻·舍利依般若', '“世尊！譬如负债人亲近国王',
     '负债人亲近国王，债主反来供养——般若如王，舍利如负债人：依般若薰修故得供养。'),
    ('般若生万法·与佛无二', '“以是故，世尊！二分中',
     '般若中生舍利、三十二相、十力无畏、五波罗蜜、一切种智——故二分中取般若。'),
    ('般若在处即为有佛', '“复次，世尊！所在三千大千',
     '受持供养般若处，人非人不能得其便——所在处有般若则为有佛。'),
    ('摩尼宝喻·非人不得便', '“世尊！譬如无价摩尼宝',
     '无价宝珠在所住处非人不得其便：除热冷杂病、闇中令明、解毒螫、愈眼痛癞疮、令水随色。'),
    ('宝珠愈病·随色现色', '“若闇中，是宝能令明',
     '宝珠灭诸病、示之毒灭、随裹色现色、浊水令清——其德如是。'),
    ('阿难问·天上宝耶', '尔时，阿难问释提桓因言',
     '是天上宝：人间亦有而功德少不具足；天上宝清净轻妙，不可以譬喻为比。'),
    ('箧喻·功德薰箧', '“复次，世尊！是摩尼宝',
     '珠出箧存，功德薰箧人皆爱敬——书经之处无众恼之患。'),
    ('泥洹后·舍利得供之力', '“世尊！佛般泥洹后',
     '舍利得供养，皆般若波罗蜜力乃至一切种智诸功德力。'),
    ('舍利是诸法相住处', '“世尊！舍利是诸功德宝',
     '舍利是诸功德宝波罗蜜、不垢不净、不生不灭诸法相波罗蜜住处——薰修故得供养。'),
    ('恒河沙界舍利·重校', '“复次，世尊！置三千大千',
     '满恒河沙等世界舍利对一经卷，我取般若；供养舍利受人天福乐，当得尽苦。'),
    ('受持般若·具足万行', '“若受是般若波罗蜜',
     '受持读诵正忆念者具足六度十八不共法，为众生受身，随其所应成就众生。'),
    ('欲见诸佛·应持般若', '“复次，世尊！有人欲见十方',
     '欲见十方诸佛法身色身，应闻受持般若——以法相修念佛三昧。'),
    # —— 肆 宝珠之释 · 总相别相（论）——
    ('问·持经何以等佛说', '复次，“佛住三事示现',
     '一切说法中无与佛等，云何但受持般若便等无异？——般若劝导大乘，佛杂劝三乘；此说法身故。'),
    ('劝导大乘·故等无异', '说是般若波罗蜜，多有发菩萨心',
     '般若多发菩萨心，十二部经杂发三乘意；不以菩萨功德比佛无量身——此说法身，故等无异。'),
    ('三事十二部经之根本', '复次，三事示现及十二部经',
     '三事示现与十二部经的根本，即是般若波罗蜜。'),
    ('般若能破诸苦', '供养十方如恒河沙等诸佛',
     '供佛与供经福等之由：般若能破一切苦恼、衰病、怖畏。'),
    ('负债人喻释·业对不侵', '如负债人依王，王喻般若',
     '舍利先世业因缘应偿诸对，般若薰修故宿命诸对饥渴寒热不能得——如负债人依王反为债主所敬。'),
    ('内外二明·宝珠总相', '先说无诸衰病及怖畏',
     '先明内（除衰病怖畏），今明外（人非人不得其便）——得般若大宝，无怖无畏，所愿皆得。'),
    ('问·宝珠何等宝', '问曰：摩尼宝珠',
     '四说：龙王脑中出、帝释金刚碎落、过去佛舍利所变、众生福德自然有。'),
    ('如意珠·二种之别', '此宝珠名如意',
     '如意珠无定色清彻轻妙，能与所欲；天上福德厚珠德具足，人福德薄不具足。'),
    ('珠箧威德·在家与道人', '是珠所著房舍',
     '珠与在家人今世富乐；般若与出家求道人三乘解脱乐。'),
    ('心与相应·恶邪不入', '如意宝珠在所著处',
     '行者心与般若相应，恶邪罗刹不能入心沮坏道意；魔民恶鬼不得其便。'),
    ('四百四病与八万四千病', '如宝珠能除四百四病',
     '珠除风热冷杂四百四病；般若除贪瞋痴等分八万四千病——不净、慈悲、因缘三药对治。'),
    ('除闇除热除冷', '如宝珠能除黑闇',
     '珠除一处闇热冷；般若除三界黑闇、淫恚热、无明不信冷——日月不能兼故不名如意。'),
    ('毒蛇所螫·慧眼复明', '宝珠所在处，毒蛇等',
     '贪恚毒蛇所螫得般若即除（如难陀、鸯群梨摩罗）；无明邪见破慧眼，得般若即时明了。'),
    ('五逆癞罪即灭', '如人癞疮痈肿',
     '五逆癞罪等重病，得般若即时消灭。'),
    ('随色·随顺诸根诸地', '如以种种色裹宝珠',
     '得般若力心柔软无所著，随信等五根、四禅诸地遍学无碍；第六缥色是虚空色。'),
    ('浊水令清·心净一色', '如水浑浊，杂色不净',
     '烦恼邪见戏论扰心浑浊，得般若则清净一色。'),
    ('别相·珠所不能', '今当别相说般若功德',
     '珠但除恶鬼不能坏魔天、但治身病；般若除二事、治身心二病——无始未曾所治病皆能治。'),
    ('照闇·照无明', '珠能照所住处夜闇',
     '珠照夜闇；般若照烦恼相应无明、不共无明、一切法中不了痴闇。'),
    ('吹灭劫火·除三毒热', '珠但能破所住处热',
     '般若力乃至无量世界劫尽大火一吹能灭——何况一处热。'),
    ('外毒四大·肉眼慧眼', '珠但能除形质火',
     '珠不能治邪见毒、能治肉眼病复复发；般若毕竟除二种毒、治慧眼即作般若、毕竟清净。'),
    ('问·何以别说眼痛癞病', '问曰：四种病中',
     '四病已摄一切病，何以别说眼痛、癞病？'),
    ('眼贵癞重', '答曰：眼是身中第一',
     '眼是身中第一、所用最贵；癞病最重、宿命罪故难治——是故更说。'),
    ('转心·转众生所欲', '珠能令水随所裹色',
     '珠不能转人心；般若能转一切众生心性所乐所欲。'),
    ('令浊心清·函箧威德', '珠能令所著处浊水清',
     '般若令六觉浊心即时清净、度众生令有威德；珠入函箧不能与人功德，舍利得薰修故供养者必还得般若成佛。'),
    ('凡圣所贵之别', '是函箧，凡夫之人所贵',
     '函箧凡夫所贵，舍利凡圣所贵——世间与出世间受乐人之别。'),
    ('般若无可喻·以珠为喻', '般若是如意宝珠',
     '般若第一无可譬喻，以世人贵珠故借喻；得般若义即入佛道，见般若所住舍利供养者久必得道。'),
    ('问·舍利住处之由', '问曰：般若若有如是功德者',
     '般若既如是，何以说舍利是诸法住处？——譬如王来必有将从，举主名余者尽得。'),
    # —— 伍 法相与明导（经）——
    ('二种法相·有为无为', '“复次，世尊！有二种法相',
     '有为法相（空中智慧乃至十八不共法中智慧）、无为法相（无生无灭诸法自性）。'),
    ('三世佛·皆因般若得道', '尔时，佛告释提桓因',
     '三世诸佛与弟子皆因般若得须陀洹乃至辟支佛道。'),
    ('广说三乘·以世谛说', '“何以故？般若波罗蜜中广说',
     '般若广说三乘义以无相法故；以俗法说非第一义——非此非彼，不取二乘法不舍凡夫法。'),
    ('行般若·一切不可得', '释提桓因白佛言：“世尊！菩萨',
     '知一切众生心而不得众生，乃至不得菩提不得佛——般若不为得法故出，性无所有不可得。'),
    ('但行般若耶·六度尽行', '尔时，释提桓因白佛言：“世尊',
     '帝释问但行般若耶？佛答尽行六度以无所得故——行檀不得施者受者财物。'),
    ('树荫无差别·无所得故', '“一切法以无所得故',
     '譬如阎浮提诸树叶华果种种异，其荫无差别——诸波罗蜜入般若至萨婆若，无差别。'),
    ('大功德成就·自书与他', '释提桓因白佛言：“世尊！般若',
     '帝释五赞般若竟，问：自书经卷供养，与书经卷与他人，何者福多？'),
    ('佛反问·芥子舍利分他', '佛告释提桓因：“憍尸迦！我还',
     '佛还问：自供舍利与分芥子许令他供养孰多？——分他福多，故佛入金刚三昧碎身作末舍利。'),
    ('视其人如佛', '“复次，憍尸迦！善男子',
     '如般若中义为人开示令易解者胜前；所从闻人当视如佛——般若即是佛。'),
    ('佛自供养·劝诸供养', '“以是故，憍尸迦！善男子、善女人欲',
     '佛自成道时思量：我供养是法依止住——般若中生菩萨，菩萨中生诸佛；求三乘者皆应供养。'),
    # —— 陆 明导之释（论）——
    ('问·说二种法相之由', '问曰：何因缘故说是有为法',
     '帝释叹般若摄一切法，故此中说有为无为二种法相之因缘。'),
    ('有为是行处·无为依止', '有为法相，所谓十八空',
     '有为相是作相（先无今有、已有还无）；二法皆般若中摄。'),
    ('新发意学·不依涅槃', '有为善法是行处',
     '有为是行处、无为是依止处；得方便力入无生忍，则不离有为而有无为——不依止涅槃。'),
    ('无所得·不得众生', '是以经中说：“般若',
     '菩萨观一切众生心亦不得众生，行一切法亦不得一切法——以得无所得般若故。'),
    ('盐喻·般若不可独行', '帝释意念：“若般若是究竟法者',
     '但行般若如愚人纯食盐，失味致患——须与五度和合则功德具足，般若为主。'),
    ('四河入海·一相无别', '若布施等诸法离般若波罗蜜',
     '离般若则有种种差别，入般若皆一相：四河入海失本名，树荫无别。'),
    ('问·荫亦有差别耶', '问曰：荫亦有差别',
     '树大荫大，云何无差别？——蔽光故影现，荫不以大小异形为义。'),
    ('问·与他何以胜', '问曰：行般若波罗蜜',
     '受诵忆念难、书经与他易，功德云何反胜？——独行或以我心故功德小；与他就大悲心，作佛道因缘。'),
    ('无吾我·大悲心与', '答曰：独行读、诵、正忆念虽难',
     '无吾我、慈悲心与故福多——如分舍利芥子与他人令供养，帝释答佛言分他得福多。'),
    ('问·碎身何为', '问曰：若福德在心',
     '福德在心，佛何用碎身令人供养？——信净心从内正忆念、外良福田二因缘生；如好谷良田，所收必多。'),
    ('二种因缘证般若胜', '佛以二种因缘',
     '三世圣人从中学成圣道；我以此法得成无上圣，今还师仰此法——般若是菩萨根本、诸佛根本。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 本卷论中九处设问皆升级为问卡（龙树自问自答，无嵌套攻防，不立回合组）
QCARD_ANCHORS = [
    '问曰：上以起七宝塔', '问曰：舍利弗知释提桓因', '问曰：摩尼宝珠',
    '问曰：四种病中', '问曰：般若若有如是功德者', '问曰：何因缘故说是有为法',
    '问曰：荫亦有差别', '问曰：行般若波罗蜜', '问曰：若福德在心',
]
ROUND_GROUPS = []

# 问难（代难者质疑的四处，其余为论主释疑设问）
NANnan = {
    '问曰：荫亦有差别', '问曰：行般若波罗蜜',
    '问曰：般若若有如是功德者', '问曰：若福德在心',
}

# 本卷经文皆佛与帝释、舍利弗、阿难之对话场景，无本生叙事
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
    assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}（本卷注释 ①–㊵ 共 40 条）'

    # —— 卷内定位：三组【经】/【论】标记（校量舍利品，三段经论交替）——
    jing_mk = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【经】']
    lun_mk  = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【论】']
    assert len(jing_mk) == 3 and len(lun_mk) == 3, f'经论标记数异常: {len(jing_mk)}/{len(lun_mk)}'
    i_end = len(blocks) - 1
    assert blocks[i_end]['orig'].strip() == '大智度论卷第五十九', blocks[i_end]['orig'][:30]

    chain_idx = [find(blocks, a) for _, a, _ in CHAIN]
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, k + 1))
    round_spans.sort(key=lambda r: r[0])

    def voice_of(i, b):
        o = b['orig']
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, chain_map=None):
        chain_map = chain_map or {}
        lr = [r for r in round_spans if s <= r[0] <= e]
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 【经】后持续为经声部，直至【论】才复位（本卷经文多段连排）
        open_stack = []  # 已开回合栈（open-stack 保证回合不嵌套，勿回退）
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
            if o.startswith('大智度论释') or o.startswith('圣者龙树造') \
               or o.startswith('后秦龟兹国') or o.strip() == '大智度论卷第五十九':
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i in qcard_set and b['orig'].startswith('问曰：'):
                no, lab, note = chain_map.get(i, (None, None, ''))
                H.append(qcard_html(b, no, lab, note))
                continue
            v = voice_of(i, b)
            no, lab, note = chain_map.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    chain_map = {idx: (n + 1, lab, lead) for n, ((lab, _, lead), idx) in enumerate(zip(CHAIN, chain_idx))}
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    # 卷题 + 造译者行
    emit_range(0, jing_mk[0] - 1)

    SECS = [
        ('sec-1', '壹', '舍利与经卷 · 初校', '经文 · 校量舍利品', jing_mk[0], lun_mk[0] - 1,
         '佛问帝释：满阎浮提佛舍利与般若经卷，二分取何？——帝释取经卷：舍利从般若生，般若熏修故得供养。舍利弗更进一难：般若无相，云何可取？帝释以「不二法相」顺答，佛印可；校量境遂由阎浮提广至三千大千世界。'),
        ('sec-2', '贰', '初校之释 · 七问七答', '论释 · 龙树', lun_mk[0], jing_mk[1] - 1,
         '龙树释对校之由：出家人贪智慧、在家人贪福德，故佛问在家尊胜的帝释；舍利弗之难意在令帝释更问深义；帝释以己身喻佛、坐处喻经卷——诸天礼坐处即礼帝释。'),
        ('sec-3', '叁', '负债人与摩尼宝', '经文 · 校量舍利品', jing_mk[1], lun_mk[1] - 1,
         '经文连设诸喻：受持般若与佛说经等无异，供恒沙佛与书经福等；负债人依王喻舍利依般若得供养——最后举无价摩尼宝珠：愈病、却毒、随色、清浊水，阿难问珠从何来，帝释以箧喻收束。'),
        ('sec-4', '肆', '宝珠之释 · 总相别相', '论释 · 龙树', lun_mk[1], jing_mk[2] - 1,
         '龙树释宝珠四说（龙脑、帝释金刚、佛舍利、福德所感），再逐项对照「珠能…般若亦能…珠不能…般若能…」——宝珠但治身病、破一处热，般若治身心二病、一吹灭劫尽大火；般若无可喻，为众生故以珠为喻。'),
        ('sec-5', '伍', '法相与明导 · 自书与他', '经文 · 校量舍利品', jing_mk[2], lun_mk[2] - 1,
         '佛说有为、无为二种法相皆般若所摄；三世诸佛皆因般若得道，而般若性无所有不可得；菩萨尽行六度而般若为明导，如阎浮提诸树叶华果异而荫无差别——帝释问自书供养与书经与他人孰福多，佛答：与人令学福甚多。'),
        ('sec-6', '陆', '明导之释 · 盐喻四河', '论释 · 龙树', lun_mk[2], i_end,
         '龙树释「明导」：但行般若如纯食盐，失味致患——须与五度和合；四河入海失本名，万行入般若一相无别；书经与他人令学福多，以无吾我、大悲心与故——佛自碎身作舍利，亦为利生。'),
    ]
    for sid, num, title, meta, s, e, lead in SECS:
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
HERE = 59  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十九</b>（校量舍利品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷五十九 · 校量舍利品</b>。一句话：满阎浮提佛舍利与般若经卷，二分取一——帝释取经卷。<b>舍利从般若生</b>：如负债人依王、如函箧因珠而贵，舍利得供养全由般若熏修；故见般若即见佛，供般若即供佛。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是佛与帝释、舍利弗、阿难的<b>对话现场</b>；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进。本卷九处设问皆龙树自问自答，已升级为问卡；其中四处代难者发问，标为「问·难」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-jing"></i>经 · 经文</span><span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经文连读一遍：校量三回合（阎浮提 → 三千大千世界 → 恒河沙世界）（15 分钟）→ ② 精读两大譬喻：<b>负债人依王</b>、<b>摩尼宝珠</b> → ③ 论释选读：宝珠四说、盐喻、四河入海 → ④ 末节「自书与他」——书经与他人令学，福何以更多。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">舍利从般若生</div><div class="sub">负债人依王 · 箧因珠贵</div><div class="tap">点击展开</div></div>
    <div class="back">佛灭度后舍利得供养，皆般若熏修之力——如负债人依王而债主反敬之，如宝珠已出而箧犹见爱。故二分之中取般若，即兼得舍利之利；见般若经卷与见佛等无异。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若无相无二</div><div class="sub">不为取舍增减而出</div><div class="tap">点击展开</div></div>
    <div class="back">般若不与诸佛法不舍凡人法、不与无为性不舍有为性——不二法相即是般若；欲得法性、实际作二相者，即是欲得般若作二相。正因无相，佛方能知一切法无相而得菩提。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若为明导</div><div class="sub">独行如纯食盐</div><div class="tap">点击展开</div></div>
    <div class="back">但行般若不行五度，如愚人闻盐是众味主便纯食盐——失味致患；与五波罗蜜和合则功德具足、义味调适。四河入海失本名，万行入般若一相无别，般若为主。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="舍利从般若生、般若熏修故得供养——供养芥子许舍利功德已无量，何况满阎浮提；且见般若经卷与见佛无二无别。"><b>问一</b>帝释何以取经卷不取舍利？</div>
  <div class="qz" data-a="般若不行二法：不与诸佛法不舍凡人法、不与无为性不舍有为性——不二法相即是般若，乃至禅、檀波罗蜜亦尔。"><b>问二</b>「不二法相」是什么意思？</div>
  <div class="qz" data-a="独行读诵或以我心故功德小；书经与他人者有大悲心、无吾我，作佛道因缘故福多——佛亦为利众生入金刚三昧碎身作舍利。"><b>问三</b>书经与他人令学，何以胜自供养？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十「挍量法施品」</b>　教一阎浮提人行十善道，不如书般若经卷与他人令读诵说——法施之胜将层层校量至恒河沙等世界，并分辨「相似般若」与真实般若。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 舍利与经卷 · 初校</a>
  <a class="ol-sec" href="#sec-2">贰 初校之释</a>
  <a class="ol-sec" href="#sec-3">叁 负债人与摩尼宝</a>
  <a class="ol-sec" href="#sec-4">肆 宝珠之释</a>
  <a class="ol-sec" href="#sec-5">伍 法相与明导</a>
  <a class="ol-sec" href="#sec-6">陆 明导之释</a>
  OL_CHAIN
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/59.md 双语对勘版与 split/59.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十九</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d59-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d59-trans')}catch(e){}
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
<title>大智度论 · 卷五十九 · 对话流剧场</title>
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
.sw-q{background:var(--indigo)}.sw-jing{background:var(--bronze)}.sw-a{background:var(--cinnabar)}.sw-lun{background:#9a8f7c}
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
  <h1>大智度论<span class="vol">卷第五十九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">舍利与经卷 — 不二法相 — 负债人依王 — 摩尼宝珠 — 般若为明导 — 自书与他</div>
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
