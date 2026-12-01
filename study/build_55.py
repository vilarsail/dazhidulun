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
    SRC = os.path.join(_BASE, 'split', '55.md')
    NOTES = os.path.join(_BASE, 'split', '55.notes.md')
    OUT = os.path.join(_BASE, 'study', '55.html')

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
# 本卷单元链（经论交替，逐单元领读）：（标签, 锚点, 领读）
CHAIN = [
    # —— 壹 幻人听法（经）——
    ('幻听之问·谁应听法', '尔时，诸天子心念',
     '天子念：何等人听须菩提所说？——答：如幻化人听法，无闻无听无知无证。'),
    ('如幻连环答·至佛道', '诸天子语须菩提',
     '众生如幻听法亦如幻——从我、五众、六入，直到佛道，一贯如幻如梦。'),
    ('惊问·涅槃亦幻耶', '尔时，诸天子问须菩提',
     '佛道如幻已惊人，涅槃是至上法，难道也如幻如梦？——全卷第一问眼。'),
    ('不二不别·幻梦即涅槃', '须菩提语诸天子',
     '佛道如幻，涅槃亦如幻；若有法胜涅槃，亦复如幻——幻梦与涅槃不二不别。'),
    # —— 贰 幻听之辩（论）——
    ('能所俱幻·即所说法', '“众生如幻、如梦，听法',
     '释经：说法者、受法者、所说法——三级一并如幻。'),
    ('佛涅槃最上·故更重问', '一切众生中，佛为第一',
     '佛为众生中第一、涅槃为诸法中第一——最上法如幻，故惊而重问。'),
    ('从虚妄出·属因缘故空', '是二法虽妙，皆从虚妄',
     '涅槃从虚妄法出、佛从福德智慧出——属因缘，无实定体。'),
    ('涅槃相貌·无上归处', '涅槃亦如是，无有老',
     '无老病死、无贪恚衰恼，一切苦尽、毕竟常乐——引《阿毗昙》证无上。'),
    ('热铁丸喻·直过无碍', '须菩提美般若波罗蜜',
     '般若破一切法乃至涅槃，如热铁丸烧毳直过——智力不减，更无可破。'),
    # —— 叁 谁当受者（经）——
    ('四众之问·谁当受者', '尔时，慧命舍利弗',
     '般若甚深难见难解难知，谁当受持？——阿难代答：四种人能受。'),
    ('空色不分别·无法可说', '须菩提言：“不以空分别',
     '不以空分别色，不以色分别空——般若中无法可示可说，受人亦不可得。'),
    ('舍利弗说·广三乘七辩', '尔时，舍利弗语须菩提',
     '般若广说三乘教、摄取菩萨法——化生游佛国，得捷疾辩等七辩。'),
    ('如实印可·皆不可得', '须菩提言：“如是！如是',
     '须菩提印可：三乘七辩皆说，而皆不可得——说而无说。'),
    ('三问并起·内空故', '舍利弗语须菩提：“何因缘故',
     '舍利弗追问：何以广说三乘而不可得？——内空外空故。'),
    # —— 肆 信受之辩（论）——
    ('五义释·甚深难解', '者言：是时诸大弟子',
     '甚深（无定相）、难见（观行灭）、难解（不着般若）、寂灭（灭戏论）、微妙（妙味满足）。'),
    ('世人著有·谁能信受', '诸大弟子作是言',
     '世人贪果报、著有则情勇破有则心怯——若无信受，何用说为？'),
    ('四种信受人', '阿难助答：有四种人',
     '阿鞞跋致菩萨、漏尽阿罗汉、三种学人、福德利根随善知识者——信受相：不言是法非法。'),
    ('类通一切·皆应广说', '无相、无作，无生',
     '无相无作无生无灭寂灭离，乃至一切种智——类通上说。'),
    ('法空又众生空·无说无听', '上说“诸法空”',
     '上明诸法空，今明众生毕竟空——无说者何况听者；能解空则能信受。'),
    ('舍利弗赞·般若摄三乘', '尔时，须菩提说深',
     '舍利弗赞助：般若非但以空故可受，亦广说有三乘。'),
    ('摄取菩萨·十地阶梯', '“摄取菩萨”者',
     '摄取者：般若中有十地，令菩萨从一地至一地。'),
    ('化生·行报捷疾辩', '“化生”者，说般若',
     '化生是行般若的果报：于一切法无碍，故得捷疾辩。'),
    ('七辩逐释·大乘最上', '有人虽能捷疾',
     '利辩（深入）、无尽辩（实相无边）、不可断辩（无戏论）、随应辩（断法爱）、义辩（趣涅槃）、最上辩（说大乘）。'),
    ('何故受三乘·空和合说', '须菩提然其问',
     '舍利弗疑：须菩提乐说空，何以受三乘说？——非有定相，皆以十八空和合故说。'),
    # —— 伍 散华供养（经·散华品起）——
    ('天雨法雨·化华供养', '尔时，释提桓因',
     '诸天闻法雨欢喜，化作华散佛、菩萨、僧、须菩提及般若——华台端严。'),
    ('心树生华·非树生华', '须菩提心念：“是诸天子',
     '须菩提觉知：天上未见此华——是从心树生，非树生华。'),
    ('非生不名华', '须菩提语释提桓因言：“憍尸迦',
     '须菩提反质：若非生法，不名为华——帝释转问：色识亦不生耶？'),
    ('类通万法·不生不名', '“六入、六识、六触',
     '六入六识、六度、十八空、四念处乃至一切种智——不生则不名，一贯无生。'),
    # —— 陆 非生华之辩（论）——
    ('时雨之喻·小乘有限', '释曰：释提桓因及诸天',
     '须菩提说法如时雨：小乘有量有限终于涅槃；此中从初心至佛道唯说实相。'),
    ('法雨普润·发心增长', '譬如大雨遍满',
     '有谷种无雨不生——得法雨，发心者增长，未发者发。'),
    ('法雨除秽·恶觉观毒', '复次，譬如恶风',
     '恶觉观尘土、三毒、邪见恶风、恶知识——得般若法雨皆除灭。'),
    ('感恩供天·随相化华', '人蒙时雨故供养天',
     '世蒙时雨供天；天闻法雨欲供——随「化人听法」之相，故以化华供。'),
    ('三宝普供·随意自成', '复次，诸天当欢喜',
     '华散佛是供佛宝，散菩萨般若是供法宝，散比丘僧是供僧宝——福德成就，随意如意。'),
    ('觉是化华·无生供养', '须菩提即时分别',
     '帝释印可：是华非生华——无生空寂，以无生华供无生法。'),
    ('意树·应念则至', '“意树”者，诸天',
     '意树：天树随意所欲，应念则至。'),
    ('反质·不生何名华', '释提桓因难须菩提',
     '帝释难：华既无生，何以说不从树生？——不生法中无分别是华非华。'),
    ('一法空·一切法空', '是时释提桓因心伏',
     '帝释心服：但华无生，诸法亦无生？——一法了知空，一切法皆明。'),
    ('假名实相·二谛安立', '五众从因缘和合',
     '五众但假名；假名实相即如、法性、实际——名字俗谛，实相第一义，无彼此无诤。'),
    # —— 柒 不坏假名（经）——
    ('帝释心念·佛印甚深', '尔时，释提桓因作是念',
     '帝释叹：须菩提不坏假名而说实相——佛重言印可：如是如是。'),
    ('佛释·不坏假名', '释提桓因白佛言',
     '云何不坏假名？——色但假名，实相无坏不坏，所说亦无坏不坏。'),
    ('学即无学·不见可学', '须菩提语释提桓因：“如是',
     '学般若即不学色乃至不学一切种智——不见有法当可学。'),
    ('不学是学·以不二故', '“憍尸迦！色空不学',
     '不学空是名学空——以不二故；色空不二，色空亦不学色空。'),
    ('能学万法·无量无边', '若学色空不二故',
     '学色空不二，则能学六度十八不共法乃至一切种智——无量无边阿僧祇佛法。'),
    ('不为增减学', '“若能学无量无边',
     '不为色增减学、不受不灭学——乃至一切种智亦尔。'),
    ('疑问重申·一切法不受', '舍利弗语须菩提：“菩萨',
     '舍利弗重申疑问，须菩提印可——色不可受亦无受者，内外空故。'),
    ('能到一切种智耶', '是时，舍利弗语须菩提',
     '如是学般若，能到一切种智？——一切法不受故能到。'),
    ('云何能到·四不见', '舍利弗语须菩提：“若菩萨',
     '不受不灭，云何能到？——不见色生灭受不受垢净增减，色色性空故。'),
    ('八不结归·无所学到', '“乃至一切种智亦不见生',
     '不生不灭不受不舍不垢不净不合不散不增不减——能到一切种智，无所学无所到。'),
    # —— 捌 假名之辩（论）——
    ('佛印可·师不自高', '释曰：释提桓因欢喜言',
     '帝释欢喜，佛赞「如是如是」——师不自高，弟子承顺；大悲令众信受。'),
    ('知假名·应般若学', '菩萨知一切法假名',
     '一切法但有假名，皆随顺般若毕竟空相——知假名即应般若学。'),
    ('五眼求色·了不可得', '“如是学、不学色',
     '假名中无定色；五眼求色不见我无我相——色中色相空，不可见即自相空。'),
    ('乘马之喻·空不自空', '复次，“不学色”者',
     '色空不能自学色空——诸法行于他相不行自相，如人乘马非马乘马。'),
    ('无所著·真学色空', '问曰：若如是不学',
     '着空是破诸法不破空；破色而不着空，色与空不二不别——真学色空。'),
    ('赞一切种智', '“无量无边阿僧祇',
     '上一切种智是菩萨心中量限；佛心中无量无限——故更别说。'),
    ('不增不减·破着而已', '若能如是学，正行',
     '见四大和合不着为不增；破色着空是为减——增减皆破著，非破法。'),
    ('空故不受·相续不灭', '“不受、不灭”者',
     '空故不受；业果因缘相续故不灭——受者不可得，内外空故。'),
    ('何但说内外空', '问曰：应以十八空',
     '受色者无故内空，色不可受故外空——内外空摄一切法空。'),
    ('无障碍相·因果相似', '若菩萨能如是学',
     '一切种智是无障碍相；观一切法如虚空无障碍——因果相似，则出生一切种智。'),
    ('大海火珠·不增不减', '舍利弗作是念：“菩萨',
     '菩萨应灭烦恼受善法，今不受不灭云何得出？——大海众流不增，火珠煎之不减。'),
    ('法性常住·无学无出', '“一切法虽是有作',
     '不生不灭不受不舍不垢不净——法性常住自性不可得；能如是学，不见学相出相。'),
    # —— 玖 何处求般若（经）——
    ('何处求般若·须菩提品', '尔时，释提桓因语舍利弗',
     '般若当于何处求？——舍利弗：当于须菩提品中求。'),
    ('是谁神力·佛神力', '释提桓因语须菩提：“是汝神力',
     '是汝神力使舍利弗言？——非我力，是佛神力。'),
    ('无受离如·如来叵得', '释提桓因言：“一切法',
     '帝释难：一切法无受处，云何言佛神力？——离无受处相、离如，如来俱不可得。'),
    ('如如相即·不合不散', '“色如中如来如',
     '色如中如来如不可得，如来如中色如不可得——如来与五众如法相，不合不散。'),
    ('神力本源·无所受法', '“憍尸迦！如是等',
     '一切法中不合不散，是佛神力——用无所受法故。'),
    ('不即不离求般若', '“如憍尸迦言',
     '不应色中求，不应离色求——般若与五蕴一切法不合不散，无色无形无对，一相无相。'),
    ('一相无相', '“乃至一切种智中',
     '乃至一切种智中亦如是求——般若非一切种智，亦非离一切种智。'),
    ('非离中道·无所有故', '“般若波罗蜜非色如',
     '非色非离色、非色如非离色如、非色法非离色法——一切法无所有不可得故。'),
    # —— 拾 如来之辩（论）——
    ('六时观机·三种说般若', '复次，佛常一日一夜',
     '佛一日夜六时以佛眼观众生——或说无常苦空，或分别总别相，或说法空毕竟空。'),
    ('所说皆趣空', '以是故不言“佛所说',
     '帝释不知何者定是般若相——须菩提常深入空，所说皆趣空，空亦复空。'),
    ('如来二义·如去如来', '须菩提然其言',
     '或以佛名名如来，或以众生名字名如来——先世如后来，后世如如去。'),
    ('十四无记·置而不答', '如十四置难',
     '死后如去？为有为无、亦有亦无、非有非无——十四难不答，以戏论故。'),
    ('定光释迦·二种如来', '佛名如来者',
     '行六波罗蜜成佛道故名如来；知诸法如从如中来亦名如来——此中是佛如来。'),
    ('例一切法·皆无所有', '因解佛如来无所有',
     '解如来无所有，则一切众生一切法皆无所有——无受相如相无定性故无如来。'),
    ('毕竟空实·二种诤论', '有人言：“诸法实相',
     '一说诸法相毕竟空是实；一说毕竟空可示可说故非实——二说中如来俱不可得。'),
    ('广说二义', '从此已下，广说二义',
     '于五众乃至一切种智，如来不可得——如来不可得，云何有神力？'),
    ('五种求·俱不可得', '是五众非如来',
     '即五众非如来（生灭相、五法一过），离五众非如来（无知觉故）——五求俱破。'),
    ('无穷之过', '知亦如眼过，知是五众',
     '用知知眼，复用何知此知？——知知无穷，知相无常，无后世过。'),
    ('常如虚空·无缚解过', '复次，离五众有如来',
     '离五众有如来应常如虚空，无变异苦乐、无缚无解——如是等过。'),
    ('戏论求如来·即不见佛', '但以戏论故，说有如来',
     '戏论故说有，断戏论故无——以有无戏论求如来则不见；都无则堕邪见。如来相即一切法相，即毕竟空相。'),
    ('如即法相', '五众法相，乃至',
     '五众法相乃至一切种智法相亦如是——五众如即是法相。'),
    ('一相无相·不合不散', '“如来五众如中',
     '除五众如无如来即是一相——一法无合散，二法故有合散。'),
    ('知不合散·故有神力', '能如是知诸法如',
     '能知诸法如法相不合不散——故有是神力。'),
    ('宝山求宝·不在沟渎', '“当于何处求”者',
     '五众虚诳如幻如梦，般若是诸佛实智——求重宝必于大海宝山，不在沟渎臭秽处。'),
    ('不一不异·一相无相', '复次，五众、般若',
     '五众与般若不一不异不合不散——无色无形无对，一相所谓无相。'),
    ('色众无形·慧眼观故', '问曰：般若波罗蜜，是智慧',
     '难：般若是心数法可无形，色众云何无形无对？——圣人慧眼观诸法平等皆空，一相无相。'),
    ('破凡所见·即是般若', '复次，凡夫人所见',
     '凡夫所见色非实；破凡夫所见五众，即是般若——故言不离。'),
    ('如相法相·如先说', '如相、法相相',
     '如相、法相之相，如先所说。'),
    # —— 拾壹 三种赞（经）——
    ('三赞·大无量无边', '释提桓因语须菩提：“是摩诃',
     '帝释三赞般若：摩诃波罗蜜、无量波罗蜜、无边波罗蜜——三乘圣道皆从是学成。'),
    ('印可三赞', '须菩提语释提桓因言：“如是',
     '须菩提印可：已得今得当得，皆从般若中学成。'),
    ('般若之大·三际叵得', '“憍尸迦！色大故',
     '色大故般若大——前际后际中际皆不可得。'),
    ('虚空喻无量', '“憍尸迦！色无量故',
     '色量不可得，如虚空量不可得——色无量故般若无量。'),
    ('三际叵得·般若无边', '“憍尸迦！色无边故',
     '色无边故般若无边——三际不可得故。'),
    ('缘无边故', '“复次，憍尸迦！缘无边',
     '缘无边故般若无边。'),
    ('缘无边法性', '“云何缘一切无边',
     '云何缘无边？——缘一切无边法、缘无边法性故。'),
    ('如缘相待·俱无边', '“复次，憍尸迦！缘无边如',
     '如无边故缘无边，缘无边故如无边——相待俱无际。'),
    ('众生假名·强为作名', '“复次，憍尸迦！众生无边',
     '众生无边故般若无边——帝释自答：无有法名众生，假名强为作名。'),
    ('恒沙劫说·不生灭', '“憍尸迦！于汝意云何',
     '佛恒沙劫寿说众生名字，众生法不生不灭——从本以来常清净。'),
    # —— 拾贰 三赞之辩（论）——
    ('百亿帝释·今是菩萨', '复次，有人言：“三千',
     '《中阿含》得须陀洹者是异时帝释；今帝释是大菩萨，怜愍众生故三赞般若。'),
    ('广解三赞', '须菩提然释提桓因赞',
     '五众大三际不可得；破无量无边五众，将众生入无余涅槃——故言般若大。'),
    ('大无量边·三义差别', '“无量”者亦尔',
     '大不必无量（须弥有量）；无边者五众无量——有边则有始终，堕断灭过。'),
    ('三世叵得·故言无边', '复次，五众，三世',
     '五众三世中不可得——故言无边。'),
    ('四缘遍一切处', '“缘无边”者，所谓',
     '四缘：因缘生有为法、次第缘心心数、缘缘增上缘一切法——一切处时有故无边。'),
    ('四缘虚诳·无为无边', '复次，“缘无边”者，四缘',
     '四缘虚诳无实毕竟空故无边；如法性实际自然无为相故无量无边。'),
    ('观力强作·众生空', '五众无边，是观力',
     '五众无边是观力强作；众生无边一以众多、一以众生空但强为名。'),
    ('无实可趣', '“亦无所趣”者',
     '火定有所趣；众生名无实可趣——如佛说众生名字，法不生灭。'),
    ('难破故广说', '若众生实无，云何',
     '众生实无云何说有边？——佛恒沙劫说众生名字，法不以说故生灭。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('化听之辩', [
        ('问曰：上已说', '为何重问',
         '天子疑须菩提自语相违；答：前叹说难解，今示能听之人——幻听相应。'),
        ('问曰：是化人无心', '无心何听',
         '化人无闻无证，说法何益？——非真令化人听，为令行者于法无著。'),
    ], '答曰：非即使幻化人听'),
    ('胜涅槃之辩', [
        ('问曰：若无法胜涅槃', '胜涅槃之喻',
         '既无胜者何以设喻？——譬喻或实或设；热铁丸直过，智力不减。'),
    ], '答曰：譬喻法，或以实事'),
    ('受者之辩', [
        ('问曰：自上已来', '阿难何故代答',
         '阿难近侍多闻，自谦空慧未熟——有事门则能问答；此问涉事，故许之。'),
        ('问曰：般若波罗蜜无所有', '无所有中何信受',
         '答：不以空分别色——般若无所破，故无人谤为非法。'),
        ('问曰：诸大弟子问是义', '何以答天子',
         '弟子自疑益少，天子发心利深——为天子说，即答弟子。'),
    ], '答曰：诸大弟子已得'),
    ('华台之辩', [
        ('问曰：华台端严', '花台谁力',
         '答：诸天福德自在，小能为大；或言佛神力显般若因少果大。'),
    ], '答曰：是诸天力'),
    ('神力之辩', [
        ('问曰：佛、舍利弗', '何以问何处求',
         '答：不问般若体，问言说读诵事——须菩提乐说空，故当于其品中求。'),
        ('问曰：佛处处说', '何不于佛品求',
         '帝释意：除佛谁能善说？然佛随机三种说般若，无定相故推须菩提。'),
        ('问曰：“无受相”与“如”', '无受与如何异',
         '答：实相异名——不可著名无受，戏论不能坏名如；空中离空俱不可得。'),
    ], '答曰：诸法实相，亦名'),
    ('如来之辩', [
        ('问曰：如来用眼', '用眼知见何咎',
         '答：能见是眼非如来；未取色时云何知用是眼？亦可用耳见！'),
        ('问曰：如来用智慧', '何以不取余根',
         '难者补义：以智慧知眼能见故用眼。答：知亦五众——用知知眼，复何知此知？'),
        ('问曰：如来用知知眼', '知知无穷',
         '若以如来知如来则无穷；知相无常，无常则无后世。'),
        ('问曰：应以五众因缘', '五求俱不可得',
         '因五众有如来则无自性；五求不得故戏论说有，断戏论则无。'),
        ('问曰：此中何以但说二事', '何以但说二事',
         '略说摄五事；二十种我见不一时起，会中或起此二。'),
        ('问曰：若如即是法相', '如即法相何重说',
         '触火无愠、执火则怒——法相自尔，重说为遣惊疑。'),
    ], '答曰：行者既到五众如'),
    ('三赞之辩', [
        ('问曰：释提桓因是须陀洹', '帝释何能问',
         '须菩提阿罗汉犹为菩萨问；帝释天主利智怜生，问般若亦尔。'),
        ('问曰：“无边”中何以', '无边何广说',
         '众生执最难破——破众生相，余一切易破，故广说。'),
    ], '答曰：以众生因缘故'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：是化人无心',
    '问曰：如来用眼', '问曰：如来用智慧', '问曰：如来用知知眼',
    '问曰：应以五众因缘',
}

