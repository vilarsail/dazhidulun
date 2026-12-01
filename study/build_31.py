#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷三十一 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、find_from、qcard 链号轨。
 本卷单一【经】/【论】对、无「◎【经】」同块；段首「◎」（散空条目）
 在 seg 渲染时剥除。）

用法（在项目根目录运行）：
    python3 study/build_31.py split/31.md split/31.notes.md study/31.html

数据：
    split/31.md        原文＋白话逐段对照
    split/31.notes.md  ① 术语　释义……（35 条，本卷实际 35 条）
输出：
    study/31.html      单文件自包含教学页（一卷一页）

卷三十一结构（通读 split/31.md 后手工标注；释初品中十八空义第四十八，
一整卷释「十八空」）：
    章壹   内空·外空·内外空——内六入外六入十二入俱无我我所；何以但
           说十八（应病投药·法门定数）；般若与十八空异而一（实相与观
           门·二分方便门）；四念处十二观实修（观身不净·观受苦·观心
           无常·观法无我）；内外相待无定法；身心之辩三回合（身足之
           喻·㲲依缕喻·佛经实有内外法？）；众生空与法空二门（狱喻）
    章贰   空空·大空·第一义空——空空以空舍空（药喻·健儿喻）；大空
           （方空之辩四回合：俗谛有第一义破）；第一义空实相亦空·涅槃
           空（有余无余·缚解喻）
    章叁   有为空·无为空·毕竟空——相待而空；无为空与邪见何异；毕竟
           空之辩六回合（大可畏·一法实·因缘不空·化主·牢固物·无常
           是空之初门）；七日喻（缘）
    章肆   无始空·散空·性空·自相空——无始空中道（一劫集血喻·方便
           说·有始大惑无始为胜）；散空（辐辋车喻·小儿聚土喻）；性空
           （水性自冷喻·总性别性皆空）；自相空（性相之辨·四相列因缘）
    章伍   一切法空·不可得空·后三空——一切法种种门（蚕丝自缠喻·
           一切法空之辩六回合：各住其相·圣智是实·空亦是实·三藏多说
           无常·有业果报）；不可得空断疑怖（乃至涅槃不可得·师子喻）；
           后三空生灭二门一时俱破

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 他宗问难判定：实有内外法之难（身心之辩三回合）、空若是法何所破、
    方空之难、涅槃空云何入涅槃、无为空与邪见何异、毕竟空之辩六回合、
    无始之难四回合、散空但破假名难、性空引经难、一切法空之辩六回合、
    不可得前后相违难等标「问难」；其余「云何／何以」释经问为论主设问；
  · 七日喻（劫尽七日出）与小儿聚土喻标「缘」；蚕丝喻一行短喻不标；
  · 四组嵌套攻防：身心之辩（3）·方空之辩（4）·毕竟空之辩（6）·
    一切法空之辩（6），共 19 回合；
  · 本卷段首「◎」（散空条目）在渲染时剥除，不占正文。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT_PATH = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '31.md')
    NOTES = os.path.join(BASE, 'split', '31.notes.md')
    OUT_PATH = os.path.join(BASE, 'study', '31.html')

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

