#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷四十 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、find_from 重复标记、
 qcard 链号轨、jing_next 持续到【论】才复位（卷 32 先例）；
 段首「◎」分段工具残留统一剥除（卷 31/33/34 先例））

用法（在项目根目录运行）：
    python3 study/build_40.py split/40.md split/40.notes.md study/40.html

数据：
    split/40.md        原文＋白话逐段对照
    split/40.notes.md  ① 术语　释义……（本卷实际 50 条）
输出：
    study/40.html      单文件自包含教学页（一卷一页）

卷四十结构（通读 split/40.md 后手工标注；释往生品第四之下 + 叹度品第五 +
舌相品第六，卷中两次换题）：
    章壹   法眼净——肉眼见苦→五通天眼→慧眼→法眼的求道次第；随信行随法行；
           五根·无间三昧·断三结；十结何以但说三；菩萨法眼二种；不退受记；
           具足神通；成就众生（宝华佛观二菩萨·释迦一足立七日超越九劫 ★）；
           一生补处以相知；末后身云何受魔报——法眼之辩三回合
    章贰   佛眼净——如金刚三昧生一切种智；慈悲何得名眼（三缘慈悲）；
           眼为见相云何说闻；三识合一三识别立——佛眼之辩三回合；
           五眼互见各有所局，唯佛眼无所不见
    章叁   神通波罗蜜——大乘海菩萨宝珠喻；六通逐一「先说其相后皆说空」；
           何但至梵世；外道二事错（起我心·着神通）——神通之辩一回合
    章肆   六度净萨婆若道——住一度观毕竟空不生染心；无施无受非戒非犯；
           得何等利益（骂称无异·金刚山喻）
    章伍   等心·诸佛护念——众生等→法等→立众生于法等；现世诸佛所念、
           后世终不见恶色
    章陆   三百比丘施衣·两度微笑——三衣不应少何以非破戒（四解·世谛
           结戒非第一义）；佛何以微笑（笑有八种）；阿难何以常问佛笑
           ——施衣之辩三回合
    章柒   叹度品·般若十六异名——何以止说四人名（四现世无量福田）；
           阿罗汉所作已办何以复赞；释迦文何以别说；因菩萨有饮食人何以
           力作；乐是结使处何以教此乐（作井喻）——叹度之辩五回合
    章捌   舌相品·命须菩提——舌相何以重出；舍利弗何所少而命须菩提；
           目连迦叶甚多何以不次第皆语（二因缘大：无诤定·深行空）
           ——舌相之辩三回合

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 本卷故事标「缘」一处：宝华佛观二菩萨（释迦文一足立七日七夜超越九劫）；
    阿私陀观相、珊若见乳糜嵌入「一生补处」解释段，保守不标；
    三百比丘施衣与舌相放光叙事均在【经】块内，按经文声部渲染；
  · 他宗问难判定：引经数数不合「十结但说三」、「末后身云何受恶业报」、
    「慈悲何得名为眼」、「眼为见相云何说闻」、「神通至四禅何但言梵世」、
    「三衣不应少何以非破戒」、「所作已办何以复赞」、「因菩萨有饮食人何
    须力作」、「乐是结使处何以教此乐」九处标「问难」；其余为论主设问；
  · 六组嵌套攻防：法眼之辩（3）·佛眼之辩（3）·神通之辩（1）·施衣之辩
    （3）·叹度之辩（5）·舌相之辩（3），共 18 回合；18 目设 rail；
  · 章肆开篇之问升级问卡（与链条重合者带 rail）。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 默认路径 fallback（与卷三十一/三十二同款，供 apply_fix.py 无参调用）
    _here = os.path.dirname(os.path.abspath(__file__))
    _base = os.path.dirname(_here)
    SRC   = os.path.join(_base, 'split', '40.md')
    NOTES = os.path.join(_base, 'split', '40.notes.md')
    OUT   = os.path.join(_base, 'study', '40.html')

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
    # 本卷段首「◎」（分段工具残留标记）统一剥除（卷 31/33/34 先例）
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