# 本卷无本生叙事（诸喻皆论中设喻），故事区间留空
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

    # —— 卷内定位：六组【经】/【论】标记 + 卷中换题 ——
    jing_mk = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【经】']
    lun_mk  = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【论】']
    assert len(jing_mk) == 6 and len(lun_mk) == 6, f'经论标记数异常: {len(jing_mk)}/{len(lun_mk)}'
    i_cap2  = find(blocks, '大智度论释散华品第二十九')
    i_end   = len(blocks) - 1
    assert blocks[i_end]['orig'].strip() == '大智度论卷第五十五', blocks[i_end]['orig'][:30]

    chain_idx = [find(blocks, a) for _, a, _ in CHAIN]
    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, k + 1))
    round_spans.sort(key=lambda r: r[0])

    # 小问卡：每个以「问曰」起头的回合首块
    qcard_set = {r[0] for r in round_spans if blocks[r[0]]['orig'].startswith('问曰：')}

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
            if o.startswith('大智度论释') or o.strip() == '大智度论卷第五十五':
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i in qcard_set and b['orig'].startswith('问曰：'):
                H.append(qcard_html(b))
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
        ('sec-1', '壹', '幻人听法 · 谁应听深般若', '经文 · 幻人听法品', jing_mk[0], lun_mk[0] - 1,
         '天子问谁堪听法，须菩提答「如幻化人听法」；由众生、五众一路说到佛道如幻，最后惊出全卷第一问：涅槃亦如幻耶？'),
        ('sec-2', '贰', '幻听之辩', '论释 · 龙树', lun_mk[0], jing_mk[1] - 1,
         '龙树释「幻听」：幻人无心何用说法？——非令化人听，为令行者于法无著；涅槃从虚妄出、属因缘故空，般若如热铁丸直过无碍。'),
        ('sec-3', '叁', '谁当受者', '经文 · 幻人听法品', jing_mk[1], lun_mk[1] - 1,
         '般若甚深，谁当受持？阿难举四种人；须菩提更进一层：般若中无法可说，受人亦不可得。'),
        ('sec-4', '肆', '信受之辩', '论释 · 龙树', lun_mk[1], i_cap2 - 1,
         '四种信受人如何立得住？阿难何故代答、无所有中云何不谤、答弟子何以向天子说——三问三答，收在「法空又众生空，无说无听」。'),
        ('sec-5', '伍', '散华供养 · 化华非生华', '经文 · 散华品', i_cap2, lun_mk[2] - 1,
         '换题《散华品》：诸天化华散佛与般若，须菩提一眼道破——心树生华，非树生华。'),
        ('sec-6', '陆', '非生华之辩', '论释 · 龙树', lun_mk[2], jing_mk[3] - 1,
         '化华公案层层深入：非生不名华，一法空则一切法空，假名实相二谛安立——时雨三喻释法雨。'),
        ('sec-7', '柒', '不坏假名 · 学即无学', '经文 · 散华品', jing_mk[3], lun_mk[3] - 1,
         '佛印可「不坏假名而说实相」；须菩提展转成立：学即无学，不受不灭，八不结归——无所学而能到一切种智。'),
        ('sec-8', '捌', '假名之辩 · 不增不减', '论释 · 龙树', lun_mk[3], jing_mk[4] - 1,
         '佛何以赞弟子？乘马之喻、大海火珠之喻——不增不减皆是破著，内外空摄一切法空。'),
        ('sec-9', '玖', '何处求般若', '经文 · 散华品', jing_mk[4], lun_mk[4] - 1,
         '般若当于何处求？佛神力出处何在？——不应色中求，不应离色求；一相无相，无所有不可得。'),
        ('sec-10', '拾', '如来之辩 · 五众非如来', '论释 · 龙树', lun_mk[4], jing_mk[5] - 1,
         '本卷最长论段：无受相与如、十四无记、二种如来；「五众非如来」五种求连环攻防——离戏论求如来，则见如来。'),
        ('sec-11', '拾壹', '三种赞 · 大无量无边', '经文 · 散华品', jing_mk[5], lun_mk[5] - 1,
         '帝释三赞般若：大、无量、无边——色大三际叵得，色量虚空叵得，众生假名无边。'),
        ('sec-12', '拾贰', '三赞之辩 · 帝释问般若', '论释 · 龙树', lun_mk[5], i_end,
         '帝释是须陀洹，何能问深般若？四缘遍一切处故缘无边；众生执最难破，故「无边」广说。'),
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
HERE = 55  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十五</b>（幻人听法品 · 散华品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷五十五</b>，含两品：<b>幻人听法品</b>与<b>散华品</b>。主题只有一句话：<b>般若甚深，谁来听？怎么学？</b>须菩提的答案惊世骇俗——如幻化人听法；佛道如幻、涅槃如幻。下半卷借「化华」公案把「不生」铺到万法，收在帝释三赞：大、无量、无边。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>（须菩提与天子、帝释、舍利弗的现场对话）；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进。<span class="fu-demo">复次</span>表示再补充一条理由。先读经把握对话，再读论看攻防。</p>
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
    <p>① 两品经文连读（15 分钟）→ ② 精读「<b>不二不别</b>」与「<b>不坏假名</b>」两段经 → ③ 论释选读四个譬喻：热铁丸、乘马、大海火珠、宝山求宝 → ④ 回合区扫领读，专攻「<b>如来之辩</b>」五种求。</p>
  </div>