# ---------------- 2. 语义标注层 ◆ 卷三十一（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：内空·外空·内外空（32 目，含身心之辩三回合）——
CHAIN1 = [
    ('内空', '内空者，内法',
     '内六入（眼耳鼻舌身意）中无我、无我所、无内法——观内身三十六不净破净颠倒。'),
    ('外空', '外空者，外法',
     '外六入（色声香味触法）中无我、无我所、无外法——观所著外色亦如己身。'),
    ('内外空', '内外空者，内外法',
     '十二入中俱无我无我所——俱观内外不净一等无异，破偏执内净或外净。'),
    ('问：何以但说十八', '问曰：诸法无量，空随法故',
     '本卷总问：略应一空、广应无量，何以十八？——答见下二目。'),
    ('答：应病投药·法门定数', '答曰：若略说则事不周',
     '如服药应病投药令不增减；若说十若说十五俱亦有疑；善恶法门皆有定数——十八不多不少。'),
    ('问：般若与十八空一异', '问曰：般若波罗蜜空、十八空',
     '般若空与十八空是一是异？——答：异在实相与观门，一同为无所有舍离不著。'),
    ('答：二分方便门', '答曰：有因缘故言异',
     '般若名诸法实相灭一切观，十八空是十八种观令诸法空；欲得大先学小方便门——住是门能得十八空。'),
    ('问：云何学般若住三空', '问曰：行者云何学般若波罗蜜时',
     '落到实修：以四念处十二种观住内空外空内外空。'),
    ('答：四颠倒·四念处', '答曰：世间有四颠倒',
     '不净中净倒、苦中乐倒、无常中常倒、无我中我倒——修四念处十二观以破。'),
    ('观身：内外不净', '行者思惟：“知内外身俱实不净',
     '知内外身俱实不净而惑者爱着——身为大苦，愚以为乐。'),
    ('问：三受云何观内受', '问曰：三受皆外入所摄',
     '受既属外入，云何观「内受」？'),
    ('答：内外乐三对', '答曰：六尘初与六情和合生乐',
     '外乐内乐、内缘外缘、五识意识乐——三对分别。'),
    ('观受：乐实不可得', '复次，行者思惟',
     '内乐从苦因缘生、乐无厌足故苦；疥搔向火喻；大河水投一合盐喻；乐不定故或此乐彼苦——观三受心则舍离。'),
    ('观心：心受苦乐', '行者作是念：“若乐即是苦',
     '若乐即是苦，谁受是苦？——知心受；观心无常生住灭相，染瞋痴散缚各各异相。'),
    ('问：心是内入，云何外心', '问曰：心是内入摄，云何为外心', ''),
    ('答：内外心三分别', '答曰：观内身名为内心',
     '观内外身、缘内外法、五识缘外意识能分别——三对分别。'),
    ('求我不可得', '行者心意转异，知身为不净相',
     '结使未断或生吾我——若心无常谁知是心？心为属谁？于五众中求我不可得。'),
    ('问：法是外入，云何内法', '问曰：法是外入摄，云何为内法', ''),
    ('答：四念处相应空三昧', '答曰：内法名为内心相应想众',
     '内法＝内心相应想行众；总观身受心及想行为法念处——四念处内观相应空三昧名内空。'),
    ('问：三昧力故空，抑法自空', '问曰：是空，为是三昧力故空',
     '——答：三昧力故空：空三昧缘身受心法不得我、我所，故名为空。'),
    ('问：四念处何以异观', '问曰：四念处空法，皆应观无常',
     '四法皆应观无常苦空无我，何以身观不净、受观苦？——答：对治偏重：身多净倒、受多乐倒、心多常倒、法多我倒。'),
    ('内外相待无定法', '复次，内、外空者，无有内、外定法',
     '彼以为外我以为内——随人所系所著名内外；和合生故无自性，因缘中无余处亦无。'),
    ('辩：实有内外法？（身喻）', '问曰：内、外法定有，云何言无',
     '难：手足和合有身、梁椽和合有屋——实有内外法。答：足若不异身，头应是足，甚为可笑！'),
    ('辩：身依足住？（㲲依缕喻）', '问曰：若足与身不异者，有如是过',
     '难：纵异于足，身应依足住如众缕生㲲。答：身于足等分中具有？分有？——一不为多、多不为一，两俱有过。'),
    ('辩：佛经实有内外法？', '问曰：破身、舍等是为破一、破异',
     '难：破一异是破外道经，佛经实说内六情外六尘。答：内外法和合假有名字——亦如身、如舍。'),
    ('众生空与法空', '复次，略说有二种空',
     '小乘钝根为说众生空，大乘利根为说法空——即时知世间常空如涅槃。'),
    ('大乘说内外相空', '大乘说：内法中无内法相',
     '般若说色色相空、眼眼相空——说自相空即法体空。'),
    ('问：二种说孰实', '问曰：此二种说内、外空，何者是实',
     '——答：二皆是实，对机不同：闭狱桎梏与穿墙出狱二喻。'),
    ('答：二皆是实·狱喻', '答曰：二皆是实',
     '声闻但破吾我因缘如破坏桎梏；菩萨兼破法爱如盗穿墙壁——畏怖与无怖二种出狱。'),
    ('问：大乘何方便破诸法', '问曰：大乘有何方便能破坏诸法',
     '——答见下二目：观生灭展转无实。'),
    ('答：色如泡沫·生灭展转', '答曰：佛说：“色从种种因缘生',
     '色从因缘生无坚实如水泡沫；生相无用、故相初有——诸法若有终归于无，着屐故喻。'),
    ('收束三空', '以众生颠倒，着内六情故',
     '破着内六情之颠倒名为内空——外空内外空亦如是。'),
]

# —— 章贰链：空空·大空·第一义空（15 目，含方空之辩四回合）——
CHAIN2 = [
    ('空空：以空舍空', '“空空”者，以空破内空',
     '以空破内空外空内外空——如药破病已药亦应出；先以法空破内外法，复以此空破三空。'),
    ('问：空与空空何异', '问曰：空与空空有何等异',
     '——答：空破五受众，空空破空。'),
    ('问：空若是法，何所破', '问曰：空若是法，空为已破',
     '两难。答：空破一切法唯有空在，空亦应舍——如健儿破一切贼，更有人能破此健儿。'),
    ('大空：声闻法空·十方相空', '“大空”者，声闻法中',
     '声闻法中以法空为大空（杂阿含大空经）；摩诃衍以十方相空为大空。'),
    ('辩：十方空何以名大', '问曰：十方空，何以名为大空',
     '答：东方无边、一切处有、遍一切色、常有、益世间——大能破故名大空。'),
    ('辩：佛法无方，何以言有方', '问曰：若佛法中无方',
     '难：三无为所不摄，何以引「有方是常是无为」？答：声闻论议中无方；摩诃衍俗谛故有——如五众假名众生。'),
    ('辩：方既俗有，云何可破', '问曰：方若如是，云何可破',
     '答：俗谛有故不堕断灭，第一义破故不堕常——略说大空义。'),
    ('辩：第一义空何以不言大', '问曰：第一义空亦能破无作法',
     '答：前已得大名；出世间以涅槃为大、世间以方为大——破缘东方国土堕边见之大邪见，故名大空。'),
    ('第一义空：实相亦空', '“第一义空”者',
     '第一义名诸法实相不破不坏——实相亦空：无受无著故。'),
    ('涅槃空是第一义空', '复次，诸法中第一法，名为涅槃',
     '涅槃为诸法中第一法——涅槃中亦无涅槃相，涅槃空是第一义空。'),
    ('问：涅槃空云何乘三乘', '问曰：若涅槃空无相',
     '涅槃空无相，云何圣人乘三乘入涅槃？——答：有涅槃，是第一宝无上法。'),
    ('答：有余无余涅槃', '答曰：有涅槃，是第一宝',
     '爱等烦恼断名有余涅槃；今世五众尽不复受名无余涅槃。'),
    ('破着涅槃戏论', '不得言“涅槃无”',
     '众生着涅槃音声作戏论若有若无——以破着故说涅槃空；破凡夫所著，不破圣人所得。'),
    ('缚解喻', '复次，爱等诸烦恼，假名为缚',
     '烦恼假名为缚、解缚得解脱即名涅槃——如人被械得脱，更问何者是解脱，则为戏论。'),
    ('收束第一义空', '复次，一切法不离第一义',
     '能使诸法实相空，是名第一义空。'),
]

