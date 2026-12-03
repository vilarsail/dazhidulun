#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷三十九 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、find_from 重复标记、
 qcard 链号轨、jing_next 持续到【论】才复位（卷 32 先例）；
 段尾「◎」分段工具残留统一剥除（卷 31/33/34 先例））

用法（在项目根目录运行）：
    python3 study/build_39.py split/39.md split/39.notes.md study/39.html

数据：
    split/39.md        原文＋白话逐段对照
    split/39.notes.md  ① 术语　释义……（本卷实际 35 条）
输出：
    study/39.html      单文件自包含教学页（一卷一页）

卷三十九结构（通读 split/39.md 后手工标注；释往生品第四之中，
二十七组【经】/【论】交替，逐类举菩萨行相）：
    章壹   超越三昧——凡夫云何入灭尽定（六牙白象喻）；超越定法不能过二
           （力士喻）；超越与次第定二俱为大（槃马喻）——超越之辩三回合
    章贰   不取证而近佛道——修四念处不取果（无生法忍·阿鞞跋致）；净兜率
           贤劫；一生补处故留不证；钝根杂行无量劫乃得
    章叁   恶道度生——不说无益之事（好药喻）；断三恶道；以檀为首给施；
           变身如佛入地狱——地狱之辩三回合（似不尊重佛／云何可化／
           有得道者不）
    章肆   殊胜世界与相好——自起殊胜世界皆一生补处；三十二相诸根净利；
           净根不自高（轻余菩萨念念一劫远佛道）
    章伍   檀尸二度·转轮圣王——不堕恶道；常不舍十善；作转轮圣王安立
           十善；无量千万世作转轮王
    章陆   法照明·三业清净——法照明自照照他（闇道然灯喻）；舍利弗问
           三业不净；取相即罪；云何除粗业（粗细相对）；六度净佛道
           （佛道者一切法不可得）
    章柒   无能坏与菩萨智慧——行六度无能坏（二空·观空者亦空）；具足
           智慧不堕恶道；二种智慧·行檀不得檀
    章捌   五眼——肉眼净（肉眼之辩七回合：生还是净／障碍遍见／佛力周遍
           何以一世界／不集福德／九十八十由旬／日月见远／能见何事）；
           天眼净二种；慧眼净（慧眼之辩四回合：何等是慧眼相／罗汉慧眼
           何以不说无法不见／佛眼与慧眼／佛果报肉眼）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 本卷无论议长故事：龙王鬼神得道、六牙白象皆答段内一笔带过，
    STORIES 留空（宁缺勿滥）；
  · 他宗问难判定：引阿毗昙「凡夫不入灭尽定」之难、引小乘定法「不能过二」
    之难、「变作佛身似不尊重佛」、肉眼四难（山障遍见／佛力周遍／不集
    福德／日月见远）、罗汉慧眼三难——十处标「问难」；其余「何以」设问
    为论主设问；
  · 四组嵌套攻防：超越之辩（3）·地狱之辩（3）·肉眼之辩（7）·慧眼之辩
    （4），共 17 回合；27 组经论对逐对设「目」（rail）；
  · 三处节开篇之问升级问卡（贰章、陆章两节），其中与链条重合者带 rail。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 默认路径 fallback（与卷三十一/三十二同款，供 apply_fix.py 无参调用）
    _here = os.path.dirname(os.path.abspath(__file__))
    _base = os.path.dirname(_here)
    SRC   = os.path.join(_base, 'split', '39.md')
    NOTES = os.path.join(_base, 'split', '39.notes.md')
    OUT   = os.path.join(_base, 'study', '39.html')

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
    # 本卷段尾「◎」（分段工具残留标记）统一剥除（卷 31/33/34 先例）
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