# ---------------- 2. 语义标注层 ◆ 卷四十（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 18 目（rail）——
CHAIN = [
    ('释：法眼之所由来', '释曰：菩萨摩诃萨初发心时',
     '肉眼见苦生慈愍→五通天眼→慧眼见心相→求法眼引导众生入法中；随信行随法行无相行。'),
    ('问：何以说得五根', '问曰：何以说“得五根”',
     '答：一切圣道统名五根；取果三昧名无间三昧——得解脱智断三结证须陀洹。'),
    ('问：十结何以但说三', '问曰：见谛所断十结',
     '答：说有众见已摄一切见结（六十二见根本）；说斋戒取已摄见取——余四结未拔根本。'),
    ('释：菩萨法眼二种', '菩萨法眼有二种',
     '一分别二乘方便得道门、二知菩萨方便行道门——未得法身故不说三根，先知因后知果。'),
    ('释：成就众生二种', '“成就众生”者，有二种',
     '先自成功德后度生、先度众生成自身——下接宝华佛观二菩萨事。'),
    ('缘：宝华佛观二菩萨', '如宝华佛欲涅槃时',
     '弥勒自成、释迦成弟子——释迦一足立七日七夜一偈赞佛，超越九劫。'),
    ('释：补处·道场·有魔', '“一生补处”者，或以相知',
     '阿私陀观相、珊若见乳糜知成佛；金刚地持、天龙送供知坐道场；宿世遮他行道故有魔。'),
    ('问：末后身云何受魔报', '问曰：云何末后身菩萨',
     '答：行精进智慧门暂息悲心（贵人着衣喻）；为破增上慢者断灭见，佛现受报——无实魔而现有魔。'),
    ('释：如金刚三昧生佛眼', '释曰：菩萨住十地中',
     '住十地具足六度，入如金刚三昧破烦恼习——即生佛眼：一切种智十力四无畏大慈悲。'),
    ('问：慈悲何得名为眼', '问曰：智慧见物是眼相',
     '答：诸功德皆与慧眼相应通名为眼；慈悲三种——众生缘、法缘、无缘，无缘最胜故亦名佛眼。'),
    ('释：五眼互见各有所局', '一切种智者，如人眼见近',
     '凡夫肉眼七不及、诸圣递进各有所不见——唯佛眼无所不见闻觉识；六度摄善法，般若生五眼。'),
    ('释：大乘海中菩萨宝', '释曰：如大海中有种种宝珠',
     '海众宝珠喻：杀毒遮鬼破病随愿能与——大乘海中菩萨宝：破三恶道开三善门生五眼神通。'),
    ('问：神通何但至梵世', '问曰：是神通力乃至四禅中',
     '答：梵是初门摄一切色界；不欲于欲界散心现自在；外道二错：起我心、着神通。'),
    ('释：六度净萨婆若道', '释曰：是菩萨初发意',
     '住一度修治萨婆若道观毕竟空——毕竟空中无有悭贪，根本断故具足檀；六度互相庄严。'),
    ('释：众生等·法等', '释曰：佛若广说诸菩萨相',
     '等心贯串：众生中生等心→得诸法等→立众生于法等——现世为诸佛所念，后世不见恶色。'),
    ('问：施衣何以非破戒', '问曰：如佛结戒，比丘三衣不应少',
     '四解：未结戒·净施衣·能更得·般若相应心大踊跃；断法爱，世谛结戒非第一义。'),
    ('问：何以止说四人名', '问曰：五千比丘中',
     '答：四比丘现世无量福田——右面左面、无诤行空、头陀第一；求现世果报供养辄得如愿。'),
    ('问：舌相何以重出', '问曰：初品中佛已出舌相',
     '答：法会非一日一坐说——前为和合大会，今异时为余人；须菩提巧说空故命更说。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('法眼之辩', [
        ('问曰：何以说“得五根”', '何以说「得五根」？',
         '答：一切圣道统名五根，三无漏根无别异故但说五；取果三昧名无间三昧，得解脱智断三结。'),
        ('问曰：见谛所断十结', '十结证初果，何以但说三？',
         '答：说有众见摄一切见结、说斋戒取摄见取——余四结未拔根本故不说。'),
        ('问曰：云何末后身菩萨', '末后身菩萨云何受恶业报、为魔来坏？',
         '答：行精进智慧门暂息悲心；为破增上慢者断灭见故现受报——虽无罪因缘实魔不来，以方便力现现有魔。'),
    ], 'JING@答曰：菩萨以种种门入佛道'),
    ('佛眼之辩', [
        ('问曰：智慧见物是眼相', '大慈悲何以也名「眼」？',
         '答：诸功德皆与慧眼相应故通名为眼；慈悲三分——凡夫众生缘，菩萨初众生缘后法缘，佛无缘。'),
        ('问曰：眼为见相，云何说', '眼为见相，云何说「闻」？',
         '答：破「佛有所不闻」的外道见；耳识因缘生智慧，智慧所知言无法不闻。'),
        ('问曰：何以故三识所知合为一', '三识合为一、三识别为三？',
         '答：眼耳意助道法多、通世出世间故别说；鼻舌身但知世间、但缘无记法故合为「觉」。'),
    ], '一切种智者，如人眼见近'),
    ('神通之辩', [
        ('问曰：是神通力乃至四禅中', '神通至四禅，何但言「至梵世」？',
         '答：梵是初门摄一切色界；世贵梵王以为世界主；菩萨不欲于欲界散心现自在。外道二错：起吾我心、着是神通。'),
    ], '六神通余义'),
    ('施衣之辩', [
        ('问曰：如佛结戒，比丘三衣不应少', '三衣不应少，施衣非破戒？',
         '答：未结戒·净施衣·能更得·与般若相应心大踊跃——诸比丘断法爱，世谛结戒非第一义，无破戒罪。'),
        ('问曰：佛何以故微笑', '佛何以微笑？',
         '答：笑有八种——佛见比丘一袈裟施成办未来佛事，希有故笑。'),
        ('问曰：阿难何以常问佛笑', '何以常是阿难问笑？',
         '答：诸比丘不亲近佛、敬难不敢问；阿难善知人相——佛如须弥山王，不以小因缘而动。'),
    ], '佛告阿难：“业因缘果报相续'),
    ('叹度之辩', [
        ('问曰：五千比丘中', '千余上座，何以止说四人？',
         '答：四比丘现世无量福田——右面左面、无诤行空、头陀第一；求现世果报者供养辄得如愿。'),
        ('问曰：是阿罗汉最后身', '所作已办，何以复赞叹？',
         '答：阿罗汉有慈悲心助佛扬化故以为证；佛道世间最大，般若能与此事故名大波罗蜜。'),
        ('问曰：三世诸佛中，已有释迦文佛', '已有释迦文佛，何以别说？',
         '答：座上众皆由释迦得度，感恩重故别说——「我师不出者，我等永为盲冥」。'),
        ('问曰：若因菩萨，有饮食等', '因菩萨有饮食，人何须力作？',
         '答：饥饿劫罪重故设功无所得；三福因缘有上中下——上者念便即得，下者施功力乃得。'),
        ('问曰：除解脱乐，此二种乐', '乐是结使处，何以教此乐？',
         '答：菩萨无咎——好心作井盲人堕死作者无罪；为免众生于罪故先与乐；正忆念故乐为善福因缘。'),
    ], '答曰：菩萨无咎'),
    ('舌相之辩', [
        ('问曰：初品中佛已出舌相', '舌相已出，何以重出？',
         '答：非一日一坐说——前为和合大会舍利弗问佛答，今异时为余人；须菩提巧说空故命更说。'),
        ('问曰：舍利弗智慧第一，竟何所少', '舍利弗何所少，而命须菩提？',
         '答：弟子众多一人说已次命一人——如王者群臣众多，次第共语。'),
        ('问曰：若尔者，目连、迦叶等甚多', '目连迦叶甚多，何以不次第皆语？',
         '答：须菩提二因缘大——好行无诤定常助菩萨、好深行空法与般若相应。'),
    ], '尔时，众生见是大神通力'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：见谛所断十结',                 # 引经数数不合难
    '问曰：云何末后身菩萨',               # 末后身云何受恶业报难
    '问曰：智慧见物是眼相',               # 慈悲何得名为眼
    '问曰：眼为见相，云何说',             # 眼为见相云何说闻
    '问曰：是神通力乃至四禅中',           # 经文内部何但言梵世
    '问曰：如佛结戒，比丘三衣不应少',     # 施衣非破戒之难
    '问曰：是阿罗汉最后身',               # 所作已办何以复赞
    '问曰：若因菩萨，有饮食等',           # 因菩萨有饮食人何须力作
    '问曰：除解脱乐，此二种乐',           # 乐是结使处何以教此乐
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('如宝华佛欲涅槃时', '超越九劫'),      # 宝华佛观二菩萨·释迦一足立七日
]
CUES = ()