# —— 章叁链：有为空·无为空·毕竟空（22 目，含毕竟空之辩六回合）——
CHAIN3 = [
    ('有为空·无为空总说', '“有为空”、“无为空”者',
     '有为＝因缘和合生（五众十二入十八界）；无为＝无因缘常不生灭如虚空——有为法二因缘故空。'),
    ('问：云何言有为法相空', '问曰：我、我所及常相不可得故应空',
     '我我所常相不可得故应空，云何言有为法相亦空？——答：无众生则法无所依，无住时不可知故法亦空。'),
    ('问：常空是众生空抑法空', '问曰：有为法中，常相不可得',
     '——答：二师异说：我心颠倒常空入众生空；执心意识是常者常空入法空。'),
    ('有为无为实相', '复次，有为法、无为法空者',
     '观有为无为实相无有作者，从忆想分别生——不在内不在外不在两中间；圣人不缘有为得道。'),
    ('离有为无无为', '复次，离有为则无无为',
     '有为实相即是无为；有为相生灭住异——集谛尽谛；得实相不堕四相。'),
    ('问：何以合说二空', '问曰：前五空皆别说',
     '有为无为相待而有，二法摄一切法——故合说。'),
    ('问：无为云何空', '问曰：有为法因缘和合生，无自性故空',
     '无为非因缘生常若虚空，云何空？——答：有为实相即无为，二事不异故。'),
    ('着无为生结使', '复次，有人闻有为法过罪，而着无为法',
     '阿毗昙八十九使有为缘、六无为缘——无为缘使（疑邪见无明）起不善业堕三恶道，故说无为法空。'),
    ('问：无为空与邪见何异', '问曰：若云无为法空，与邪见何异',
     '——答：邪见定无涅槃；无为空破取涅槃相。舍有为着无为，无为即成有为。'),
    ('毕竟空：无有遗余', '“毕竟空”者，以有为空、无为空破诸法',
     '有为空无为空破诸法令无遗余——如漏尽阿罗汉名毕竟清净；毕竟贵喻：从本已来无一定实不空者。'),
    ('破天造冥初微尘', '有人言：“今虽空，最初不空',
     '天造物始、冥初微尘说皆空——果无常因亦无常；三世中无有一法定实不空。'),
    ('辩：毕竟空大可畏', '问曰：若三世都空',
     '难：乃至无涅槃，依止何处？答：着吾我者以为畏——无我无我所是凡夫大惊怖处；涅槃名爱着断，云何于涅槃求舍离。'),
    ('辩：必应有一法实', '问曰：一切法毕竟空，是事不然',
     '难：若无一法实，亦不应有诸虚妄。答：若有为有为空中已破，若无为无为空中亦破——毕竟空亦空，无虚实相待。'),
    ('辩：因缘不应空', '问曰：诸法不尽空，何以故',
     '难：舍空而梁椽不应空。答：因缘亦空，父子相待——父生子故名父。'),
    ('最后因缘无所依止', '复次，最后因缘，无所依止故',
     '地依水水依风风依虚空，虚空无所依止——本无所依，末亦无所依。'),
    ('辩：化主不应空', '问曰：不然，诸法应有根本',
     '难：神通变化所化虽虚而化主不空。答：圣人见化主复从前世业缘和合生——化主亦不可得。'),
    ('辩：牢固物不应空', '问曰：诸不牢固者，不实故应空',
     '难：大地须弥大海日月金刚实法不应空。答：坚固不定——帝释执金刚如人捉杖；有为不实、无为云何实？'),
    ('缘：七日喻经', '如佛说《七日喻经》',
     '劫尽七日出，药草树木山河须弥悉皆焦枯，乃至三千大千世界无复灰炭——如此大事唯眼见者能信。'),
    ('辩：自语相违（无常事）', '问曰：汝说毕竟空，何以说无常事',
     '难：毕竟空今即是空，无常今有后空。答：无常是空之初门——谛了无常诸法则空，心生厌离。'),
    ('毕竟空是真空·二种众生', '复次，毕竟空是为真空',
     '爱多者为说所著无常生苦；见多者直说毕竟空；有所说皆是可破——见主亦空。'),
    ('圣法从因缘生', '汝言：“圣人所得法应实”者',
     '圣法能灭三毒而亦从因缘和合生；无漏从有漏缘生——有为实相即无为，毕竟不可得。'),
]