</div>
</details></details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">幻人听法</div><div class="sub">无闻无听无知无证</div><div class="tap">点击展开</div></div>
    <div class="back">天子问谁堪听法，须菩提答「如幻化人听法」：不是真让化人来听，而是令行者于一切法用心无所著。佛道如幻、涅槃如幻——幻梦与涅槃不二不别。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不坏假名而说实相</div><div class="sub">假名是俗谛，实相是第一义</div><div class="tap">点击展开</div></div>
    <div class="back">圣人知名字是俗谛、实相是第一义谛；有所说随顺凡夫，第一义中无彼此亦无诤。实相「无坏不坏」，须菩提所说亦无坏不坏——说而无说。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">五种求如来俱不可得</div><div class="sub">即、离、合、依、有</div><div class="tap">点击展开</div></div>
    <div class="back">即五众非如来（生灭相），离五众非如来（无知觉），五众不在如来中，如来不在五众中，如来不有五众——戏论故说有如来，断戏论故无；如来相即一切法相，即毕竟空相。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="我说佛道如幻如梦，涅槃亦如幻如梦；若有法胜涅槃者，我说亦复如幻如梦——幻梦与涅槃不二不别。"><b>问一</b>天子问「涅槃亦复如幻如梦耶」，须菩提如何答？</div>
  <div class="qz" data-a="不见色生灭、受与不受、垢净、增减——色色性空故；不生不灭、不受不舍、不垢不净、不合不散、不增不减，能到一切种智——无所学、无所到故。"><b>问二</b>「不受不灭学，云何能到一切种智」？</div>
  <div class="qz" data-a="如须菩提是阿罗汉犹问菩萨事——为利益菩萨、怜愍众生；帝释是天主、有利智慧、怜愍众生故问。或言百亿帝释，《中阿含》得须陀洹者是异时帝释，今者是大菩萨。"><b>问三</b>帝释是须陀洹人，云何能问深般若？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十六「顾视品」</b>　须菩提所说甚深，诸天子心念：是谁堪受？帝释三反顾视舍利弗——一场关于「般若中无有法可说可受」的余响，将在下一卷展开。
