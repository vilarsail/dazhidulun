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
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用）
    SRC = os.path.join(_BASE, 'split', '7.md')
    NOTES = os.path.join(_BASE, 'split', '7.notes.md')
    OUT = os.path.join(_BASE, 'study', '7.html')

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

# ---------------- 2. 语义标注层 ◆ 卷七（通读原文后手工标注） ----------------
# 锚点规则：取原文段首 6–15 字，必须截在该段首个术语角标（①等）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 本卷双链：前半＝菩萨功德清单（1–7），后半＝放光场面七幕（8–14）
CHAIN = [
    ('佛土愿 · 愿为导御', '诸菩萨见诸佛世界无量严净',
     '见四种净土而发愿：无众苦、七宝光明、衣食应念、纯菩萨众；作福无愿无所标立——愿为导御，福德如牛、愿如御者。'),
    ('念佛三昧', '“无量佛土”，名十方诸佛土',
     '念佛三昧有二种：声闻心眼见一佛满十方，菩萨念三世十方诸佛；能除种种烦恼及先世罪——五百估客称南无佛脱鱼口为证。'),
    ('能请无量诸佛', '“请”有二种',
     '请佛初转法轮、请佛久住世间——请者亦得福；释迦成道五十七日默然，诸天请而说法，云何言请无所益？'),
    ('能断见·缠·烦恼', '“见”有二种：一者、常',
     '常断二见、六十二见；十缠、百八烦恼——菩萨种种方便自断，亦巧方便断他人诸烦恼。'),
    ('游戏百千三昧', '诸菩萨禅定心调',
     '善心一处住不动名三昧；众生无量心行不同，故备种种三昧如备众药——出入自在名「游戏」，如师子在鹿中无畏。'),
    ('无量功德成就', '是诸菩萨共佛住',
     '共佛住耆阇崛山，欲赞其功德，无量亿劫不可得尽——一句即收。'),
    ('二十二上首菩萨', '如是等诸菩萨，共佛住王舍城',
     '何以独列二十二名？说不可尽；善守最在前——王舍城旧人、白衣中最大；居家、出家、他方，各摄一切。'),
    ('放光幕一 · 敷座入定', '问曰：佛有侍者及诸菩萨',
     '佛自敷师子座、结加趺坐、入三昧王三昧——诸三昧中最第一自在，一切三昧悉入其中，如众川入海。'),
    ('放光幕二 · 举身微笑', '问曰：云何世尊入三昧王三昧',
     '出定天眼观世界：众生求乐得苦、畏苦行苦；佛笑——说般若大因缘、小因大果、负草过火聚之难。'),
    ('放光幕三 · 足下放光', '问曰：佛何以故先放身光',
     '先出身光令知非常人；天光有限，佛光令闻法得度；从足下放——不自贵光，不为利养。'),
    ('放光幕四 · 身分各放', '问曰：足下光明能照三千',
     '足下光照下方，余方未满，故身分各放六百万亿光；依三昧王三昧、如意通、第四禅火胜处而放。'),
    ('放光幕五 · 遍照十方', '问曰：如火相上焰',
     '火性上焰何以遍照？光有火气水气、人身之火上下遍到；先照东方随众生意——如强弓遣箭，随所向至。'),
    ('放光幕六 · 光过恒沙', '问曰：云何为三千大千世界',
     '千日千月为小千，千倍再千名三千大千世界；以恒河沙为喻——佛生处游行处，弟子眼见；婆罗门数树叶故事证佛能知沙数。'),
    ('放光幕七 · 毛孔皆笑', '问曰：上已举身微笑',
     '举身笑是粗分，毛孔皆笑是细分；先光所未度者今得度——摇树取果熟者前堕，捕鱼前网不尽后网乃得。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终点自组首起向前找
ROUND_GROUPS = [
    ('愿之辩', [
        ('问曰：诸菩萨行业清净', '行业自净，何须立愿？',
         '答：作福无愿无所标立——销金随师、牛车须御者；修少施戒福、愿乐不舍者命终生富贵及诸天。'),
        ('问曰：若不作愿，不得福耶', '无愿即无福吗？',
         '答：虽得不如有愿；愿能助福，常念所行，福德增长。'),
        ('问曰：若作愿得报，如人作十恶', '不愿地狱应免报？',
         '难：不愿地狱亦应不受地狱报。答：罪福定报，愿能增福——福有无量报，罪报有量。'),
        ('问曰：如〈泥黎品〉中谤般若波罗蜜罪', '谤般若罪岂止一劫？',
         '难：泥黎品说谤般若罪劫尽转至他方，何言最大罪一劫？答：声闻道五逆一劫、菩萨道破佛法他方无量——二道教化各有分齐。'),
    ], '【经】'),
    ('念佛之辩', [
        ('问曰：云何为念佛三昧', '念佛三昧有几种？',
         '答：二种——声闻心眼见一佛身满十方；菩萨于无量佛土念三世十方诸佛。'),
        ('问曰：如菩萨三昧种种无量', '何以独赞念佛三昧？',
         '答：念佛得入佛道、能除种种烦恼及先世罪、有大福德速灭诸罪——五百估客故事为证。'),
    ], '复次，佛为法王，菩萨为法将'),
    ('请佛之辩', [
        ('问曰：诸佛之法，法应说法广度众生', '不请自说，何须请？',
         '难：十方诸佛不可见面，云何可请？答：请者亦得福；多宝不请便入涅槃、须扇多留化一劫、释迦五十七日默然——须请而转法轮。'),
        ('问曰：既知请佛有益，何以正以二事请', '何以独请二事？',
         '答：不请而说，外道讥「着法多言」、人谓佛爱着于法；梵天自请则外道心伏；菩萨昼三夜三常行三事——礼佛忏悔、随喜、劝请。'),
    ], '【经】'),
    ('游戏之辩', [
        ('问曰：诸菩萨何以故出生游戏是百千种三昧', '何以须百千三昧？',
         '答：众生无量心行不同、结使厚薄——如济贫备众物、治病备众药。'),
        ('问曰：但当出生此三昧，何以故复游戏其中', '入定即可，何言游戏？',
         '答：出入自在名「戏」，非结爱戏——如师子在鹿中自在无畏；余人或能入不能住出，菩萨三种自在。'),
    ], '余人于三昧中，能自在入'),
    ('善守之辩', [
        ('问曰：如是菩萨众多，何以独说二十二菩萨名', '何以独列二十二名？',
         '答：菩萨无量说不可尽，文字所不能载；说居家摄一切居家，出家、他方亦如是。'),
        ('问曰：善守菩萨有何殊胜，最在前说', '善守凭何居首？',
         '答：不以大不以小——王舍城旧人、白衣菩萨中最大，佛在王舍城说般若故最在前。'),
        ('问曰：若弥勒菩萨应称补处', '余菩萨何言绍尊位？',
         '答：是诸菩萨于十方佛土皆补佛处。'),
    ], '◎大智度初品中放光释论第十四'),
    ('三昧王之辩', [
        ('问曰：佛有侍者及诸菩萨', '佛何以自敷座？',
         '答：座是佛所化成，欲适大众，阿难不能得敷；佛心化作故言自敷。'),
        ('问曰：何以名“师子座”', '座上并无狮子？',
         '答：号名师子非实师子——佛为人中师子，坐处皆名师子座，如国王坐处。'),
        ('问曰：多有坐法，佛何以故唯用结加趺坐', '何以独取跏趺坐？',
         '答：最安隐不疲极，摄持手足心不散，魔王见之亦愁怖——引偈；外道翘足长立皆狂狷不安。'),
        ('问曰：若以佛力故，一切三昧皆应第一', '三昧何须分高下？',
         '答：诸法中应有差降——如转轮圣王众宝胜一切王宝，而宝中自有贵贱。'),
        ('问曰：佛一切智无所不知', '佛何以入定方知？',
         '答：欲明智慧从因缘生，止外道六师「智慧常有时时有」之言。'),
        ('问曰：若如是者，佛力减劣！', '入定才知，佛力减劣？',
         '答：应念即得不以为难；入定令六通彻十方、现神力断「幻术咒力」之疑、令诸圣不可测知。'),
        ('问曰：如诸三昧各各相，云何“一切三昧悉入其中”', '云何一切三昧悉入？',
         '答：得三昧王三昧时一切三昧悉得；欲入即入、能观一切三昧相如山上观下。'),
    ], '【经】'),
    ('微笑之辩', [
        ('问曰：云何世尊入三昧王三昧，无所施作，而从定起观视世界', '入定何为，起定何见？',
         '答：三昧中开看佛法宝藏；起定天眼观众生贫苦——法藏从因缘得，众生皆可得而不求不索。'),
        ('问曰：佛有佛眼、慧眼、法眼，胜于天眼', '有胜眼何以用天眼？',
         '答：欲见众生唯肉眼天眼——慧眼知实相、法眼知方便、佛眼一切了了，而非见众生法；肉眼不遍故用天眼。'),
        ('问曰：今是眼在佛，何以名为“天眼”', '佛眼何以名天眼？',
         '答：此眼多在天中、不碍山壁；净天中尊即是佛——随世语名，无咎。'),
        ('问曰：笑从口生，或时眼笑', '笑何以遍身？',
         '答：佛得自在，能令一切身如口如眼；毛孔皆开故名为笑。'),
        ('问曰：佛至尊重，何以故笑', '佛何以故笑？',
         '答：大地不以小事而动，佛不以小事而笑——说般若大因缘、众生皆可成佛、小因大果、负草过火聚之难。'),
    ], '【经】'),
    ('足下光之辩', [
        ('问曰：佛何以故先放身光', '何以先放身光？',
         '答：见光信净知非常人；先出身光，知智慧光明亦当出；众生着色，见妙光舍本所乐、渐离欲。'),
        ('问曰：其余天人亦能放光', '佛光与天光何异？',
         '答：天人放光有限有量唯照四天下；佛光满三千大千世界，令一切闻法得度。'),
        ('问曰：如一身中，头为最上', '头贵足贱，何从足放？',
         '答：身得住处皆由于足；佛不自贵光不为利养，故于贱处放光；口放光恐众生怖。'),
        ('问曰：足下六百万亿光明', '数有尽，照不满？',
         '答：身光是诸光之本，从本枝流无量——如迦罗求罗虫得风转大，遇可度众生转增无限。'),
    ], '【经】'),
    ('身分光之辩', [
        ('问曰：足下光明能照三千大千及十方世界', '足光已遍，何必身分？',
         '答：足下光照下方余方不满，故身分各放；足为立处故最大——如三十二相初种足下安住相。'),
        ('问曰：依何三昧、依何神通、何禅定中放此光明', '依何定何通放光？',
         '答：三昧王三昧中、如意通、第四禅火胜处火一切入；佛初生初成佛初转法轮皆放光——众生缘故恒放常光。'),
    ], '【经】'),
    ('遍照之辩', [
        ('问曰：如火相上焰', '火炎向上，云何遍照？',
         '答：光有火气水气，人身之火上下遍到、夏月地水尽热；又是光明佛力故遍至十方——如强弓遣箭，随所向至。'),
        ('问曰：何以先照东方，南、西、北后', '何以先照东方？',
         '答：日出东方为上，佛随众生意；俱有一难——先照任何方，皆可问何以不先。'),
        ('问曰：光明几时当灭', '光何时灭？',
         '答：佛用神力欲住便住——佛光如灯，神力如脂，不舍神力光不灭。'),
    ], '【经】'),
    ('恒沙之辩', [
        ('问曰：云何为三千大千世界', '何谓三千大千世界？',
         '答：千日月千须弥为小千（周利），千小千为二千中，千二千中为三千大千——合集名，一时生一时灭。'),
        ('问曰：是光远照，云何不灭', '远照何以不灭？',
         '答：光明以佛神力为本，本在故不灭——如龙泉龙力故水不竭。'),
        ('问曰：如阎浮提中种种大河', '何以恒言恒河沙？',
         '答：恒河沙多；又是佛生处游行处、弟子眼见——四河同出阿那婆达多池，恒河最大，福德吉河。'),
        ('问曰：恒河中沙，为有几许', '恒河沙有几许？',
         '答：算数所不能知，唯佛及法身菩萨能知——婆罗门藏叶试佛，佛即知其数。'),
        ('问曰：有几许人值佛光明，必得阿耨多罗三藐三菩提', '值光皆得道，何必修行？',
         '答：众生得度因缘不同——有禅定得度、持戒说法得度、光明触身得度；如城有多门，至处不异。'),
    ], '【经】'),
    ('毛孔之辩', [
        ('问曰：上已举身微笑，今何以故复一切毛孔皆笑', '身笑已竟，何复毛孔笑？',
         '答：举身笑是粗分，毛孔笑是细分；先光有数今光无数——摇树取果熟者前堕，捕鱼前网不尽后网乃得。'),
    ], '大智度论卷第七'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：若作愿得报，如人作十恶',
    '问曰：如〈泥黎品〉中谤般若波罗蜜罪',
    '问曰：诸佛之法，法应说法广度众生',
    '问曰：若如是者，佛力减劣！',
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('如说：昔有五百估客', '何况念佛三昧'),
    ('如是诸烦恼，菩萨能种种方便自断', '是时三人即得阿鞞跋致'),
]
CUES = ()

# 本卷无序文，序内插领读为空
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

def find_from(blocks, anchor, frm):
    """自 frm 块起向后找段首锚点（用于【经】等重复标记、回合组终点）"""
    for i in range(frm, len(blocks)):
        o = blocks[i]['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit(f'锚点未找到(自块{frm}起): ' + anchor)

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
        rail = (f'<span class="rail" title="节 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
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

    i_title  = find(blocks, '大智度初品中佛土愿释论第十三')
    i_ts     = find(blocks, '后秦龟兹国三藏法师鸠摩罗什奉')
    i_j1     = find(blocks, '【经】')                        # 愿受无量诸佛世界 经
    i_sec7   = find(blocks, '◎大智度初品中放光释论第十四')   # 放光分界
    i_m1     = find_from(blocks, '【经】', i_sec7)           # 幕一 经
    i_volend = find(blocks, '大智度论卷第七')

    chain_idx  = [find(blocks, a) for _, a, _ in CHAIN]
    i_j2 = find_from(blocks, '【经】', chain_idx[0])         # 念无量佛土 经
    i_j3 = find_from(blocks, '【经】', i_j2 + 1)             # 能请无量诸佛 经
    i_j4 = find_from(blocks, '【经】', i_j3 + 1)             # 能断见缠 经
    i_j5 = find_from(blocks, '【经】', i_j4 + 1)             # 游戏百千三昧 经
    i_j6 = find_from(blocks, '【经】', i_j5 + 1)             # 无量功德 经
    i_m2 = find_from(blocks, '【经】', i_m1 + 1)             # 幕二 经
    i_m3 = find_from(blocks, '【经】', i_m2 + 1)             # 幕三 经
    i_m4 = find_from(blocks, '【经】', i_m3 + 1)             # 幕四 经
    i_m5 = find_from(blocks, '【经】', i_m4 + 1)             # 幕五 经
    i_m6 = find_from(blocks, '【经】', i_m5 + 1)             # 幕六 经
    i_m7 = find_from(blocks, '【经】', i_m6 + 1)             # 幕七 经

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        starts = [find(blocks, a) for a, _, _ in rounds]
        e = find_from(blocks, gend, starts[0])
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, k + 1))
    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    # 小问卡：非回合的节开篇之问 + 每个以「问曰」起头的回合首块
    qcard_set = set()
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    def voice_of(i, b):
        o = b['orig']
        if i in story_set and '\n' not in o: return 'story'
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or {}
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 上一块是否为【经】标记（其后的短经文渲染为经文卡）
        open_stack = []  # 已开启回合的 lr 索引（关闭检查必须针对已开回合本身，
        # 而非队头下一个回合——否则已开回合永不关闭，后续回合嵌套其中）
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
            if o.startswith('【经】'):
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True
                continue
            if o.startswith('【论】'):
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False
                continue
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_next = False
                continue
            for pa, lead in PREF_LEADS.items():
                if o.startswith(pa):
                    H.append(f'<div class="leadnote">{lead}</div>')
                    break
            if o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_sec7:
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第七':
                H.append('<div class="caption">—— 大智度论卷第七 终 ——</div>')
                continue
            if i in qcard_set and i not in cmap and b['orig'].startswith('问曰：'):
                H.append(qcard_html(b))
                continue
            v = voice_of(i, b)
            no, lab, note = cmap.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    chain_map = {idx: (n + 1, lab, lead) for n, ((lab, _, lead), idx) in enumerate(zip(CHAIN, chain_idx))}
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    def nchars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    H.append(f'''<div class="caption">{termify(html.escape(blocks[i_title]["orig"]), TERMS)}</div>
<div class="caption">{termify(html.escape(blocks[i_ts]["orig"]), TERMS)}</div>''')

    # —— 壹 佛土愿 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>愿受无量诸佛世界 · 愿为导御</h2>
    <span class="meta">约{nchars(chain_idx[0], i_j2)}千字</span></div>
    <p class="lead">经文「愿受无量诸佛世界①」一句，龙树先铺开菩萨见净土而发愿的四种榜样，再用四重问答立「愿」：作福无愿无所标立，愿为导御能有所成——销金随师、牛车须御者、愿力生天三喻为证。</p>''')
    emit_range(i_j1, i_j2 - 1, chain_map)
    H.append('</section>')

    # —— 贰 念佛三昧 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>念无量佛土 · 念佛三昧</h2>
    <span class="meta">约{nchars(i_j2, i_j3)}千字</span></div>
    <p class="lead">「念无量佛土，诸佛三昧，常现在前」：念佛三昧二种，声闻见一佛满十方、菩萨念三世十方诸佛。中段五百估客入海遇摩伽罗鱼王、同声称南无佛而脱险的故事，是「念佛除重罪」的戏剧化注脚。</p>''')
    emit_range(i_j2, i_j3 - 1, chain_map)
    H.append('</section>')

    # —— 叁 能请无量诸佛 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>能请无量诸佛</h2>
    <span class="meta">约{nchars(i_j3, i_j4)}千字</span></div>
    <p class="lead">请佛二事：初转法轮、久住世间。请者亦得福；多宝不请入涅槃、须扇多留化一劫、释迦五十七日默然——诸佛不以无请而初转法轮。末节昼三夜三常行三事（礼佛忏悔、随喜、劝请）是菩萨日课。</p>''')
    emit_range(i_j3, i_j4 - 1, chain_map)
    H.append('</section>')

    # —— 肆 能断见缠烦恼 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>能断种种见、缠及诸烦恼</h2>
    <span class="meta">约{nchars(i_j4, i_j5)}千字</span></div>
    <p class="lead">「见」二种三种种四种五种乃至六十二见，「缠」十缠，「烦恼」内着外着——是一份烦恼分类学。收尾三兄弟梦淫女而悟「诸法从念生」、从颰陀婆罗菩萨得度的小故事。</p>''')
    emit_range(i_j4, i_j5 - 1, chain_map)
    H.append('</section>')

    # —— 伍 游戏百千三昧 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>游戏出生百千三昧</h2>
    <span class="meta">约{nchars(i_j5, i_j6)}千字</span></div>
    <p class="lead">「善心一处住不动，是名三昧」。两问答立「游戏」二字：济贫备众物、治病备众药，故须百千三昧；出入自在名戏——如师子在鹿中自在无畏。</p>''')
    emit_range(i_j5, i_j6 - 1, chain_map)
    H.append('</section>')

    # —— 陆 功德成就 · 上首列名 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>无量功德成就 · 二十二上首菩萨</h2>
    <span class="meta">约{nchars(i_j6, i_sec7)}千字</span></div>
    <p class="lead">功德无量亿劫赞不可尽；经文列二十二位上首菩萨之名，论主答三问：何以独说二十二、善守何以最在前、余菩萨何以亦称绍尊位——前半卷在此收束。</p>''')
    emit_range(i_j6, i_sec7 - 1, chain_map)
    H.append('</section>')

    # —— 柒 放光 · 七幕 ——
    H.append('''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>放光释论 · 七幕大戏</h2>
    <span class="meta">七幕 · 约%s千字</span></div>
    <p class="lead">下半卷是本论最富画面感的场面：经文像分镜脚本一样推进——敷座入定、举身微笑、足下放光、身分各放、遍照十方、光过恒沙世界、毛孔皆笑——论主为每个镜头接住所有可以想到的疑问。左侧编号轨即七幕进度。</p>''' % nchars(i_m1, i_volend))
    # 补渲染放光分界品题（原 emit 区间 i_j6..i_sec7-1 与 i_m1.. 之间漏块 i_sec7）
    H.append(f'<div class="caption">{termify(html.escape(blocks[i_sec7]["orig"]), TERMS)}</div>')
    SUBS = [
        ('sub-mu1', '幕一 · 自敷师子座，入三昧王三昧', i_m1, i_m2 - 1,
         '三问立座：佛何以自敷、何以名师子座、何以独取跏趺坐；再四问立三昧王——最第一自在、依第四禅、应念即得、一切三昧悉入其中。'),
        ('sub-mu2', '幕二 · 出定观世界，举身微笑', i_m2, i_m3 - 1,
         '五问答立「笑」：入定何为、何用天眼、佛眼何以名天、笑何以遍身、佛何以故笑——负草过火聚之难是核心。'),
        ('sub-mu3', '幕三 · 足下放光', i_m3, i_m4 - 1,
         '四问答：何以先放身光、佛光与天光何异、何从足下放、数有尽照不满——身光是诸光之本。'),
        ('sub-mu4', '幕四 · 身分各各放光', i_m4, i_m5 - 1,
         '两问答：足光已遍何必身分、依何定何通放光——三昧王三昧、如意通、第四禅火胜处。'),
        ('sub-mu5', '幕五 · 遍照三千与十方', i_m5, i_m6 - 1,
         '三问答：火炎向上云何遍照、何以先照东方、光明几时当灭——佛光如灯，神力如脂。'),
        ('sub-mu6', '幕六 · 光过恒河沙世界', i_m6, i_m7 - 1,
         '五问答：三千大千世界的构造、远照何不灭、何以恒言恒河沙、沙有几许（婆罗门数树叶）、值光得道者几许（城有多门喻）。'),
        ('sub-mu7', '幕七 · 毛孔皆笑', i_m7, i_volend - 1,
         '一问答收卷：举身笑是粗分，毛孔笑是细分——摇树取果熟者前堕，捕鱼前网不尽后网乃得。'),
    ]
    for sid, stitle, s, e, lead in SUBS:
        H.append(f'<div class="subsec" id="{sid}"><div class="sub-head">{stitle}</div>'
                 f'<p class="lead">{lead}</p>')
        emit_range(s, e, chain_map)
        H.append('</div>')
    emit_range(i_volend, len(blocks) - 1, chain_map)
    H.append('</section>')

    H.append(OUTRO_HTML)
    g1 = ''.join(f'<a class="ol-ch" href="#ch-{i+1}">{i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN[:7]))
    g2 = ''.join(f'<a class="ol-ch" href="#ch-{len(CHAIN[:7])+i+1}">{len(CHAIN[:7])+i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN[7:]))
    olsubs = ''.join(f'<a class="ol-sub" href="#{sid}">· {stitle}</a>'
                     for sid, stitle, *_ in SUBS)
    H.append(FOOT_HTML.replace('OL_C1', g1).replace('OL_C2', g2).replace('OL_SUBS', olsubs))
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷七）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 7  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七</b>（佛土愿·放光）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>《大智度论》是<b>龙树</b>为《摩诃般若波罗蜜经》所作的注释，后秦时<b>鸠摩罗什</b>译出。本卷前半续释菩萨功德六句：愿受无量诸佛世界、念佛三昧常现在前、能请无量诸佛、能断见缠烦恼、游戏百千三昧、无量功德成就，并列出二十二位上首菩萨之名。后半<b>「放光释论」开场</b>：佛自敷师子座、入三昧王三昧、举身微笑、放大光明——一场七幕的大戏。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：十四组经→论，四十问答</h3>
    <p>页面里十四组<b>「经文／论释」分隔条</b>：前七组是功德清单的逐句开解，后七组是放光场面的七个镜头。论主在这一卷设置了约四十个问曰，为放光的每个细节接住所有可想到的疑问——大问卡（靛色问卡）之间的紫色「回合」就是这些攻防。<b>问·难</b>（虚线边）是代怀疑者发出的诘难。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。左侧编号轨前七号是功德清单、后七号是放光七幕。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹佛土愿（15 分钟：愿为导御三问答）→ ② 贰念佛三昧（10 分钟：五百估客故事）→ ③ 叁肆伍速读（15 分钟）→ ④ 柒放光七幕（40 分钟：重点<b>三昧王之辩</b>、<b>佛何以笑</b>、<b>恒河沙之辩</b>）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">愿为导御</div><div class="sub">作福无愿无所标立 · 牛车喻</div><div class="tap">点击展开</div></div>
    <div class="back">福德如牛，愿如御者——牛力虽能挽车，要须御者能有所至。修少施戒福而愿乐不舍者，命终即生富贵与诸天；庄严佛世界事大，独行功德不能成，要须愿力。福有无量报，罪报有量。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三昧王三昧</div><div class="sub">最第一自在 · 一切三昧悉入其中</div><div class="tap">点击展开</div></div>
    <div class="back">在第四禅中、善五众所摄，如好宝物置之好藏；得此三昧时一切三昧悉得，欲入即入、能观一切三昧相如山上观下。佛入此定，为明智慧从因缘生、令诸圣不可测知——应念即得，不以为难。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">负草过火聚之难</div><div class="sub">佛何以举身微笑</div><div class="tap">点击展开</div></div>
    <div class="back">诸法相不生不灭、无名无字，而佛欲作名立字为众生说令得解脱——譬如百由旬大火聚，有人负干草过而不烧一叶；佛持八万法众名字草入诸法实相，不为染着火所烧。以此难事故笑。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="作福无愿，无所标立：愿为导御能有所成——如销金随师所作、牛力须御者；庄严佛土事大，独行功德不能成，要须愿力。"><b>问一</b>菩萨行业清净自得净报，何以还要立愿？</div>
  <div class="qz" data-a="为明智慧从因缘生，止外道六师「我等智慧一切时常有常知」之言；佛入此定应念即得不以为难，又能令诸圣不可测知、断「幻术咒力」之疑。"><b>问二</b>佛有一切智，何以还须入三昧王三昧然后能知？</div>
  <div class="qz" data-a="身得住处皆由于足；一身中头贵足贱，佛不自贵光、不为利养，故于贱处放光；又龙蛇鬼神口出光毒害，口放光恐众生怖——故从足下放。"><b>问三</b>佛何以先从足下放光，而不从头放？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八</b>　放光之余：常光一丈的缘由、广长舌相遍覆三千、化佛同时说六波罗蜜、师子游戏三昧六种震动、大地柔软、三恶八难解脱生天、盲聋哑狂九难悉除、众生等心相视共行十善——放光的大圆满将在卷八收束。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 佛土愿 · 愿为导御</a>
  <a class="ol-sec" href="#sec-2">贰 念佛三昧</a>
  <a class="ol-sec" href="#sec-3">叁 能请无量诸佛</a>
  <a class="ol-sec" href="#sec-4">肆 能断见缠烦恼</a>
  <a class="ol-sec" href="#sec-5">伍 游戏百千三昧</a>
  <a class="ol-sec" href="#sec-6">陆 功德成就 · 上首列名</a>
  OL_C1
  <a class="ol-sec" href="#sec-7">柒 放光 · 七幕大戏</a>
  OL_SUBS
  OL_C2
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/7.md 双语对勘版与 split/7.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d7-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d7-trans')}catch(e){}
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
<title>大智度论 · 卷七 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">佛土愿 — 念佛三昧 — 请佛住世 — 断见缠烦恼 — 百千三昧 — 放光七幕（敷座入定·举身微笑·足下光·身分光·遍照·过恒沙世界·毛孔皆笑）</div>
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