# —— 章肆链：无始空·散空·性空·自相空（34 目）——
CHAIN4 = [
    ('无始空：众生法皆无始', '“无始空”者，世间若众生、若法',
     '今生从前世有，展转无有众生始；法亦如是——若先生后死则不应中说死。'),
    ('问：破无始岂堕有始', '问曰：无始是实不应破',
     '破无始岂不还堕有始见？——答：如救人于火不应着深水中——是则行于中道。'),
    ('问：云何破无始', '问曰：云何破无始',
     '以无穷故：无穷则无后、无后则无中；无始则破一切智人——取一异相展转推求，始不可得则生无始见，是见虚妄。'),
    ('问：佛说本际不可得', '问曰：若尔者，佛何以说：“众生往来生死',
     '佛既说「本际不可得」，何以复破无始？——答：令众生知久远生死为大苦，生厌患心。'),
    ('缘：一劫集血喻', '如《经》说：“一人在世间',
     '一劫被害集血多于海水、啼泣饮乳、积骨过毗浮罗山——为度众生令生厌心故说无始，非实有。'),
    ('问：无始非实云何度人', '问曰：若无始非实法，云何以度人',
     '——答：实法中无度人；佛以方便力说无始，无著心说故受者亦得无著；宿命智见相续是时为实，慧眼见毕竟空。'),
    ('问：何以但破无始', '问曰：有始法亦是邪见，应当破',
     '有始亦是邪见，何以但说破无始？——答：有始是大惑：初身无罪福因缘生；无始起慈悲及正见因缘。'),
    ('答：有始大惑·无始为胜', '答曰：有始是大惑',
     '有始见虽破无始不能毕竟破；无始能毕竟破有始——如善毕竟破恶，故无始为胜。'),
    ('散空：散名别离相', '“散空”者，“散”名别离相',
     '车以辐辋辕毂合而成车，离散则失车名；五众和合故名为人，离散则人不可得。'),
    ('问：但破假名不破色', '问曰：若如是说，但破假名而不破色',
     '散辐辋可破车名不破辐辋——散空岂只破人不破五众？——答：色亦是假名，和合微尘假名为色。'),
    ('问：可见色云何散', '问曰：我不受微尘，今以可见者为色',
     '以可见者为实有，云何散空？——答：四大和合生出可见色亦是假名，如四方风扇水生沫聚。'),
    ('色离散不可得', '复次，是色以香、味、触及四大和合',
     '色以香味触四大和合故可见——以智分别各各离散，色不可得。'),
    ('问：四众无色云何散', '问曰：色假名故可散，四众无色',
     '四阴亦是假名，生老住无常观故散而为空；心随所缘缘灭则灭——经说色众破坏散灭，是名散空。'),
    ('缘：小儿聚土喻', '复次，譬如小儿，聚土为台殿',
     '小儿聚土为台殿城郭爱着守护，日暮将归其心舍离，蹋坏散灭——凡夫未离欲着五欲亦如是。'),
    ('莫逐名字', '复次，诸法合集故，各有名字',
     '凡夫随逐名字生颠倒染着——佛令观其实莫逐名字，有无皆空（迦旃延经）。'),
    ('性空：水性自冷喻', '“性空”者，诸法性常空',
     '诸法性常空，假业相续似若不空——如水性自冷假火故热，止火停久水则还冷。'),
    ('问：经说我所空云何证性空', '问曰：此《经》说：“我、我所空。”',
     '经说我我所空是众生空，云何证性空？——答：性空有二种：十二入中无我我所（声闻论）、十二入相自空（摩诃衍）。'),
    ('无我自然得法空', '复次，若无我、无我所，自然得法空',
     '人多着我我所故佛但说无我——我我所尚不着，何况余法。'),
    ('性名自有不待因缘', '复次，“性”名自有，不待因缘',
     '待因缘则是作法不名为性——诸法皆从因缘生故无性。'),
    ('问：毕竟空与性空何异', '问曰：毕竟空无所有，则是性空',
     '重说何以？——答：毕竟空＝无有遗余；性空＝本来常尔（水性冷喻）。'),
    ('性空多菩萨行', '复次，诸法毕竟空，何以故',
     '性空多有因缘和合无实性——多是菩萨所行；毕竟空三世清净——多是诸佛所行。'),
    ('总性别性', '复次，一切诸法性有二种',
     '总性：无常苦空无我无生灭来去；别性：火热性水湿性等——如是诸性皆空。'),
    ('苦性空性不可得', '复次，苦性亦不可得',
     '苦实有则不应生染着；空相亦不可得——若空实则无罪福无今世后世。'),
    ('无我性无生灭性亦不实', '复次，若无我者，则无缚无解',
     '无我性尚不可得何况我性；无生灭性若实堕常见；如火假二法和合——总别性无故名性空。'),
    ('性空从本已来空', '复次，性空者，从本已来空',
     '世人谓虚妄不久者是空、须弥金刚圣所知为实——佛断此疑；有为性三相无为性亦三相，性不可得名性空。'),
    ('自相空：总相别相', '“自相空”者，一切法有二种相',
     '一切法有总相（无常等）别相（地坚火热）——二相空故名相空。'),
    ('问：何等总相别相', '问曰：何等是总相？何等是别相',
     '——答：总相如无常等；别相如地坚相火热相。'),
    ('问：性相何异', '问曰：先已说“性”，今说“相”',
     '——答：或言无异（说性即说相）；或言性言其体、相言可识。'),
    ('性相差别收束', '有人言：“性、相小有差别',
     '释子受持禁戒是性、剃发染衣是相；梵志受法是性、顶有周罗是相——内外远近初后差别；是诸相皆空。'),
    ('四相列因缘', '如说一切有为法，皆是无常相',
     '无常相·苦相·空相·无我相逐条列因缘；别相地坚火热水湿风动——一一相皆假名安立。'),
    ('问：何以说自相空', '问曰：何以不但说相空而说自相空',
     '——答：若说相空不说法体空；说自相空即法体空。'),
    ('和合展转皆空', '复次，众法和合，故一法生',
     '一法空则一一法皆空，和合因缘法展转亦空——故名自相空。'),
    ('问：法空云何复有所说', '问曰：若一切法各各自相空，云何复有所说',
     '——答：众生颠倒着一相异相总相别相，为断是故而有所说。'),
]