</div>
</section></section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 幻人听法 · 经</a>
  <a class="ol-sec" href="#sec-2">贰 幻听之辩</a>
  <a class="ol-sec" href="#sec-3">叁 谁当受者 · 经</a>
  <a class="ol-sec" href="#sec-4">肆 信受之辩</a>
  <a class="ol-sec" href="#sec-5">伍 散华供养 · 经</a>
  <a class="ol-sec" href="#sec-6">陆 非生华之辩</a>
  <a class="ol-sec" href="#sec-7">柒 不坏假名 · 经</a>
  <a class="ol-sec" href="#sec-8">捌 假名之辩</a>
  <a class="ol-sec" href="#sec-9">玖 何处求般若 · 经</a>
  <a class="ol-sec" href="#sec-10">拾 如来之辩</a>
  <a class="ol-sec" href="#sec-11">拾壹 三种赞 · 经</a>
  <a class="ol-sec" href="#sec-12">拾贰 三赞之辩</a>
  OL_CHAIN
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/55.md 双语对勘版与 split/55.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十五</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d55-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d55-trans')}catch(e){}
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
</html></html>'''

HTML_HEAD = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>大智度论 · 卷五十五 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第五十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">幻人听法 — 涅槃亦如幻 — 散华供养 — 不坏假名而说实相 — 五种求如来 — 大·无量·无边三赞</div>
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
