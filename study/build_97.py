#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十七 · 萨陀波仑品之余 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / v-jing / jing_next（build_55/85 先例）；品题 caption（build_85 先例）。
本卷经文为纯叙事（常啼东行·空中佛现·众香城·昙无竭），论释以本生故事问答
（忘问七日、丧子喻、生身法身之辩）与五十三昧门逐条释为主。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/97.md')
NOTES = os.path.join(ROOT, 'split/97.notes.md')
OUT = os.path.join(ROOT, 'study/97.html')

sys.argv = ['build_97.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十六重推进 ----------------
CHAIN = [
    # —— 壹 经一 · 受教东行，空中佛现（4–12）——
    ('受教东行·住而不起', '“尔时，萨陀波仑菩萨受是空中教', 4,
     '受空中教东行，旋即自问：何处去？从谁闻？——住念般若，七日七夜不起。'),
    ('丧子之喻', '“须菩提！譬如人有一子卒死', 5,
     '如人独子卒死唯怀懊恼不生余念——萨陀波仑亦无一异心，但念般若。'),
    ('空中佛现·指示众香城', '“须菩提！萨陀波仑菩萨如是愁', 6,
     '愁念时空中佛现身：过去诸佛求般若亦如是；东行五百由旬有众香城——七宝庄严如画。'),
    ('昙无竭宫·四园八池', '“‘善男子！是众香城', 7,
     '众香城大高台上昙无竭宫舍：常喜离忧华饰香饰四园，贤上欢喜安隐等八池。'),
    ('婇女五欲·日三时说法', '“‘昙无竭菩萨与六万八千婇女', 8,
     '昙无竭五欲具足共相娱乐，而日三时于大法座说般若——听受持诵书正观行者皆不退转。'),
    ('毒箭之喻·唯念见师', '“尔时，萨陀波仑菩萨摩诃萨欢', 11,
     '如人中毒箭更无余念，唯念良医拔箭——萨陀波仑唯愿见昙无竭，闻般若断诸有心。'),
    ('念师得五十三昧', '“是时，萨陀波仑菩萨于是处住', 12,
     '住念昙无竭，一切法中得无碍知见，无量三昧门现在前——诸法性观乃至见诸佛五十三昧。'),
    # —— 贰 论一 · 忘问七日与佛现·众香城（18–38）——
    ('七日住待·小儿得味', '答曰：如本于空闲处', 18,
     '声已灭何以住七日？——欲如本一心冀更闻声；如小儿得少味着味啼泣，求般若味未通达。'),
    ('丧爱子喻·法味未足', '答曰：般若波罗蜜于诸法中第一实', 22,
     '般若第一实，得少气味未具足故忧愁如丧爱子；子报恩极一世，般若之益至无量世成佛。'),
    ('非真佛·是像现耳', '答曰：有人言：非真佛', 26,
     '空中佛是何等佛？——或诸佛遣化或大菩萨现作；福德成就故见身，不即度者应从昙无竭度故。'),
    ('佛赞善哉·安慰勤苦', '“佛赞言善哉”者', 27,
     '赞其至意求知去处；安慰言：因时皆苦受果时乐，思惟诸佛功德果报以自劝勉。'),
    ('众香城在无佛世界', '答曰：过去佛灭度后', 29,
     '众香城在何处？——过去佛灭后遗法不遍阎浮提，众生有闻法因缘处则到；国丰多七宝故。'),
    ('昙无竭·法盛为王', '答曰：“郁伽陀”', 32,
     '昙无竭（法盛）随众生意说法令种善根；其国无王人民无吾我，唯以昙无竭为王——大菩萨为度生故生此国。'),
    ('生身菩萨·受欲不失定', '答曰：有人言：是生身菩萨', 35,
     '生身法身之辩（上）：生身得实相禅定神通力，为摄众生受五欲而不失禅定——如人避热在泥中卧。'),
    ('法性生身·金翅鸟喻', '有人言：是菩萨是法性生身', 36,
     '生身法身之辩（下）：能令十方佛称赞、遣人从受得六万三昧——知是大菩萨法性生身；因缘熟故来度。'),
    ('毒箭入心·断诸有心', '尔时，萨陀波仑闻空中佛教', 37,
     '毒箭在身更无余念：苦痛急、毒不速出则失命——邪疑箭毒伤心，闻昙无竭能拔；「所有心」即取相着。'),
    ('目睹佛身·得无碍知见', '萨陀波仑目睹佛身', 38,
     '从佛闻教得法喜，离五欲喜，得一切法中无碍知见——「无碍」如萨陀波仑力所得，非佛无碍。'),
    # —— 叁 论二 · 五十三昧门释（39–54）——
    ('性观·性不可得·破无明', '“诸法性观三昧”者', 39,
     '能观诸法实性；得性而不住性不得决定相；破与常乐我净相应的无明，但观无常空无我。'),
    ('不异·不坏·照明·离闇', '“诸法不异三昧”者', 42,
     '观一切法一相无相；如法性实际无为相故名不坏，为佛道故不证；总别相知一切法；破厚无明名离闇。'),
    ('如幻威势·镜像·语言', '“如幻威势三昧”者', 44,
     '如大幻师转一国人心；观三界如镜中像虚诳无实；能解众生语言、转瞋心令欢喜。'),
    ('无碍解脱·离尘垢', '“得无碍解脱三昧”者', 46,
     '一切法中得无碍智慧；烦恼结使尘垢皆灭——即是无生法忍三昧；见世谛第一义谛知诸法。'),
    ('无碍顶·虚空·金刚', '“诸法无碍顶三昧”者', 47,
     '如山顶遍观四方普见诸法；身及外法皆如虚空得自在；如金刚破诸山，直破障般若法至佛道。'),
    ('胜一切·花庄严·断疑', '“胜一切众生三昧”者', 49,
     '于着心凡夫乃至未得三昧者中最胜；见十方佛雨宝莲华；虽未得佛，能断一切众生所疑。'),
    ('无分别见·离诸见', '“诸法无分别见三昧”者', 51,
     '分别诸法即生憎爱，得三昧则不作分别；六十二见乃至佛见法见涅槃见皆名「见」——取相生着故。'),
    ('不着三界·见诸佛', '“不着三界三昧”者', 53,
     '身在三界心常在涅槃；放光照十方；虽未得天眼天耳而能见十方佛咨问所疑。'),
    ('住三昧见十方佛', '萨陀波仑住如是等三昧中', 54,
     '收束：住如是等三昧中，即见十方无量阿僧祇诸佛在大众中为诸菩萨说般若波罗蜜。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('忘问之辩', [
        ('问曰：萨陀波仑何以忘',
         '大欢喜覆心，何以忘问？',
         '答：大欢喜（或大忧愁）覆心故忘——人于二事皆易忘。'),
        ('问曰：空中声已灭',
         '声已灭，何以住七日不更求？',
         '答：欲如本一心冀更闻声断疑；如小儿得少味更复啼泣。'),
        ('问曰：何以乃至七日',
         '何以第七日佛身乃现？',
         '答：如大渴乃知水美——三日精进未深，过七恐忧愁妨心。'),
    ], 21),
    ('丧子之喻', [
        ('问曰：萨陀波仑何以愁忧乃尔',
         '何以愁忧如丧爱子？',
         '答：般若第一实，得少气味未具足故忧愁；子报恩一世，般若之益至成佛——种种因缘喻差别相。'),
    ], 24),
    ('佛现之辩', [
        ('问曰：空中佛现，是何等佛',
         '空中佛是真佛吗？为何不即度？',
         '答：非真佛，是像现耳——福德成就故见身；与昙无竭世世因缘，应从彼度（有人应从舍利弗度，佛现身亦不悟）。'),
    ], 28),
    ('众香城之辩', [
        ('问曰：众香城在何处',
         '众香城究竟在哪里？',
         '答：过去佛灭后遗法不遍阎浮提，有闻法因缘处则到；国丰多七宝故以七宝作城。'),
        ('问曰：萨陀波仑因缘，已具闻于上',
         '昙无竭是何因缘？',
         '答：「郁伽陀」秦言盛、「达磨」言法——随众生意说法故号法盛；国无王，唯以菩萨为王。'),
        ('问曰：昙无竭菩萨为是生身',
         '生身还是法身？化身何用婇女？',
         '答：两说——生身菩萨受欲不失禅定（如避热卧泥）；或法性生身变化而度（如金翅鸟应时来食）。'),
    ], 37),
    ('破无明之辩', [
        ('问曰：若是菩萨破一切法中无明',
         '既破无明，何用更至昙无竭所？',
         '答：破无明有多种——遮令不起亦名破；无明种数甚多，菩萨所破分乃至佛所破分，如灯喻。'),
    ], 42),
]

PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：若是菩萨破一切法中无明'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 56, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [3] and lun_mk == [14], f'经论标记异常: {jing_mk}/{lun_mk}'

CHAIN_MAP = {}
for n, (lab, anchor, exp, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i == exp, f'链{n}锚点错位: {anchor} -> {i} (期望 {exp})'
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    assert isinstance(gend, int)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else gend
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {15, 17, 19, 21, 24, 28, 31, 33, 40}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 1, 2}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has = ' has-trans' if t else ''
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{has}"{attrs}>{rail}'
            f'<span class="who">{VOICE[voice]}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card(b):
    inner = bt.termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def emit_range(s, e, covered, jing=False):
    lr = [r for r in ROUND_SPANS if s <= r[0] <= e]
    assert all(b2[0] >= a[1] for a, b2 in zip(lr, lr[1:])), '回合区间重叠'
    k = 0
    jing_mode = jing
    open_stack = []
    for i in range(s, e + 1):
        b = BLOCKS[i]
        o = b['orig']
        o0 = o.lstrip('◎')
        while open_stack and lr[open_stack[-1]][1] <= i:
            H.append('</div></div>'); open_stack.pop()
        while k < len(lr) and lr[k][0] == i:
            _, _, gname, lab, lead, rno = lr[k]
            H.append(f'<div class="round"><div class="rtag"><span class="rg">{gname}</span>'
                     f'<span class="rl">回合 {rno} · {lab}</span>'
                     + (f'<em class="rn">{lead}</em>' if lead else '')
                     + '</div><div class="rbody">')
            open_stack.append(k); k += 1
        if o0 == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0 == '【论】':
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o0), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if no:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            elif len(o0) <= 60:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            covered.add(i); continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note)); RENDER_LOG.append((i, 'seg'))
        covered.add(i)
    while open_stack:
        H.append('</div></div>'); open_stack.pop()

