#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十八 · 魔事品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/68.md')
NOTES = os.path.join(ROOT, 'split/68.notes.md')
OUT = os.path.join(ROOT, 'study/68.html')

sys.argv = ['build_68.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十一站 ----------------
CHAIN_TOTAL = 21
CHAIN = [
    # —— 壹 经一 · 魔事清单 ——
    ('云何魔事·总问', '慧命须菩提白佛言',
     '须菩提问：求佛道何以生诸留难？——佛答：乐说辩不即生，当知是菩萨魔事。'),
    ('乐说辩不即生', '须菩提言：“世尊！何因缘故',
     '行六度时难具足六波罗蜜，魔得其便——该说法时说法说不出来。'),
    ('乐说辩卒起', '“复次，须菩提！乐说辩卒起',
     '不当说而突然乐说、着乐说法——辩才太旺同样是魔事：魔有两面手。'),
    ('书经慢心·戏笑不敬', '“复次，须菩提！书是般若波罗蜜经时',
     '书经时偃蹇傲慢、戏笑乱心、轻笑不敬、心乱不和合——四种书写之魔。'),
    ('不得滋味·弃舍而去', '“复次，须菩提！善男子、善女人作是念',
     '「我不得是经中滋味」便弃舍去——般若味淡，尝不出就走的也是魔事。'),
    ('受持读诵·同类四过', '“复次，须菩提！受持般若波罗蜜',
     '受持、读、诵、正忆念时：偃蹇、形笑、轻蔑、散乱、不和合——与书经对观。'),
    ('不与受记·未入法位', '何因缘故不与受记',
     '须菩提追问：佛大悲，何故不为弃去者授记？——未入法位者，诸佛不与受记。'),
    ('无名字·念念却一劫', '“复次，须菩提！闻说般若波罗蜜时',
     '念「经中无我名字、无我生处」而起去——起念多少，念念却一劫。'),
    # —— 贰 论释一 · 四种魔 ——
    ('相违即怨贼', '释曰：一切有为法，各有增上',
     '水火相消、草木相害——众生与菩萨作怨；菩萨身是有为法，故能作留难。'),
    ('四种魔', '如是诸难事，佛总名为魔',
     '烦恼魔、五众魔、死魔、天子魔——秦言能夺命者，亦夺智慧命。'),
    ('佛答乐说魔事', '是故须菩提问佛',
     '释经「乐说辩不即生」：听者种种猜疑心坏；魔入阿难心，佛三问三不答。'),
    # —— 叁 经二 · 学余经舍般若 ——
    ('学余经不至萨婆若', '“复次，须菩提！菩萨学余经',
     '学声闻经而弃般若，终不能至一切智——舍根攀枝叶，是菩萨魔事。'),
    ('七喻舍深取浅', '“须菩提！譬如狗不从大家',
     '狗反从仆索食、见象观迹、见海求牛迹水、造帝殿量日月、见轮王取小王相、得百味食谷饭、持摩尼比水精——七喻连发。'),
    ('乐说不如法事', '“复次，须菩提！是求佛道善男子',
     '书经时乐说色声香味乃至六度——般若中无乐说相；无说无示才是法性。'),
    ('般若不可书', '是般若波罗蜜可书耶',
     '须菩提问：般若可书吗？——自性无故不可书；执「无法是般若」、着「我书般若」亦是魔事。'),
    ('恶魔持深经来', '恶魔方便持诸余深经',
     '恶魔以声闻深经转菩萨心，使成阿罗汉——有方便者不贪着；般若中广说菩萨方便道。'),
    # —— 伍 经三 · 两不和合 ——
    ('两不和合·二心相违', '“复次，须菩提！听法人欲书',
     '听者欲学而师不说、师欲说而听者不受、一贵利养一少欲、一头陀一头陀不行——四组不和合皆是魔事。'),
    # —— 陆 论释三 · 十二头陀 ——
    ('内外和合·师徒同心', '释曰：一切有为法，因缘和合故生',
     '如攒燧求火，钻与火母二缘得火——书持般若亦须师徒同心同事乃成。'),
    ('头陀不名为戒', '复次，是二人皆有信、有戒',
     '十二头陀不名为戒：能行则戒庄严，不能行不犯戒——如布施行不行皆无罪。'),
    ('十二头陀逐释', '十二头陀者，行者以居家多恼乱',
     '阿兰若、乞食、纳衣、一食、节量、不饮浆、冢间、树下、露地、常坐、次第乞、三衣——逐支释疑。'),
    ('佛法以智慧为本', '佛法唯以智慧为本',
     '头陀是助道随道之行，不以苦为先——佛常以头陀为本，不得已乃听余事。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('四魔之辩', [
        ('问曰：一五众魔摄三种魔',
         '一五众魔摄三魔，何以别说四？',
         '答：实是一魔，分别其义故有四：烦恼近夺命、天魔力势大、死魔无能免者。'),
        ('问曰：是魔何以恼乱行道者',
         '魔何以偏恼乱行道者？',
         '答：三魔不相远离——有五众则有烦恼，五众烦恼和合，天魔得其便。'),
    ], '是故须菩提问佛'),
    ('辩才之辩', [
        ('问曰：如乐说辩不即生可是魔事',
         '辩不生是魔事，辩卒起何以也是？',
         '答：爱法着法、求名自恣——无有义理，如逸马难制、大水暴涨众秽浑杂。'),
    ], '复次，是般若波罗蜜为破憍慢故出'),
    ('滋味之辩', [
        ('问曰：上诸事中，何以但问',
         '诸魔事中何以只问「不得滋味」？',
         '答：圣人所说异于凡夫，凡夫不得滋味；信根薄故不能信空无相无作，余者易解不问。'),
    ], '须菩提问：“若尔者'),
    ('三十七品之辩', [
        ('问曰：三十七品',
         '三十七品般若经中亦有，何以名声闻经？',
         '答：摩诃衍与毕竟空合、心无所著、不舍萨婆若大悲心；声闻经为小乘证故说。'),
    ], '复次，菩萨行般若波罗蜜故'),
    ('不如法之辩', [
        ('问曰：五欲生五盖',
         '五欲不应乐说可解，六度乃至无上道何以也判「不如法」？',
         '答：不如般若实相——实相中无定相法，染着心取相乐说即是着。'),
    ], '诸佛及菩萨，以大悲心故'),
    ('不可书之辩', [
        ('问曰：若般若波罗蜜毕竟空',
         '般若毕竟空不可书，则不应有魔事？',
         '答：知无所有是般若相、执「我书般若」，此着心即是魔事；空亦复空。'),
    ], '若人知般若波罗蜜相'),
    ('何以作师之辩', [
        ('问曰：若五盖覆心故不欲说',
         '五盖覆心不欲说，何以还作师？',
         '答：着世间乐不能自行；弟子欲行而不能知，更无余处，必咨此人。'),
    ], '或时师悲心发故'),
    ('听法者之辩', [
        ('问曰：若不欲受持',
         '不欲受持，何以名为听法者？',
         '答：少多听受读诵，不能究竟成就——但名听法。'),
    ], '若二人善心共同'),
    ('头陀之辩', [
        ('问曰：一人何以故不能',
         '头陀非戒，何以有人不能行？',
         '答：佛所结戒弟子受持；头陀能行则庄严，不能行不犯戒——如布施无强制的福。'),
    ], '十二头陀者'),
]