PREF_LEADS = {}   # 本卷无序文

# 节开篇之问（升级为问卡；若同时是链条单元则带 rail）
QCARD_ANCHORS = [
    '问曰：若能如是观',   # 肆章六度净道开篇之问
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 50 条

    # ---- 卷内定位 ----
    i_cap70  = find(blocks, '大智度论释叹度品第五')           # 卷中换题一
    i_cap60  = find(blocks, '大智度论释舌相')                 # 卷中换题二（含㊾角标，截于角标前）
    i_volend = find(blocks, '大智度论卷第四十')               # 卷尾
    J = []                                                    # 八段【经】块
    st = 0
    for _ in range(8):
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

    caption_set = {i_cap70, i_cap60}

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
            if i in caption_set:
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.startswith('圣者龙树') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第四十 终 ——</div>')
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

    # —— 壹 法眼净 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>法眼净 · 判众生根机</h2>
    <span class="meta">一经 · 八目 + 三回合 · 约{chars(J[0], J[1])}千字</span></div>
    <p class="lead">【经】以法眼知随信行随法行、三解脱门得四果辟支佛、菩萨受身大姓、退不退受记不受记。【论】肉眼见苦→五通→慧眼→<b>法眼引导众生入法中</b>的求道次第；<b>法眼之辩三回合</b>：何以说得五根／十结何以但说三／末后身云何受魔报；<b>宝华佛观二菩萨</b>——释迦一足立七日七夜超越九劫。</p>''')
    emit_range(J[0], J[1] - 1)
    H.append('</section>')

    # —— 贰 佛眼净 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>佛眼净 · 一切种智</h2>
    <span class="meta">一经 · 三目 + 三回合 · 约{chars(J[1], J[2])}千字</span></div>
    <p class="lead">【经】入如金刚三昧得一切种智，成就十力四无畏四无碍智大慈悲。【论】<b>佛眼之辩三回合</b>：大慈悲何得名眼（三缘慈悲）？眼为见相云何说闻？三识合一三识别立？——五眼互见各有所局，<b>唯佛眼无所不见闻觉识</b>；六度摄一切善法，般若为本能生五眼。</p>''')
    emit_range(J[1], J[2] - 1)
    H.append('</section>')

    # —— 叁 神通波罗蜜 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>神通波罗蜜 · 六通不着</h2>
    <span class="meta">一经 · 二目 + 一回合 · 约{chars(J[2], J[3])}千字</span></div>
    <p class="lead">【经】六神通逐一展开：如意、天耳、他心、宿命、天眼、漏尽——每通皆「先说其相，后皆说空」。<b>不着</b>是关键词：自性空故、离故、无生故，不作是念「我得神通」，除为萨婆若心。【论】大乘海中菩萨宝珠喻；<b>神通之辩</b>：力至四禅何但言至梵世？外道二事错：起吾我心、着是神通。</p>''')
    emit_range(J[2], J[3] - 1)
    H.append('</section>')

    # —— 肆 六度净萨婆若道 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>六度净萨婆若道</h2>
    <span class="meta">一经 · 一目 · 约{chars(J[3], J[4])}千字</span></div>
    <p class="lead">【经】住一度净萨婆若道：毕竟空故不生悭心、罪不罪不着、不瞋、不懈、不乱不味、不痴——无施无受、非戒非犯、不智不愚。【论】毕竟空中无有悭贪，根本断故具足檀；行六度<b>得何等利益</b>——骂称无异如金刚山，无生法中无有骂者害者恭敬者。</p>''')
    emit_range(J[3], J[4] - 1)
    H.append('</section>')

    # —— 伍 等心 · 诸佛护念 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>等心 · 诸佛护念</h2>
    <span class="meta">一经 · 一目 · 约{chars(J[4], J[5])}千字</span></div>
    <p class="lead">【经】一切众生中生等心→得一切诸法等→立一切众生于诸法等中；现世为诸佛所念，眼终不见不爱色。【论】众生等与法等互释——慈愍四生是众生等，观身不见身是法等；<b>爱着生念皆是虚妄，唯诸佛念是为实念</b>；福德无量故心柔软，破长短男女入一相无相。</p>''')
    emit_range(J[4], J[5] - 1)
    H.append('</section>')

    # —— 陆 三百比丘施衣 · 两度微笑 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>三百比丘施衣 · 两度微笑</h2>
    <span class="meta">一经 · 一目 + 三回合 · 约{chars(J[5], i_cap70)}千字</span></div>
    <p class="lead">【经】三百比丘以所著衣上佛发菩提心，佛微笑授记六十一劫作佛号大相；十千人发愿生净佛世界，佛复微笑记庄严王佛。【论】<b>施衣之辩三回合</b>：三衣不应少何以非破戒（四解·世谛结戒非第一义）？佛何以微笑（笑有八种，今见希有）？阿难何以常问佛笑？</p>''')
    emit_range(J[5], i_cap70 - 1)
    H.append('</section>')

    # —— 柒 叹度品 · 般若十六异名 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>叹度品 · 般若诸异名</h2>
    <span class="meta">一经 · 一目 + 五回合 · 约{chars(i_cap70, i_cap60)}千字</span></div>
    <p class="lead">【经】舍利弗目连须菩提摩诃迦叶率四众赞般若：摩诃·尊·第一·胜·妙·无上·无等·无等等·如虚空……十六异名；佛印可「如是！如是！」——因菩萨来故，世间饮食衣服诸乐具皆由菩萨有。【论】<b>叹度之辩五回合</b>：何以止说四人名／所作已办何以复赞／释迦文何以别说／因菩萨有饮食人何须力作／乐是结使处何以教此乐（好心作井喻）。</p>''')
    emit_range(i_cap70, i_cap60 - 1)
    H.append('</section>')

    # —— 捌 舌相品 · 命须菩提 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>舌相品 · 命须菩提</h2>
    <span class="meta">一经 · 一目 + 三回合 · 约{chars(i_cap60, i_volend)}千字</span></div>
    <p class="lead">【经】世尊出舌相遍覆三千大千世界，光中十方菩萨来集，十万亿人得无生忍，佛三度微笑授记觉花佛。【论】<b>舌相之辩三回合</b>：初品已出舌相何以重出（法会非一日一坐说）？舍利弗何所少而命须菩提？目连迦叶甚多何以不次第皆语？——须菩提二因缘大：无诤定·深行空。</p>''')
    emit_range(i_cap60, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    CH_BY_SEC = [CHAIN[0:8], CHAIN[8:11], CHAIN[11:13], CHAIN[13:14], CHAIN[14:15],
                 CHAIN[15:16], CHAIN[16:17], CHAIN[17:18]]
    for sid, stitle, chs in [('sec-1', '壹 法眼净', CH_BY_SEC[0]),
                             ('sec-2', '贰 佛眼净', CH_BY_SEC[1]),
                             ('sec-3', '叁 神通波罗蜜', CH_BY_SEC[2]),
                             ('sec-4', '肆 六度净萨婆若道', CH_BY_SEC[3]),
                             ('sec-5', '伍 等心·诸佛护念', CH_BY_SEC[4]),
                             ('sec-6', '陆 三百比丘施衣·两度微笑', CH_BY_SEC[5]),
                             ('sec-7', '柒 叹度品·般若诸异名', CH_BY_SEC[6]),
                             ('sec-8', '捌 舌相品·命须菩提', CH_BY_SEC[7])]:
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷四十·往生品下）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 40  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷四十</b>（往生品·下）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>往生品至此卷收束，随后进入<b>叹度品第五</b>（般若的十六个异名）与<b>舌相品第六</b>（放舌放光、命须菩提说空）。主线是<b>五眼的收官</b>：法眼判众生根机与菩萨行位，佛眼尽知尽见——「无法不见、无法不闻、无法不知、无法不识」至此圆满。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：六神通「先说相后说空」</h3>
    <p>叁章六神通段是本卷最齐整的义理表演：如意·天耳·他心·宿命·天眼·漏尽，每一通都是同一套三步——示神通之相→明自性空故不着→「除为萨婆若心」。故事有<b>宝华佛观二菩萨</b>（释迦一足立七日超越九劫）与<b>三百比丘施衣两度微笑</b>授记。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替八次，卷中换题两次（叹度品·舌相品）。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章法眼之辩与宝华佛故事（15 分钟）→ ② 贰章佛眼之辩＋五眼互见（15 分钟）→ ③ 叁章六神通选读如意通一通看三步式（10 分钟）→ ④ 陆章施衣之辩（10 分钟）→ ⑤ 柒章叹度之辩与十六异名（15 分钟）→ ⑥ 捌章舌相之辩（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">六神通：先说相，后说空</div><div class="sub">不着神通，除为萨婆若心</div><div class="tap">点击展开</div></div>
    <div class="back">每通三步：示相（动地、一身多身、履水凌虚）→ 说空（神通事及己身皆不可得，自性空故、离故、无生故）→ 结誓（不作是念「我得神通」，除为萨婆若心）。外道神通不及圣人，正因二事错：起吾我心、着是神通。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">五眼互见，唯佛遍知</div><div class="sub">月亮虽大，于日不现</div><div class="tap">点击展开</div></div>
    <div class="back">肉眼见近不见远见粗不见细；天眼见而不见实相；慧眼见空而不知度生道；法眼知道种而未成佛——层层互见各有所局。十住菩萨于余菩萨为大，比于佛不能遍知，如月光明虽大于日则不现。慈悲无缘最胜，故亦名佛眼。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">世谛结戒，非第一义</div><div class="sub">施衣非破戒·乐非结使根</div><div class="tap">点击展开</div></div>
    <div class="back">诸比丘闻般若踊跃施衣，虽违「三衣不应少」而无破戒罪——佛法毕竟空无所著，为世谛故结戒。菩萨教众生人天之乐亦无咎：好心作井，盲人堕死作者无罪；为免众生于罪故先与乐，正忆念故乐为善福因缘。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="末后身菩萨或从精进智慧门入佛道、暂息悲心（如贵人衣多或时着一）；又为破增上慢者与长寿天龙鬼神的断灭见——若见有业因不受报便生邪见，故佛以方便力现受报现现有魔，虽无罪因缘实魔不来。"><b>问一</b>末后身菩萨已近佛位，为什么还会受恶业报、有魔来坏？</div>
  <div class="qz" data-a="因为诸功德皆与慧眼相应故通名为眼；慈悲心三种——凡夫众生缘、声闻菩萨初众生缘后法缘、诸佛善修毕竟空故名无缘——无缘最胜，是故慈悲亦名佛眼。"><b>问二</b>大慈大悲不是「眼」，为什么经里也算作佛眼？</div>
  <div class="qz" data-a="不必然是破戒：或施衣时佛尚未结戒；或有净施衣心生当受；或多知多识即能更得事不经宿；或闻菩萨檀波罗蜜功德与般若相应心大踊跃。诸比丘知毕竟空断法爱——为世谛故结戒，非第一义，故无破戒罪。"><b>问三</b>「三衣不应少」——三百比丘施衣供佛，为什么不算破戒？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四十一</b>　释三假品第七：菩萨但有名字——「三假」施设（法假·受假·名假）逐层拆解：从五众和合说为菩萨，到名字性离、假名不碍实相，般若由此正式进入「但有名字谓为菩萨」的名相拆解场。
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
<div class="credits">生成自 split/40.md 双语对勘版与 split/40.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷四十（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d40-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d40-trans')}catch(e){}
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
<title>大智度论 · 卷四十 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第四十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">释往生品第四之下 — 法眼净 — 佛眼净 — 神通波罗蜜 — 六度净道 — 等心护念 — 施衣微笑 — 叹度品 — 舌相品</div>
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