H = []
RENDER_LOG = []

# ---------------- 章节结构 ----------------
def chat(s, e):
    return sum(len(BLOCKS[i]['orig']) for i in range(s, e + 1))

def zishu(s, e):
    n = chat(s, e)
    return f'约{n // 1000}千字' if n >= 1000 else f'约{n}字'

a1 = lun_mk[0]
a2 = idx('“诸法性观三昧”者')
assert a1 == 14 and a2 == 39

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, 54)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 54
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, False, False]

SECTIONS = [
    ('壹', '经一 · 受教东行：啼哭七日与空中佛现', '经 · 萨陀波仑品(余) · ' + zishu(*SEC_BOUNDS[0]),
     '纯叙事的一段经文：萨陀波仑受空中教东行，忽忆未问去处，如丧独子般啼哭七日七夜；'
     '空中佛现，指示五百由旬外的众香城——七宝城池如画，昙无竭菩萨宫舍在上，'
     '日三时说般若；萨陀波仑唯念见师如念拔毒箭，念师之顷五十三昧门现在前。'),
    ('贰', '论一 · 本生问答：忘问、丧子喻与生身法身', '论释 · 五回合 · ' + zishu(*SEC_BOUNDS[1]),
     '龙树以问答逐事释经：何以忘问（大欢喜覆心）、何以七日（如大渴乃知水美）、'
     '何以如丧爱子（般若第一实，得少气味未具足）；空中佛是像现非真佛，'
     '应从昙无竭度故不即度；末辨昙无竭是生身还是法性生身——两说并存。'),
    ('叁', '论二 · 五十三昧门：逐条释名', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[2]),
     '五十三昧一一释名：性观、性不可得、破无明、不异、不坏、照明、离闇、如幻威势、'
     '如镜像、无碍顶、如金刚、离诸见、不着三界、见诸佛——念昙无竭菩萨之顷，'
     '般若法门次第现前；住是三昧中即见十方诸佛。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷九十七 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">萨陀波仑品(余) — 啼哭七日 — 空中佛现 — 众香城 — 昙无竭 — 毒箭之喻 — 五十三昧门</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十七：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 97
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十七</b>（萨陀波仑品之余）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷是般若经卷末本生故事的正场：常啼菩萨受空中教东行，因未问去处而<b>啼哭七日七夜</b>；空中佛现身指示<b>众香城</b>——昙无竭菩萨五欲具足而日三时说般若。萨陀波仑念师如念拔毒箭，一念之顷<b>五十三昧门</b>现在前，即见十方诸佛。论释逐事设问，兼辨昙无竭是生身还是法性生身。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部，本卷经文为纯叙事），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>逐事求解。左侧<b>节点轨</b>标出全卷二十六重推进，紫签<b>回合</b>标出论中攻防。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（45–60 分钟）</h3>
    <p>① 经一叙事通读：啼哭七日与空中佛现（15 分钟）→ ② 论一：丧子喻、佛现之辩与生身法身之辩（20 分钟）→ ③ 论二：五十三昧门选读性观、破无明、如金刚、见诸佛（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">啼哭七日，如大渴知水美</div><div class="sub">大欢喜覆心故忘 · 得少味未足</div><div class="tap">点击展开</div></div>
    <div class="back">何以忘问？大欢喜覆心故。何以七日佛乃现？如人极渴方知水美——三日精进未深，过七恐忧愁妨心。求法之「渴」本身就是精进的刻度。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">空中佛是像现，度化看因缘</div><div class="sub">应从昙无竭度故不即度</div><div class="tap">点击展开</div></div>
    <div class="back">空中佛非真佛，是像现（或佛遣化、或菩萨现作）；佛不即度，因萨陀波仑与昙无竭世世因缘——有人应从舍利弗度，假使诸佛现身亦不悟。求法须对机，度化看因缘。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">念师一顷，五十三昧现前</div><div class="sub">毒箭入心 · 唯念拔除</div><div class="tap">点击展开</div></div>
    <div class="back">如人中毒箭更无余念，唯念良医——萨陀波仑唯念见昙无竭、闻般若「断诸有心」。念师之顷得无碍知见，五十三昧次第现前，即见十方诸佛：一心系念，即是法门。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="般若于诸法中第一实，是十方诸佛真实法宝；萨陀波仑得少气味未具足故忧愁。如丧爱子念其长大多所成办；且子报恩极一世，般若之益至无量世乃至成佛。"><b>问一</b>萨陀波仑何以愁忧如丧爱子？</div>
  <div class="qz" data-a="答云「有人言非真佛，是像现耳」——先福德未成故但闻声，七日一心念佛功德成故得见身。不即度者，与昙无竭世世因缘、应当从彼度故；应机度化，非佛有吝。"><b>问二</b>空中佛是真佛吗？佛为何不即度他？</div>
  <div class="qz" data-a="两说并存：一说生身菩萨，得实相禅定神通力，为摄众生受五欲而不失禅定（如避热卧泥）；一说法性生身，为度众香城人变化而度——能令十方佛称赞、令人得六万三昧故。"><b>问三</b>昙无竭是生身还是法性生身？化身何用婇女？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十八</b>　〈萨陀波仑品〉之终（昙无竭品）：萨陀波仑卖身求供养、见昙无竭七岁入定、散华供养与得诸三昧——常啼求法的最后一程将在卷九十八收束。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd97-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/97.md 双语对勘版与 split/97.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十七</div>',
              FOOT, count=1, flags=re.S)

# ---------------- 组装 ----------------
H.clear()
covered = set()
H.append(HEAD)
H.append(MAP)
H.append(INTRO)

for k, (num, title, meta, lead) in enumerate(SECTIONS):
    s, e = SEC_BOUNDS[k]
    H.append(f'''<section class="chapter" id="sec-{k}">
<div class="ch-head"><span class="num">{num}</span><h2>{title}</h2><span class="meta">{meta}</span></div>
<p class="lead">{lead}</p>''')
    emit_range(s, e, covered, jing=SEC_JING[k])
    if k == len(SECTIONS) - 1:
        H.append('<div class="caption">大智度论卷第九十七'
                 '<span class="ctrans">《大智度论》第九十七卷</span></div>')
        RENDER_LOG.append((55, 'caption'))
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split(' · ')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(55)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(56)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(56)), '有段落未落盘'
assert covered == set(range(56)), f'段落覆盖异常: 缺 {sorted(set(range(56)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