PREF_LEADS = {}
STORIES = []
CUES = ()
# 真疑难：标「问难」
NANnan = {
    '问曰：一五众魔摄三种魔', '问曰：如乐说辩不即生可是魔事',
    '问曰：三十七品', '问曰：五欲生五盖',
    '问曰：若般若波罗蜜毕竟空', '问曰：若五盖覆心故不欲说',
}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 120, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
_chain_prev = -1
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    assert i > _chain_prev, f'链锚点非单调: {anchor} @ {i}'
    _chain_prev = i
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    e = gend if isinstance(gend, int) else idx(gend)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else e
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {s for s, _, _, _, _, _ in ROUND_SPANS
         if BLOCKS[s]['orig'].startswith('问曰：')}
assert len(QCARD) == 10, f'问卡数异常: {len(QCARD)}'

CAPTION = {0, 1, 2, 83}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has = ' has-trans' if t else ''
    is_nan = voice == 'q' and b['orig'].startswith(tuple(NANnan))
    kind = ' nan' if is_nan else ''
    vtag = '问难' if is_nan else VOICE[voice]
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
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

def emit_range(s, e, covered):
    lr = [r for r in ROUND_SPANS if s <= r[0] <= e]
    assert all(b2[0] >= a[1] for a, b2 in zip(lr, lr[1:])), '回合区间重叠'
    k = 0
    jing_mode = False
    jing_first = False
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
        if o0.strip() == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0.strip() == '【论】':
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if jing_first and no is None and len(o0) <= 60 and '造' not in o0[:6]:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            jing_first = False
            covered.add(i); continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note))
        covered.add(i); RENDER_LOG.append((i, 'seg'))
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

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].strip() == '【论】']
assert jing_mk == [3, 41, 84], f'经标记异常: {jing_mk}'
assert lun_mk == [15, 62, 90], f'论标记异常: {lun_mk}'
assert BLOCKS[83]['orig'].lstrip('◎').startswith('大智度论释两不和合品第四十七')
assert BLOCKS[119]['orig'].strip() == '大智度论卷第六十八'