# —— 章伍链：一切法空·不可得空·后三空（27 目，含一切法空之辩六回合）——
CHAIN5 = [
    ('一切法空：种种门', '“一切法空”者，一切法名五众',
     '五众十二入十八界摄入有相知相识相缘相增上相因果相总别相——种种门皆空。'),
    ('问：云何一切法有相', '问曰：云何一切法有相',
     '一切法有好有丑有内有外，从心生故名有；无法遮有故亦名有相。'),
    ('知相·识相·缘相', '知相者，苦法智、苦比智能知苦谛',
     '苦集灭道四谛智知相；六识知六尘识相；识及相应法能缘色声香味触法缘相。'),
    ('增上相·因果相', '增上相者，一切有为法，各各增上',
     '有为法各各增上、无为亦有增上；因果相总别相——二法门摄一切法。'),
    ('辩：皆空何以立名', '问曰：若皆空者，何以说一切法种种名字',
     '答：凡夫无明取相生烦恼起业入道受身——如蚕出丝自缠自裹；圣人说其着处。'),
    ('圣人说其着处', '圣人清净智慧力故',
     '圣人分别一切法本末皆空，欲度众生说其着处——汝但以无明生五众自作自着。'),
    ('辩：诸法各住其相', '问曰：汝言一切法空，是事不然',
     '难：地坚水湿火热风动心识慧知各各自住。答：相不定——酥蜜胶蜡与火合转湿相；未来相不至现在；无为无相故实无。'),
    ('辩：圣智所知是实', '问曰：应实有法不空，所以者何',
     '难：凡夫虚妄圣智是实，不可依虚妄舍虚妄。答：为破凡夫故名圣智——离凡夫法更无圣法，如无病则无药。'),
    ('圣人不取相', '复次，圣人于诸法不取相亦不着',
     '圣人用而不取相故无定相；若法不悉空，不应说不戏论为智人相。'),
    ('辩：空亦是实', '问曰：若一切法空，即亦是实',
     '难：一切法空即真实，云何言无实？——答：假令有法已入一切法中破；若无法不应致难。'),
    ('辩：三藏多说无常', '问曰：若一切法空是真实者，佛三藏中',
     '难：三藏何以多说无常苦空无我？答：我是一切诸烦恼根本——破我及我所即入空义。'),
    ('戏论者说诸法空', '复次，众生虽闻佛说无常、苦、空、无我',
     '虽闻无常苦空而戏论诸法——为是人直说诸法空，无我无我所即入空义。'),
    ('辩：有业果则不空', '问曰：佛何以说“有业有果报”',
     '答：佛说法二种：为着常者说无作者，为着断灭者说业果——破二边不堕断常。'),
    ('五众相续受果报', '此五众能起业而不至后世',
     '今世五众起业不至后世，因缘相续生五众受果报——如母服药儿病得差。'),
    ('着法者说空', '复次，有人求诸法相着一法',
     '着一法若有若无若常无常——自法生爱他法生恚起恶业，为是人故说诸法空。'),
    ('三种根器', '复次，众生有二种：一者、着世间',
     '着世间者说无常苦空；求出世上中下：上根说六波罗蜜及法空、中根辟支佛道、下根声闻道——鹿被毒箭一向求脱喻。'),
    ('先尼梵志·三经证', '或有利根梵志，求诸法实相',
     '先尼梵志不说五众是实亦不说离五众是实；杂阿含大空经、罗陀经、筏喻经——三藏处处说法空。'),
    ('不可得空', '“不可得空”者',
     '二师说：众界入中我法常法不可得；诸因缘中求法不可得——如五指中拳不可得。'),
    ('问：智力少抑实无', '问曰：何以故名不可得空',
     '为智力少故不可得？为实无故不可得？——答：诸法实无故不可得，非智力少。'),
    ('问：与毕竟空何异', '问曰：若尔者，与毕竟空、自相空无异',
     '重说何以？——答：闻诸空都无所有心怀怖畏生疑，为断疑怖故说不可得空。'),
    ('问：何事不可得', '问曰：何事不可得',
     '——答：一切法乃至无余涅槃不可得；三毒四流乃至十恶都不可得。'),
    ('诸弊恶垢结不可得', '复次，行者得是不可得空',
     '得是不可得空故三毒四缚五盖六爱七使八邪九结十恶皆不可得。'),
    ('问：得何等利', '问曰：若尔者，行是不可得空，得何等法利',
     '——答：得戒定慧四沙门果乃至十无学法；得般若波罗蜜则入菩萨位。'),
    ('问：上言不可得今何言得', '问曰：上言“一切法乃至涅槃不可得”',
     '前后相违？——答：皆助不可得空故亦名不可得；无受无著、第一义谛故名不可得。'),
    ('师子喻收束', '圣人虽得诸功德，入无余涅槃故',
     '圣人得而不以为得，凡夫以为大得——如师子有所作不自以为奇，余人见以为希有。'),
    ('后三空总说', '“无法空”、“有法空”、“无法有法空”',
     '无法空＝法已灭归无；有法空＝诸法因缘和合生故无有法；无法有法空＝二相俱不可得。'),
    ('生灭二门', '复次，行者观诸法：生、灭',
     '生门生喜灭门生忧——观生法空灭喜心、观灭法空灭忧心；生无所得灭无所失。'),
    ('初三后三俱破', '复次，十八空中：初三空，破一切法',
     '初三空破一切法；后三空：有法空破生住时、无法空破灭时、无法有法空生灭一时俱破。'),
    ('三师异说·收束', '复次，有人言：“过去、未来法空',
     '或过去未来名无法空、现在无为名有法空；或无为名无法、有为名有法——是为欲住十八空当学般若。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：四组攻防（身心之辩·方空之辩·毕竟空之辩·一切法空之辩）
ROUND_GROUPS = [
    ('身心之辩', [
        ('问曰：内、外法定有，云何言无', '身喻：和合实有内外法？',
         '答：足若不异身则头应是足，甚为可笑——一异俱有过。'),
        ('问曰：若足与身不异者，有如是过', '身依足住，如㲲依缕？',
         '答：身于足等分中具有？分有？——具有则头中应有足，分有与足分无异；一不为多、多不为一。'),
        ('问曰：破身、舍等是为破一、破异', '佛经实有内外法？',
         '答：破一异是破外道计；佛经内外法和合假有名字——亦如身、如舍。'),
    ], '复次，略说有二种空'),
    ('方空之辩', [
        ('问曰：十方空，何以名为大空', '十方空何以名大？',
         '答：东方无边、一切处有、遍一切色、常有、益世间——大能破故名大空。'),
        ('问曰：若佛法中无方', '佛法无方，何以言有方？',
         '答：是「方」声闻论议中无；摩诃衍以世俗谛故有——如五众和合假名众生。'),
        ('问曰：方若如是，云何可破', '方既俗有，云何可破？',
         '答：俗谛有故不堕断灭，第一义破故不堕常——略说大空义。'),
        ('问曰：第一义空亦能破无作法', '第一义空何以不言大？',
         '答：前已得大名，义实为大——出世间以涅槃为大，世间以方为大。'),
    ], '复次，破大邪见故，名为大空'),
    ('毕竟空之辩', [
        ('问曰：若三世都空', '毕竟空大可畏？',
         '答：着吾我者以为畏——无我无我所是凡夫大惊怖处；涅槃名爱着断，云何于涅槃求舍离。'),
        ('问曰：一切法毕竟空，是事不然', '必应有一法实？',
         '答：若有为有为空中已破，若无为无为空中亦破——毕竟空亦空，无虚实相待。'),
        ('问曰：诸法不尽空，何以故', '因缘不应空？',
         '答：因缘亦空，因缘不定——如父子相待；最后因缘无所依止如虚空。'),
        ('问曰：不然，诸法应有根本', '化主不应空？',
         '答：圣人见化主复从前世业缘和合生——化主亦不可得。'),
        ('问曰：诸不牢固者，不实故应空', '牢固物不应空？',
         '答：坚固不定——帝释执金刚如人捉杖；七日喻劫尽皆焦枯无灰炭。'),
        ('问曰：汝说毕竟空，何以说无常事', '自语相违？',
         '答：无常是空之初门——谛了无常诸法则空，圣人初以四行观世间无常。'),
    ], '复次，毕竟空是为真空'),
    ('一切法空之辩', [
        ('问曰：若皆空者，何以说一切法种种名字', '皆空何以立名？',
         '答：凡夫无明取相生烦恼起业受身——如蚕出丝自缠自裹；圣人说其着处。'),
        ('问曰：汝言一切法空，是事不然', '诸法各住其相？',
         '答：相不定——酥蜜胶蜡与火合转湿相；未来相不至现在；无为无相故实无。'),
        ('问曰：应实有法不空，所以者何', '圣智所知是实？',
         '答：为破凡夫故名圣智——离凡夫法更无圣法，如无病则无药。'),
        ('问曰：若一切法空，即亦是实', '空亦是实？',
         '答：假令有法已入一切法中破；若无法不应致难。'),
        ('问曰：若一切法空是真实者，佛三藏中', '三藏多说无常？',
         '答：我是一切诸烦恼根本——先破我及我所，即入空义。'),
        ('问曰：佛何以说“有业有果报”', '有业果则不空？',
         '答：佛说法二种：为着常者说无作者、为着断灭者说业果——五众相续受报如母服药儿病得差。'),
    ], '复次，众生有二种：一者、着世间'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：内、外法定有，云何言无',           # 身心之辩回合 1（实有内外法）
    '问曰：若足与身不异者，有如是过',         # 回合 2（依住喻）
    '问曰：破身、舍等是为破一、破异',         # 回合 3（佛经实有）
    '问曰：空若是法，空为已破',               # 空空两难
    '问曰：若佛法中无方',                     # 方空之辩回合 2
    '问曰：方若如是，云何可破',               # 回合 3
    '问曰：若涅槃空无相',                     # 涅槃空云何入涅槃
    '问曰：有为法因缘和合生，无自性故空',     # 无为云何空
    '问曰：若云无为法空，与邪见何异',         # 恶取空之难
    '问曰：若三世都空',                       # 毕竟空之辩回合 1
    '问曰：一切法毕竟空，是事不然',           # 回合 2
    '问曰：诸法不尽空，何以故',               # 回合 3
    '问曰：不然，诸法应有根本',               # 回合 4
    '问曰：诸不牢固者，不实故应空',           # 回合 5
    '问曰：汝说毕竟空，何以说无常事',         # 回合 6
    '问曰：无始是实不应破',                   # 破无始岂堕有始
    '问曰：若尔者，佛何以说：“众生往来生死',  # 佛说本际不可得
    '问曰：若无始非实法，云何以度人',         # 非实云何度人
    '问曰：若无始破有始者，有始亦能破无始',   # 互破之难
    '问曰：若如是说，但破假名而不破色',       # 散空但破假名
    '问曰：我不受微尘，今以可见者为色',       # 可见色实有
    '问曰：色假名故可散，四众无色',           # 四众云何散
    '问曰：此《经》说：“我、我所空。”',       # 引经难性空
    '问曰：若一切法各各自相空，云何复有所说', # 空复何言
    '问曰：若皆空者，何以说一切法种种名字',   # 一切法空之辩回合 1
    '问曰：汝言一切法空，是事不然',           # 回合 2
    '问曰：应实有法不空，所以者何',           # 回合 3
    '问曰：若一切法空，即亦是实',             # 回合 4
    '问曰：若一切法空是真实者，佛三藏中',     # 回合 5
    '问曰：佛何以说“有业有果报”',             # 回合 6
    '问曰：上言“一切法乃至涅槃不可得”',       # 不可得前后相违
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如佛说《七日喻经》', '无复灰炭'),           # 劫尽七日喻
    ('复次，譬如小儿，聚土为台殿', '其心舍离'),   # 小儿聚土喻
]
CUES = ()

PREF_LEADS = {}

# 节开篇之问（升级为问卡；回合首问由程序自动加入）
QCARD_ANCHORS = [
    '问曰：诸法无量，空随法故',           # 壹章总问
    '问曰：般若波罗蜜空、十八空',         # 般若一异之问
    '问曰：行者云何学般若波罗蜜时',       # 实修之问
    '问曰：大乘有何方便能破坏诸法',       # 方便之问
]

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

# ---------------- 4. 渲染（与模板一致；qcard 补链号轨；段首「◎」剥除） ----------------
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
    o_raw = b['orig'].lstrip('◎')            # 本卷段首「◎」为条目符，剥除
    o_esc = html.escape(o_raw)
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
        rail = (f'<span class="rail" title="单元 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has_trans}"{chain_attr}>'
            f'{rail}<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard_html(b, ch=None):
    inner = mark_inline(termify(html.escape(b['orig'].lstrip('◎')), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    # 问卡若是某链条单元（节开篇之问），补链号锚点与进度轨，保证侧栏可定位
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="qcard{nan} has-trans"{ch_attr}>{rail}<span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card_html(b):
    inner = termify(html.escape(b['orig'].lstrip('◎')), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 30, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 35 条

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论释初品中十八空')         # 卷首标题
    i_jing   = find_from(blocks, '【经】', 0)                 # 唯一【经】
    i_lun    = find_from(blocks, '【论】', i_jing)            # 唯一【论】
    i_volend = find(blocks, '大智度论卷第三十一')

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
            if o.startswith('◎【经】'):
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                H.append(lemma_card_html({'orig': o[len('◎【经】'):].strip(), 'trans': b['trans']}))
                continue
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
                H.append('<div class="caption">—— 大智度论卷第三十一 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b, cmap.get(i)))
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

    # 大节边界锚点
    i_kong2  = find(blocks, '“空空”者，以空破内空')          # 贰章起点（空空）
    i_youwei = find(blocks, '“有为空”、“无为空”者')          # 叁章起点
    i_wushi  = find(blocks, '“无始空”者，世间若众生、若法')   # 肆章起点
    i_yiqie  = find(blocks, '“一切法空”者，一切法名五众')     # 伍章起点

    # —— 壹 内空·外空·内外空 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>内空 · 外空 · 内外空</h2>
    <span class="meta">三十二目 · 一辩 · 约{chars(0, i_kong2)}千字</span></div>
    <p class="lead">【经】欲住内空乃至无法有法空。【论】内外十二入俱无我我所；<b>何以但说十八</b>——应病投药不多不少；般若与十八空<b>异而一</b>；落到实修：<b>四念处十二观</b>（观身不净·受苦·心无常·法无我）；<b>身心之辩</b>三回合破「实有内外法」；<b>众生空与法空</b>二门（闭狱·穿墙二喻）。</p>''')
    emit_range(0, i_kong2 - 1)
    H.append('</section>')

    # —— 贰 空空·大空·第一义空 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>空空 · 大空 · 第一义空</h2>
    <span class="meta">十五目 · 一辩 · 约{chars(i_kong2, i_youwei)}千字</span></div>
    <p class="lead"><b>空空以空舍空</b>——药破病已药亦出、健儿破贼更有破健儿者；<b>大空</b>俗谛有第一义破（<b>方空之辩</b>四回合）；<b>第一义空</b>实相亦空、涅槃空——有余无余二种，缚解喻收束。</p>''')
    emit_range(i_kong2, i_youwei - 1)
    H.append('</section>')

    # —— 叁 有为空·无为空·毕竟空 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>有为空 · 无为空 · 毕竟空</h2>
    <span class="meta">二十二目 · 一辩 · 约{chars(i_youwei, i_wushi)}千字</span></div>
    <p class="lead">有为无为<b>相待而空</b>（着无为生结使·无为空与邪见何异）；<b>毕竟空之辩</b>六回合——大可畏·一法实·因缘不空·化主·牢固物·<b>无常是空之初门</b>；<b>七日喻</b>劫尽无灰炭收束。</p>''')
    emit_range(i_youwei, i_wushi - 1)
    H.append('</section>')

    # —— 肆 无始空·散空·性空·自相空 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>无始空 · 散空 · 性空 · 自相空</h2>
    <span class="meta">三十四目 · 约{chars(i_wushi, i_yiqie)}千字</span></div>
    <p class="lead"><b>无始空</b>中道不堕二边（一劫集血喻·方便说无始·有始大惑无始为胜）；<b>散空</b>辐辋车喻·<b>小儿聚土喻</b>；<b>性空</b>水性自冷喻、总性别性皆空；<b>自相空</b>性相之辨、四相列因缘。</p>''')
    emit_range(i_wushi, i_yiqie - 1)
    H.append('</section>')

    # —— 伍 一切法空·不可得空·后三空 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>一切法空 · 不可得空 · 后三空</h2>
    <span class="meta">二十七目 · 一辩 · 约{chars(i_yiqie, i_volend + 1)}千字</span></div>
    <p class="lead">一切法种种门（<b>蚕丝自缠喻</b>·<b>一切法空之辩</b>六回合：各住其相·圣智是实·空亦是实·三藏多说无常·有业果报）；<b>不可得空</b>断疑怖——乃至涅槃不可得，师子喻收束；后三空<b>生灭二门一时俱破</b>。</p>''')
    emit_range(i_yiqie, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 内空·外空·内外空', CHAIN1),
                             ('sec-2', '贰 空空·大空·第一义空', CHAIN2),
                             ('sec-3', '叁 有为无为·毕竟空', CHAIN3),
                             ('sec-4', '肆 无始·散·性·自相', CHAIN4),
                             ('sec-5', '伍 一切法空·不可得空', CHAIN5)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷三十一已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷三十一）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 31  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十一</b>（十八空）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>初品义理大厦的<b>最高一层</b>：一整卷释「十八空」——内空、外空、内外空、空空、大空、第一义空、有为空、无为空、毕竟空、无始空、散空、性空、自相空、一切法空、不可得空、无法空、有法空、无法有法空。经文只一句话（欲住十八空当学般若），论主逐空为目、每空都有一场问答。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：四场攻防与一串妙喻</h3>
    <p><b>身心之辩</b>（身足一异）、<b>方空之辩</b>（俗谛有第一义破）、<b>毕竟空之辩</b>（六回合）、<b>一切法空之辩</b>（六回合）。妙喻连发：水性自冷、小儿聚土、蚕丝自缠、七日喻、师子喻——<b>无常是空之初门</b>是本卷义理收束。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷一整段【经】/【论】，经文较长以「经」声部呈现。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章先读「何以但说十八」与四念处实修（20 分钟）→ ② 贰章空空与大空之辩（15 分钟）→ ③ 叁章精读<b>毕竟空之辩</b>六回合（20 分钟）→ ④ 肆章抓水性冷喻与小儿聚土喻（15 分钟）→ ⑤ 伍章抓蚕丝喻与不可得空（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">十八空如应病投药</div><div class="sub">不多不少正得其中</div><div class="tap">点击展开</div></div>
    <div class="back">若略说一空则事不周，广说随法则事繁——如服药少则病不除、多则增其患。众生烦恼有种种故，佛说十八空对治；且善恶法门皆有定数。般若与十八空异而一：异在实相与观门，一同为无所有舍离不著。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无常是空之初门</div><div class="sub">毕竟空之辩收束</div><div class="tap">点击展开</div></div>
    <div class="back">毕竟空中乃至无涅槃，依止何处？——无我无我所是凡夫大惊怖处。因缘亦空（父子相待）、化主亦空（业缘所生）、坚固不定（帝释执金刚如人捉杖）。无常则是空之初门：谛了无常诸法则空，先以无常生厌离，后入毕竟空。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">破无始不堕有始</div><div class="sub">中道·方便·不可得</div><div class="tap">点击展开</div></div>
    <div class="back">如救人于火不应着深水中——破无始见亦不堕有始见。无始虽是边，佛以方便说之令生厌离；宿命智见生死相续是时为实，慧眼见毕竟空。不可得空断疑怖：诸法实无故不可得，非智力少——乃至无余涅槃亦不可得。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="略说一空事不周，广说随法则事繁——如服药应病投药令不增减；且善恶法门皆有定数（四念处、三十七品、十力等）。般若名诸法实相灭一切观，十八空是十八种观令诸法空——异而一。"><b>问一</b>诸法无量，何以佛但说十八空？</div>
  <div class="qz" data-a="邪见人先不信涅槃，然后生心言定无涅槃法；无为空者破取涅槃相——舍有为而着无为，以着故无为即成有为。着有是着世间，着无则着涅槃。"><b>问二</b>「无为空」与「定无涅槃」的邪见有何区别？</div>
  <div class="qz" data-a="不会。如救人于火，不应着深水中——今以无始空破无始见，亦不堕有始见，是则行于中道。且无始起慈悲及正见因缘，有始起烦恼邪见因缘——无始能毕竟破有始，故说破无始。"><b>问三</b>以无始空破无始见，会不会堕入有始见？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十二</b>　释「四缘」：因缘、次第缘、缘缘、增上缘——十八空之后转入缘起的精密分析，兼破「诸法从四缘生」的实有执。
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
<div class="credits">生成自 split/31.md 双语对勘版与 split/31.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十一（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d31-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d31-trans')}catch(e){}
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
<title>大智度论 · 卷三十一 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷三十一：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第三十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">十八空义 — 内外空·四念处实修 — 空空·大空·第一义空 — 有为无为·毕竟空 — 无始·散·性·自相 — 一切法空·不可得空</div>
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