# ---------------- 2. 语义标注层 ◆ 卷三十九（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 27 组经论对逐对设目（rail）——
CHAIN = [
    ('问：凡夫云何入灭尽定', '问曰：若凡夫人不能入灭尽定',
     '难：灭尽定凡夫不得入，菩萨从初禅起云何即入？——引出「超越定」全节。'),
    ('问：不证果何以行六度', '问曰：何以不说是菩萨行',
     '答：说与不说皆行六波罗蜜；不取证二乘果，以大慈大悲、深入方便力故。'),
    ('释：净兜率贤劫菩萨', '释曰：菩萨有各各道',
     '答：各各道、各各行、各各愿——生兜率入千菩萨会、次第作佛者，是贤劫中菩萨。'),
    ('问：补处云何说得四禅', '问曰：是一生补处菩萨',
     '答：生兜率已离欲得四禅；「未证四谛」是故留不证——取证则成辟支佛，欲成佛故不证。'),
    ('释：无量劫乃得菩提', '释曰：是菩萨虽种善根',
     '答：钝根杂行故久乃得之；深种善根故必得。'),
    ('释：不说无益之事', '释曰：是菩萨先有恶口故',
     '答：誓永离口四过；诸法无定相——能利益者皆是佛法，好药不破病不名为药。'),
    ('释：断众生三恶道', '释曰：是菩萨住六神通',
     '答：住六神通到十方世界，遮上中下三种不善道。'),
    ('释：以檀为首给施', '释曰：菩萨有二种',
     '答：菩萨拔苦与乐二类——此菩萨与乐，怜愍人故随所须皆与。'),
    ('问：变身如佛入地狱', '问曰：是菩萨何以故变作佛身',
     '变身如佛为三恶道说法——下接三问：似不尊重佛？云何可化？有得道者不？'),
    ('释：自起殊胜世界', '释曰：是菩萨遍为六道说法',
     '答：闻佛说法易信受；供养诸佛取净世界相——自起殊胜世界，其中皆一生补处。'),
    ('释：三十二相诸根净利', '释曰：是菩萨欲令众生眼见',
     '答：令众生眼见其身得度故以相庄严身；诸根净利人皆爱敬——身口业净之所感。'),
    ('释：净根不自高', '释曰：是菩萨常深净行',
     '答：得殊异则自高是世间常法——菩萨轻余菩萨，念念一劫远于佛道，故不自高不下他。'),
    ('释：檀尸不堕恶道', '释曰：是菩萨从初已来',
     '答：性畏恶道故作愿回向；堕恶道则自不能度、瞋恼增长——持戒为根本，布施济贫穷。'),
    ('释：常不舍十善', '释曰：佛说持戒故',
     '答：先说持戒不牢固布施随助；今说但持戒牢固、不舍十善，不堕三恶道。'),
    ('释：作转轮圣王', '释曰：是檀、尸波罗蜜因缘',
     '答：檀尸因缘故作转轮圣王——尸罗令众信受十善，檀施财物不可穷尽。'),
    ('释：无量世作转轮王', '释曰：若菩萨知作转轮圣王',
     '答：知作王大益众生便作王，余身益大亦作余身；复以世间法大供养佛。'),
    ('释：法照明自照照他', '释曰：上菩萨行檀、尸波罗蜜',
     '答：分别诸经求佛道——智慧光明如闇道然灯自益益人；清净法施世世不失智慧。'),
    ('问：舍利弗何不识三业', '问曰：舍利弗智慧第一',
     '答：声闻法中则知，菩萨事异故不知——菩萨生声闻心即为破戒，故问何者是罪非罪。'),
    ('释：取相即罪·粗业', '释曰：佛示舍利弗',
     '答：法空中不见三业无罪、见即是罪；粗人粗罪细人细罪——摩诃衍中一切取相着心皆是粗。'),
    ('问：何等是细业', '问曰：何等身、口、意细业',
     '答：凡夫业于声闻为粗、声闻业于大乘为粗；不得身口意而回向菩提，是名清净。'),
    ('释：六度净佛道', '释曰：是菩萨依六波罗蜜',
     '答：依六波罗蜜总相净佛道；先净三业今一切法清净——法空众生空，住二空得不可得空。'),
    ('释：行六度无能坏', '释曰：佛为舍利弗种种分别',
     '答：不念有色乃至不念菩提——得法空亦得众生空，观空者亦空，无有能坏。'),
    ('释：智慧不堕恶道', '释曰：此菩萨先世来爱乐智慧',
     '答：宿世爱乐智慧、推求实相——为诸佛深心爱念，身心具足常受富乐。'),
    ('释：二种智慧不得法', '释曰：是中佛说二种智慧',
     '答：分别破坏诸法而不取相、不着心见佛听法；行檀而不得檀——和合因缘生故。'),
    ('问：生五眼还是净五眼', '问曰：佛何以不说行般若波罗蜜',
     '问「净」不问「生」：眼本自有、罪垢所覆——如镜除垢照明如本。下接肉眼七难。'),
    ('释：天眼二种', '释曰：菩萨天眼有二种',
     '答：果报得常与肉眼合用、修禅得如先十力中说——出三界得法性生身故天眼净。'),
    ('释：慧眼求实相', '释曰：肉眼不能见障外事',
     '答：肉眼求天眼、天眼求慧眼；慧眼中无虚诳相——下接慧眼之辩四回合。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('超越之辩', [
        ('问曰：若凡夫人不能入灭尽定', '凡夫不能入灭尽定，云何入？',
         '答：小乘如是说非佛三藏说；六牙白象被毒箭犹怜愍怨贼——菩萨慈悲阿罗汉所无。'),
        ('问曰：若菩萨得灭尽定，可尔', '超越定法不能过二，无有是法？',
         '答：余人力少不能远超；菩萨福德智慧力大心无所著——人中力士趠三四丈，天中力士无限数。'),
        ('问曰：若尔者，超越者是大', '超越大，次第定就不大？',
         '答：二俱为大——次第定一念得入无余心杂；超越定不令余心杂而能越，如槃马回转随意。'),
    ], 'JING@答曰：二俱为大'),
    ('地狱之辩', [
        ('问曰：是菩萨何以故变作佛身', '变作佛身，似不尊重佛？',
         '答：见佛身得度者以佛身度之；佛身入地狱，阎罗鬼神不敢遮碍。'),
        ('问曰：若地狱中火烧', '火烧苦痛心散，云何可化？',
         '答：不可思议神通破镬灭火禁制狱卒，放光照之众生心乐乃为说法。'),
        ('问曰：若尔者，地狱众生有得道者不', '地狱众生有得道者不？',
         '答：不得道而种得道因缘；龙王鬼神有得道者——夜叉、鬼子母中有大菩萨。'),
    ], 'JING@答曰：虽不得道'),
    ('肉眼之辩', [
        ('问曰：佛何以不说行般若波罗蜜', '生五眼还是净五眼？',
         '答：眼本自有、罪垢所覆——如镜除垢照明如本；肉眼业净、天眼禅定业净、余三眼智慧福德净。'),
        ('问曰：若三千大千世界中', '山障云何遍见？能见何用天眼？',
         '答：非以障碍故见，如观掌无异；业报天眼常在肉眼中——因天眼开障，肉眼得见。'),
        ('问曰：佛为世尊，力皆周遍', '佛力周遍，何以但见一世界？',
         '答：肉眼不能及故修学天眼；世界外虚空有风，肉眼与风相违不能过见。'),
        ('问曰：菩萨及佛，何以不集', '何以不集福德令肉眼远见？',
         '答：肉眼因缘虚诳不净、天眼因缘清净；佛道菩萨见二千中世界，最小见百由旬。'),
        ('问曰：何以不说九十、八十', '何以不说九十八十由旬为小？',
         '答：转轮王过余人而不能见百由旬——菩萨小者以百由旬为基。'),
        ('问曰：日月在上，去地四万二千', '日月更远人皆能见，何足称？',
         '答：日月自照且见而颠倒（大而见小）；菩萨肉眼如实照见。'),
        ('问曰：菩萨既得肉眼', '肉眼能见何事？',
         '答：见可见色——色义色众中广说。'),
    ], 'JING@答曰：见可见色'),
    ('慧眼之辩', [
        ('问曰：若尔者何等是慧眼相', '慧眼之相是何者？',
         '答：诸家异说——正见、缘涅槃慧、三解脱门相应慧、法空、十八空……佛自说：不念有无二边，不戏论慧行于中道。'),
        ('问曰：阿罗汉、辟支佛亦得慧眼', '罗汉亦有慧眼，何以不说无法不见？',
         '答：声闻但见总相、有量有限——如灯油炷虽净小故不能广照；佛尽其边底，如劫火烧三千世界。'),
        ('问曰：佛用佛眼，无法不知', '全知是佛眼，慧眼怎也说无法不知？',
         '答：慧眼成佛时变名佛眼——四眼失本名，如四河入海失本名。'),
        ('问曰：佛现得果报肉眼', '佛肉眼见色，怎么算？',
         '答：佛不随其用、不以为实——见好色生厌恶心，「圣自在神通」中说。'),
    ], '复次，诸法毕竟空及诸法通达无碍'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：若凡夫人不能入灭尽定',       # 引阿毗昙「凡夫不入灭尽定」难
    '问曰：若菩萨得灭尽定，可尔',       # 引小乘定法「不能过二」难
    '问曰：是菩萨何以故变作佛身',       # 难：变作佛身似不尊重佛
    '问曰：若三千大千世界中',           # 山障难遍见
    '问曰：佛为世尊，力皆周遍',         # 佛力周遍难一世界
    '问曰：菩萨及佛，何以不集',         # 不集福德难远见
    '问曰：日月在上，去地四万二千',     # 日月见远难百由旬
    '问曰：阿罗汉、辟支佛亦得慧眼',     # 罗汉慧眼难全知
    '问曰：佛用佛眼，无法不知',         # 佛眼慧眼难
    '问曰：佛现得果报肉眼',             # 佛肉眼见色难
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
# 本卷无论议长故事：龙王鬼神得道、六牙白象皆答段内一笔带过，宁缺勿滥。
STORIES = []
CUES = ()

PREF_LEADS = {}   # 本卷无序文

# 节开篇之问（升级为问卡；若同时是链条单元则带 rail）
QCARD_ANCHORS = [
    '问曰：何以不说是菩萨行',       # 贰章开篇之问
    '问曰：舍利弗智慧第一',         # 陆·三业节开篇之问
    '问曰：舍利弗从佛闻除三恶',     # 陆·佛道节开篇之问
]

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

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找（skill §5 坑位惯例）"""
    for i in range(start, len(blocks)):
        if blocks[i]['orig'].strip() == anchor:
            return i
    raise SystemExit('锚点未找到(自后查找): ' + anchor)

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
    is_verse = '\n' in b['orig'] and voice not in ('jing', 'story', 'cue')   # 多行叙事段非偈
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
    """小问卡：与大问卡同族样式的细粒度问题卡"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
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
    assert len(TERMS) == 35, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 35 条（模板 40 为卷一样例）

    # ---- 卷内定位 ----
    i_volend = find(blocks, '大智度论卷第三十九')             # 卷尾
    J = []                                                    # 二十七段【经】块
    st = 0
    for _ in range(27):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    assert J[0] == 3, f'首【经】位置异常: {J[0]}'

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN:
        n += 1
        chain_map[find(blocks, anc)] = (n, lab, lead)
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        if gend.startswith('JING@'):    # 组止于其后第一个【经】（分组标记不可作锚）
            a = find(blocks, gend[5:])
            e = find_from(blocks, '【经】', a + 1)
        else:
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

    # 小问卡：节开篇之问 + 每个以「问曰」起头的回合首块
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    def voice_of(i, b):
        o = b['orig']
        if o.startswith(CUES): return 'cue'
        if i in story_set: return 'story'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or chain_map
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False
        open_stack = []     # 已开启回合的 lr 索引（关闭检查针对已开回合本身）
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
            # 本卷【经】后有连续多个经文块：jing_next 持续到【论】分隔条才复位
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if o.startswith('圣者龙树') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第三十九 终 ——</div>')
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

    # 卷首题名三行：品题 · 造论者 · 译者（与卷三十六/三十八同款，修复前仅卷中换题入页）
    assert (blocks[0]['orig'].startswith('大智度论释')
            and blocks[1]['orig'].startswith('圣者龙树')
            and blocks[2]['orig'].startswith('后秦龟兹国')), '卷首三行结构异常'
    for k in range(3):
        H.append(f'<div class="caption">{termify(html.escape(blocks[k]["orig"]), TERMS)}</div>')

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 超越三昧 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>超越三昧 · 禅定中的自在跳跃</h2>
    <span class="meta">一经 · 一目 + 三回合 · 约{chars(J[0], J[1])}千字</span></div>
    <p class="lead">【经】菩萨得四禅四无量心四无色定，游戏其中——从初禅起径入灭尽定，凭方便力入「超越定」。【论】<b>超越之辩三回合</b>：凡夫不能入灭尽定，云何能入（六牙白象喻）？超越定法不能过二，无有是法（力士喻）？超越既大，次第定就不大？——二俱为大，如槃马回转随意。</p>''')
    emit_range(J[0], J[1] - 1)
    H.append('</section>')

    # —— 贰 不取证而近佛道 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>不取证而近佛道</h2>
    <span class="meta">四经 · 四目 · 约{chars(J[1], J[4])}千字</span></div>
    <p class="lead">【经】四句：【论】修四念处乃至十八不共法而<b>不取证须陀洹乃至辟支佛道</b>——以八圣道度人令得四果，二乘果智皆入菩萨无生法忍，是名阿鞞跋致；净兜率天道者当知贤劫菩萨；一生补处离欲得四禅而<b>故留不证</b>四谛；钝根杂行者无量阿僧祇劫乃得菩提。</p>''')
    emit_range(J[1], J[4] - 1)
    H.append('</section>')

    # —— 叁 恶道度生 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>恶道度生 · 变身如佛</h2>
    <span class="meta">四经 · 四目 + 三回合 · 约{chars(J[4], J[8])}千字</span></div>
    <p class="lead">【经】四句：常勤精进不说无益之事、遍至十方断众生三恶道、以檀为首随所须给施、<b>变身如佛为地狱畜生饿鬼说法</b>。【论】能利益者皆是佛法（好药不破病不名为药）；<b>地狱之辩三回合</b>：变作佛身似不尊重佛？火烧苦痛云何可化？地狱众生有得道者不？——破镬灭火、放光照之，虽不得道而种得道因缘。</p>''')
    emit_range(J[4], J[8] - 1)
    H.append('</section>')

    # —— 肆 殊胜世界与相好 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>殊胜世界 · 相好庄严</h2>
    <span class="meta">三经 · 三目 · 约{chars(J[8], J[11])}千字</span></div>
    <p class="lead">【经】三句：【论】遍至十方观采净妙国土相、<b>自起殊胜世界</b>——其中皆一生补处（兜率天是三千世界常法，余处不定）；成就三十二相诸根净利、众人爱敬以三乘度之；得净根而<b>不自高不下他</b>——菩萨轻余菩萨，念念一劫远于佛道。</p>''')
    emit_range(J[8], J[11] - 1)
    H.append('</section>')

    # —— 伍 檀尸二度 · 转轮圣王 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>檀尸二度 · 转轮圣王</h2>
    <span class="meta">四经 · 四目 · 约{chars(J[11], J[15])}千字</span></div>
    <p class="lead">【经】四句：【论】从初发心住檀尸二度乃至阿鞞跋致<b>终不堕恶道</b>（堕则自不能度、瞋恼增长）；从初发心常不舍十善行；住檀尸中作转轮圣王安立众生于十善道——非必然也，有愿有报；乃至无量千万世作转轮王值遇诸佛。</p>''')
    emit_range(J[11], J[15] - 1)
    H.append('</section>')

    # —— 陆 法照明 · 三业清净 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>法照明 · 三业清净</h2>
    <span class="meta">五经 · 五目 · 约{chars(J[15], J[20])}千字</span></div>
    <p class="lead">【经】五句：【论】常为众生以法照明亦以自照（<b>闇道然灯</b>自益益人）；清净法施不求名利。舍利弗问三业不净——<b>法空中不见三业为无罪，见三业为罪</b>：声闻以十不善道为罪，摩诃衍以一切取相着心为罪；不得身口意、回向菩提，是名清净；佛道者不得身口意乃至不得诸佛——一切诸法不可得故。</p>''')
    emit_range(J[15], J[20] - 1)
    H.append('</section>')

    # —— 柒 无能坏与菩萨智慧 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>无能坏 · 菩萨智慧</h2>
    <span class="meta">三经 · 三目 · 约{chars(J[20], J[23])}千字</span></div>
    <p class="lead">【经】三句：【论】行六波罗蜜<b>无能坏者</b>——不念有色乃至不念菩提，得法空亦得众生空，观空者亦空；具足智慧常不堕恶道不生弊恶人家；何等是智慧——<b>二种智慧</b>：分别破坏诸法而不取相、不着心见佛听法；行檀而不得檀，和合因缘生故。</p>''')
    emit_range(J[20], J[23] - 1)
    H.append('</section>')

    # —— 捌 五眼 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>五眼 · 肉眼天眼慧眼</h2>
    <span class="meta">三经 · 三目 + 十回合 · 约{chars(J[23], i_volend)}千字</span></div>
    <p class="lead">【经】三句问肉眼天眼慧眼净。【论】本卷义理最密处：<b>肉眼之辩七回合</b>（问「净」不问「生」——如镜除垢；山障遍见；佛力周遍；不集福德；百由旬为基；日月见而颠倒；见可见色）；天眼二种（果报得·修禅得）；<b>慧眼之辩四回合</b>（诸家异说慧眼相；罗汉有量有限如油炷小不能广照；慧眼成佛变名佛眼如四河入海；佛不随肉眼用）。</p>''')
    emit_range(J[23], i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    CH_BY_SEC = [CHAIN[0:1], CHAIN[1:5], CHAIN[5:9], CHAIN[9:12], CHAIN[12:16],
                 CHAIN[16:21], CHAIN[21:24], CHAIN[24:27]]
    for sid, stitle, chs in [('sec-1', '壹 超越三昧', CH_BY_SEC[0]),
                             ('sec-2', '贰 不取证而近佛道', CH_BY_SEC[1]),
                             ('sec-3', '叁 恶道度生·变身如佛', CH_BY_SEC[2]),
                             ('sec-4', '肆 殊胜世界·相好庄严', CH_BY_SEC[3]),
                             ('sec-5', '伍 檀尸二度·转轮圣王', CH_BY_SEC[4]),
                             ('sec-6', '陆 法照明·三业清净', CH_BY_SEC[5]),
                             ('sec-7', '柒 无能坏·菩萨智慧', CH_BY_SEC[6]),
                             ('sec-8', '捌 五眼', CH_BY_SEC[7])]:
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦'),
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷三十九·往生品中）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 39  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十九</b>（往生品·中）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷三十八起释<b>往生品</b>，本卷为其中段：经文逐类列举菩萨摩诃萨的行相——超越三昧、修而不取证、入恶道度生、相好庄严、作转轮圣王、三业清净、五眼清净。卷式是<b>「【经】一句列举 +【论】一组问答」</b>的链式结构，二十七组经论对依次排开。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：问答密度最高的一卷</h3>
    <p>本卷几乎没有长故事，却有两场密集攻防：<b>肉眼之辩七回合</b>（山障怎么遍见？佛力周遍何以只看一个世界？日月更远何足称？）与<b>慧眼之辩四回合</b>（罗汉的慧眼差在哪？）。义理关键词：<b>问「净」不问「生」</b>——眼本自有、垢覆则翳。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替各二十七次，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章超越三昧之辩（10 分钟）→ ② 贰伍章速读不取证·转轮王诸目（15 分钟）→ ③ 陆章三业清净精读「取相即罪」（15 分钟）→ ④ <b>捌章五眼精读</b>（25 分钟，肉眼七难＋慧眼四辩为本卷义理核心）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">净五眼，非生五眼</div><div class="sub">如镜除垢，照明如本</div><div class="tap">点击展开</div></div>
    <div class="back">佛不说「行般若生五眼」而说「净五眼」：眼本自有，以诸罪结使覆故不清净——如镜性有照明，垢故不见，除垢则照明如本。肉眼业净、天眼禅定业净、慧法佛三眼智慧福德净。修行是去蔽，不是添物。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">取相即罪，不得为净</div><div class="sub">粗人粗罪，细人细罪</div><div class="tap">点击展开</div></div>
    <div class="back">声闻法以十不善道为罪；摩诃衍中，见有身口意所作即是为罪——有作有见、作者见者皆是虚诳。若取「是身、是口、是意」之相，则生悭、犯、瞋、怠、乱、痴六心。不得身口意、回向菩提，方能除三粗业。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">慧眼成佛，变名佛眼</div><div class="sub">四河入海，失其本名</div><div class="tap">点击展开</div></div>
    <div class="back">声闻慧眼但见总相、有量有限——如灯油炷虽净，小故不能广照；诸佛慧眼照诸法实性尽其边底，如劫火烧三千世界明无不照。慧眼成佛时变名佛眼，肉眼天眼慧眼法眼皆失本名——如四大河入大海则失本名。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="余人虽有定法，力少故不能远超；菩萨无量福德智慧力，深入禅定心亦不着，故能远超——如人中力士趠不过三四丈，天中力士无复限数。超越与次第定二俱为大：次第定一念得入，超越定不令余心杂而能越，如槃马回转随意。"><b>问一</b>菩萨凭什么能「远超」诸定？超越定与次第定哪个大？</div>
  <div class="qz" data-a="「生」是本无今有，「净」是本有垢覆——菩萨先有肉眼亦有四眼分，以诸罪结使覆故不清净；如镜性有照明，垢故不见，若除垢则照明如本。故说「灭诸垢法故，眼得清净」——修行是去蔽非添物。"><b>问二</b>经说「净五眼」不说「生五眼」，差在哪？</div>
  <div class="qz" data-a="一是只见总相不见别相，二是有量有限、因缘少故慧眼亦少——譬如灯油炷虽净，小故不能广照；诸佛尽其边底，如劫尽火烧三千世界明无不照。声闻若无法不知，则与一切智人有何异，菩萨世世苦行何所施用？"><b>问三</b>阿罗汉也有慧眼，为什么做不到「无法不见」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四十</b>　往生品之下：法眼净——以法眼判随信行随法行、退不退受记不受记（宝华佛观二菩萨·释迦一足立七日超越九劫）；佛眼净与五眼互见各有所局；神通波罗蜜六通不着；六度净萨婆若道；三百比丘施衣供佛两度微笑；叹度品般若诸异名；舌相品命须菩提说空。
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
<div class="credits">生成自 split/39.md 双语对勘版与 split/39.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十九（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d39-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d39-trans')}catch(e){}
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
<title>大智度论 · 卷三十九 · 对话流剧场</title>
<style>
/* ============ 大智度论·纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第三十九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">释往生品第四之中 — 超越三昧 — 不取证而近佛道 — 恶道度生 — 相好庄严 — 转轮圣王 — 三业清净 — 五眼之辩</div>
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