SEC_BOUNDS = [(0, 14), (15, 40), (41, 61), (62, 82), (83, 89), (90, 118)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 118
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert all(a < b2 for a, b2 in SEC_BOUNDS), '章节起点须单调递增'

SECTIONS = [
    ('壹', '卷首 · 魔事品第四十六', '经一 · 十一段',
     '须菩提问：求佛道何以生诸留难？佛的答案出人意料——乐说辩才「不生」是魔事，'
     '「卒起」也是魔事；书经慢心、尝不出滋味弃去、以「经中无我名字」起去……'
     '一张修行留难的清单，条条落在心上。'),
    ('贰', '论释一 · 怨贼与四种魔', zishu(*SEC_BOUNDS[1]) + ' · 四次问答',
     '龙树先立总纲：相违即怨贼，菩萨身是有为法故能作留难；再总说四种魔——'
     '烦恼、五众、死、天子，秦言「能夺命者」。随后逐条释经：魔入阿难心，'
     '佛三问三不答；着乐说法如逸马难制。'),
    ('叁', '经二 · 学余经，舍根攀枝叶', '经二 · 二十段',
     '学声闻经而弃般若，终不能至萨婆若。佛连发譬喻：狗从仆索食、见象观迹、'
     '见海求牛迹水、造帝殿量日月——末说般若自性无、不可书；恶魔更持声闻深经来转菩萨心。'),
    ('肆', '论释二 · 根茎枝叶与着心之魔', zishu(*SEC_BOUNDS[3]) + ' · 三回合攻防',
     '三十七品般若经中亦有，何以名声闻经？——摩诃衍与毕竟空合故。「不如法」'
     '者不如般若实相；毕竟空不可书，然执「无所有是般若」亦是魔事——空亦复空。'),
    ('伍', '经三 · 两不和合品第四十七', '经三 · 五段',
     '换题〈两不和合品〉：听者欲学而师懈堕、师欲说而听者不受、一贵利养一少欲、'
     '一受头陀一不受——二心不和，书持般若皆不得成，当知是魔事。'),
    ('陆', '论释三 · 内外和合与十二头陀', zishu(*SEC_BOUNDS[5]) + ' · 三次问答',
     '如攒燧求火，二缘和合方得火——书持般若须师徒同心。头陀不名为戒，'
     '能行则庄严；十二支逐释：阿兰若至但三衣，皆助道之行——佛法唯以智慧为本，不以苦为先。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十八 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">魔事品 — 留难清单 — 四种魔 — 舍根攀枝叶 — 两不和合 — 十二头陀</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十八：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 68
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十八</b>（魔事品 · 两不和合品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>〈魔事品〉是一张修行留难的<b>全景清单</b>：乐说辩不生、辩才卒起、书经慢心、不得滋味、师徒不和合——凡能沮坏菩萨道心的众生法、非众生法，总名为魔。下半卷借「学余经舍般若」的<b>七喻</b>与「两不和合」的师徒缘，把魔事落到日常。</p>
  </div>
  <div class="icard">
    <h3>四种魔怎么分？</h3>
    <p><b>烦恼魔</b>（百八烦恼）、<b>五众魔</b>（此身）、<b>死魔</b>、<b>天子魔</b>（欲界主）。「魔」秦言<b>能夺命者</b>——死魔夺身命，余魔亦作夺命因缘，更夺<b>智慧命</b>。三魔不相远离：有五众则有烦恼，烦恼起则天魔得其便。</p>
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
    <h3>本卷建议路线（45–75 分钟）</h3>
    <p>① 经一魔事清单通读（10 分钟）→ ② 论一：四种魔（15 分钟）→ ③ 经二<b>七喻</b>选读三喻（15 分钟）→ ④ 「毕竟空何以有魔事」之辩（10 分钟）→ ⑤ 两不和合与十二头陀（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">魔事两面：不生与卒起</div><div class="sub">该说不说 · 不该说偏说</div><div class="tap">点击展开</div></div>
    <div class="back">乐说辩不即生，听者种种猜疑心坏，是魔事；乐说辩卒起、着乐说法、自恣无义理，如逸马难制、大水暴涨众秽浑杂，也是魔事——魔事不在辩才多寡，在是否以般若摄心。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">舍根攀枝叶</div><div class="sub">般若是三藏根本</div><div class="tap">点击展开</div></div>
    <div class="back">学声闻经而弃般若，如舍根茎取枝叶——虽是木名而不中用。声闻经虽说实相而不了了；般若分明显现。恶魔更持声闻深经转菩萨心：有方便者不贪着，般若中广说菩萨方便道。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">头陀不名为戒</div><div class="sub">助道之行 · 智慧为本</div><div class="tap">点击展开</div></div>
    <div class="back">十二头陀能行则戒庄严、不能行不犯戒——如布施行则得福、不行无罪。佛法唯以智慧为本，不以苦为先；头陀是助道随道之行，佛常以头陀为本，不得已乃听余事。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="实是一魔，分别其义故有四：烦恼魔近于夺命（人因贪欲瞋恚故死），故别说；天子魔杂福德业故力势大、邪见力能夺慧命，故别说；死魔无常力大、一切无能免者，甚可畏厌，故别说。"><b>问一</b>一五众魔即可摄三种魔，何以别说四种？</div>
  <div class="qz" data-a="三十七品般若经中亦有，但摩诃衍中与毕竟空合、心无所著、不舍萨婆若与大悲心，为一切众生故说；声闻经则不尔，为小乘证故——名同而趣异。"><b>问二</b>三十七品、三解脱门《般若经》中也有，为何判为声闻经？</div>
  <div class="qz" data-a="毕竟空、无所有亦非般若相；若人知「无所有是般若波罗蜜相」，此知见即是魔事；用文字书般若而自念「我书般若」，此着心即是魔事——空亦复空，不可立「无法」为一相。"><b>问三</b>般若毕竟空不可书读，那「魔事」从何而起？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十九</b>　〈两不和合品〉之余与〈佛母品〉第四十八。般若何以名「佛母」？佛从般若中生、菩萨为佛之供给——母子之义的展开，将在下一卷进行。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd68-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/68.md 双语对勘版与 split/68.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十八</div>',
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
    emit_range(s, e, covered)
    if k == len(SECTIONS) - 1:
        H.append('<div class="caption">大智度论卷第六十八'
                 '<span class="ctrans">《大智度论》第六十八卷</span></div>')
        RENDER_LOG.append((119, 'caption'))
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split(' · ')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(119)
import collections as _c
_cnt = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(120)) - set(_cnt)) and not [i for i, n in _cnt.items() if n > 1], \
    f'段落未覆盖或重复: {sorted(set(range(120)) - set(_cnt))}'
assert sorted(i for i, _ in RENDER_LOG) == list(range(120)), '有段落未落盘'
assert covered == set(range(120)), f'段落覆盖异常: 缺 {sorted(set(range(120)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)

# div 配平自检
from html.parser import HTMLParser
class DivChecker(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth = 0; self.extra = 0
    def handle_starttag(self, tag, attrs):
        if tag == 'div': self.depth += 1
    def handle_endtag(self, tag):
        if tag == 'div':
            if self.depth: self.depth -= 1
            else: self.extra += 1
_dc = DivChecker(); _dc.feed(out_html)
assert _dc.depth == 0 and _dc.extra == 0, f'div 配平异常: 未闭合{_dc.depth} 多余{_dc.extra}'

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
