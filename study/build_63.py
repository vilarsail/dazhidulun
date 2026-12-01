#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十三 · 信谤品第四十一之余（兼叹净品第四十二起首） · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/63.md')
NOTES = os.path.join(ROOT, 'split/63.notes.md')
OUT = os.path.join(ROOT, 'study/63.html')

sys.argv = ['build_63.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷十九重推进 ----------------
CHAIN_TOTAL = 19
CHAIN = [
    ('摄三业·免受诸苦', '尔时，须菩提白佛言：“世尊',
     '须菩提承上卷破法之诫起问：应好摄身口意业——不见佛、不闻法、不近僧、堕贫穷，皆破法余报。'),
    ('口业问·破法重罪', '以积集口业故，有是破法重罪耶',
     '世间以身业为重、口业为轻——须菩提问：但以口业，得如是罪耶？佛可其意。'),
    ('破般若即破三宝正见', '是愚痴人在佛法中出家受戒',
     '破般若→破一切智→破佛宝法宝僧宝→破世间正见→破四念处乃至一切种智——一破破到底，得无量阿僧祇罪。'),
    ('破法四因缘之问', '毁呰破坏深般若波罗蜜，有几因缘',
     '愚痴人毁呰破坏深般若，有几种因缘？——佛答四：魔使、不信深法、随恶知识、瞋恚自高。'),
    ('口业之辩·意业为本', '问曰：口业是破法，何以言',
     '口业是破法，何以经言摄三业？——答：意业是口业之本，摄意则身口亦善。'),
    ('五部执决定相·如刀伤心', '是声闻人，着声闻法。佛法过',
     '佛灭五百岁后分五部，各执决定相；闻般若毕竟空，如刀伤心——于无得无著中作得作著。'),
    ('四因缘逐释·魔使为初', '所谓四因缘：“是人为魔所使”',
     '阿难得初道犹为魔娆、三不答佛，何况凡人？四魔中烦恼魔、自在天子魔多使众生破般若。'),
    ('难信难解·三类恶人', '是般若波罗蜜，不勤精进',
     '经二：不勤精进、不种善根、恶友相得之人难信难解——佛印可，更转入「不缚不解」的深义。'),
    ('色不缚不解·无所有性', '须菩提！色不缚不解',
     '何以不缚不解？无所有性故——三毒虚诳无自性则无缚，无缚亦无解；本际、后际、现在亦然。'),
    ('色净般若净·无二无别', '色净故，即般若波罗蜜净',
     '色净故般若净，般若净故色净——不二不别、无断无坏；我净众生净，亦复如是。'),
    ('缚解之辩·缚空解亦空', '三毒是“缚”，三解脱门',
     '缚若实有则不可解——三毒虚诳从和合生，无自性故无缚；缚空故解亦空，三解脱门亦空。'),
    ('果净之辩·不净观非实', '问曰：先说观色不净、无常等',
     '观不净得身念处，何言「果净知因净」？——答：不净观是初入门非实观，不入十六圣行。'),
    ('三毒实性净·因缘一串净', '淫净故色净乃至一切种智净',
     '经三连珠：淫瞋痴净故色净——三毒实性清净；无明净故诸行净，十二因缘一串清净到一切种智。'),
    ('三毒净之辩·实性清净', '佛说三毒是垢秽不净',
     '佛常说三毒垢秽，此中何言三毒净？——答：三毒实性清净故色等亦净；空即清净，展转皆净。'),
    ('破般若二种·调达祇域喻', '若不信般若堕地狱，信者得作佛',
     '破般若二种：谤「非佛说」者堕大地狱；着心论议者不名破。同是出血，调达得罪、祇域得福——存心异也。'),
    ('叹净品·毕竟净连珠', '尔时，舍利弗白佛言：“世尊',
     '卷中换题〈叹净品〉：舍利弗连珠发问——净甚深、净明、不相续、无垢、无得无著、无生、不生三界……佛皆答「毕竟净故」。'),
    ('净有二种·智净缘净', '释曰：“是净甚深”者',
     '净有二种：智慧净与所缘净相待而立；但离智离缘，诸法实相本自清净，有佛无佛常住不坏。'),
    ('我净故色净·我无所有', '须菩提白佛言：“世尊！我净',
     '经五换须菩提上场：我净故色净——我无所有故色无所有毕竟净；乃至果地功德，亦复如是。'),
    ('方便力·色不知色', '若菩萨摩诃萨行般若波罗蜜',
     '行般若者作是念「色不知色」——以方便力故，不作我施我持戒等念；十三空破诸法尽，名无所碍。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('口业与重问之辩', [
        ('问曰：口业是破法，何以言',
         '口业是破法，何以摄三业？',
         '答：意业是口业之本——摄意则身口亦善；身口善，意亦善。'),
        ('问曰：先以说破法因缘',
         '破法因缘前已说过，何以更问？',
         '答：先论中说今经中说；先不遍说，今遍广说。'),
    ], '所谓四因缘'),
    ('果净之辩', [
        ('问曰：须菩提说中，无有魔事',
         '须菩提说中无魔事，佛说何以益魔事？',
         '答：须菩提直说内外因缘不具足，佛今具足说故言「是人为魔所使」。'),
        ('问曰：先说观色不净、无常等',
         '观不净得身念处，何言果净知因净？',
         '答：不净观是初入门非实观，不入十六圣行；般若中常无常、净不净诸观皆灭。'),
    ], '复次，佛此中自说因缘'),
    ('三毒净之辩', [
        ('问曰：佛说三毒是垢秽不净',
         '三毒垢秽，何言三毒净？',
         '答：三毒实性清净故色等亦净——空即清净，一法为首展转皆净。'),
        ('问曰：若不信般若堕地狱',
         '五逆人信般若得成佛否？',
         '答：破般若二种——谤经者堕大地狱；着心论议者不名破；阿阇世王遇善知识除罪得记。'),
    ], '大智度论释叹净品第四十二'),
    ('毕竟空之辩', [
        ('问曰：上言“我无所有故',
         '上文说无所有，今何以说自相空？',
         '答：我假名生虚妄故说无所有；须陀洹果等无为法无生灭——有为着处说无所有，无为无邪行说自相空。'),
        ('问曰：常言“毕竟清净故”',
         '常言毕竟清净，今何以言毕竟空？',
         '答：毕竟空即是毕竟清净——以人畏空，故言清净。'),
        ('佛常答“毕竟空”，是故问',
         '毕竟空无知，云何名菩萨般若？',
         '答：知道种故——毕竟空但为破着心故说，非实空；以方便引导众生入毕竟空。'),
    ], '以内空故乃至自相空'),
]

NANnan = {
    '问曰：须菩提说中，无有魔事',
    '问曰：佛说三毒是垢秽不净',
    '问曰：若不信般若堕地狱',
    '佛常答“毕竟空”，是故问',
}

STORIES = []
PREF_LEADS = {}
CUES = ()

QCARD_ANCHORS = [
    '问曰：口业是破法，何以言', '问曰：先以说破法因缘',
    '问曰：须菩提说中，无有魔事', '问曰：先说观色不净、无常等',
    '问曰：佛说三毒是垢秽不净', '问曰：若不信般若堕地狱',
    '问曰：上言“我无所有故', '问曰：常言“毕竟清净故”',
    '佛常答“毕竟空”，是故问',
]

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
for b in BLOCKS:                      # 去掉品题段首的「◎」与论末的段尾「◎」
    if b['orig'].startswith('◎') and '【' not in b['orig'][:6]:
        b['orig'] = b['orig'].lstrip('◎')
    if b['orig'].endswith('◎'):
        b['orig'] = b['orig'][:-1].rstrip()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 151, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL
assert sorted(CHAIN_MAP) == [4, 5, 6, 7, 10, 14, 19, 25, 27, 31, 36, 45, 52, 58, 69, 79, 98, 116, 126], \
    f'链锚点定位异常: {sorted(CHAIN_MAP)}'

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    e = gend if isinstance(gend, int) else idx(gend)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else e
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b2[0] for a, b2 in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {idx(a): a for a in QCARD_ANCHORS}
assert sorted(QCARD) == [10, 17, 42, 45, 58, 69, 133, 141, 145], \
    f'问卡定位异常: {sorted(QCARD)}'

CAPTION = {0, 1, 2, 77, 150}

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
        rail = (f'<span class="rail" title="因缘 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    attrs, rail = '', ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="因缘 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="qcard{nan} has-trans"{attrs}><span class="qk">{qk}</span>{rail}'
            f'{note_html}<p class="orig">{inner}</p>'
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
        if o0.startswith('【经】'):
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0.startswith('【论】'):
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
            H.append(qcard(b, no, lab, note)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if jing_first and len(o0) <= 60 and '造' not in o0[:6] and not no:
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

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎') == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎') == '【论】']
assert jing_mk == [3, 24, 51, 78, 115], f'经标记异常: {jing_mk}'
assert lun_mk == [9, 34, 57, 97, 129], f'论标记异常: {lun_mk}'
assert BLOCKS[77]['orig'] == '大智度论释叹净品第四十二', BLOCKS[77]['orig']
assert BLOCKS[150]['orig'] == '大智度论卷第六十三', BLOCKS[150]['orig']

SEC_BOUNDS = [(0, 8), (9, 23), (24, 33), (34, 50), (51, 76), (77, 114), (115, 150)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 150
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'

SECTIONS = [
    ('壹', '卷首 · 信谤之余：破法重罪', '经一 · 九段',
     '卷六十三续释〈信谤品〉。须菩提承破法之诫起问：但以口业，何得如此重罪？佛答：破般若即破一切智——'
     '破佛宝、法宝、僧宝，破世间正见乃至一切种智；愚痴人破法，有四因缘。'),
    ('贰', '论释一：口业之辩与破法四因缘', zishu(*SEC_BOUNDS[1]) + ' · 两回合',
     '龙树先辩口业与意业：意业是口业之本，摄意则身口亦善。再释破法人来历——佛灭五百岁后五部各执'
     '决定相，闻毕竟空「如刀伤心」。末逐条释四因缘：魔使、不信深法、随恶知识、瞋恚自高。'),
    ('叁', '经二：难信难解 · 不缚不解', '经二 · 十段',
     '经二转入「难信难解」的理由：色乃至一切种智不缚不解——无所有性故；本际、后际、现在际皆然。'
     '进而说色净果亦净、色净般若净，无二无别、无断无坏。'),
    ('肆', '论释二：缚解之辩 · 果净知因净', zishu(*SEC_BOUNDS[3]) + ' · 两回合',
     '龙树释「缚解」：三毒是缚、三解脱门是解，缚虚诳无自性则无缚——缚空故解亦空。又辩「果净知因净」：'
     '不净观是初入门非实观，不入十六圣行；般若中常无常、净不净诸观皆灭。'),
    ('伍', '经三·论释三：三毒实性净', zishu(*SEC_BOUNDS[4]) + ' · 两回合',
     '经三连珠：淫瞋痴净故色净——三毒实性清净；无明净故诸行净，十二因缘一串清净到一切种智。'
     '论释三毒垢秽与三毒净如何相容：实性净故不二不别；空即清净，一法为首展转皆净。'),
    ('陆', '叹净品：毕竟净故 · 连珠问答', zishu(*SEC_BOUNDS[5]) + ' · 两回合',
     '卷中换题〈叹净品〉。舍利弗连珠发问：净甚深、净明、不相续、无垢、无得无著、无生、不生三界、'
     '无知、净净、于萨婆若无益无损——佛皆答「毕竟净故」。龙树释净有二种：智净与缘净相待，而实相本自清净。'),
    ('柒', '经五·论释五：我净故色净', zishu(*SEC_BOUNDS[6]) + ' · 三回合',
     '经五换须菩提上场：我净故色净——我无所有故色无所有；乃至须陀洹果净、佛道净，自相空故。'
     '末以方便力收束：色不知色，不作我施我持戒等念——十三空破诸法尽，名菩萨无所碍。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十三 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">信谤之余 — 破法四因缘 — 不缚不解 — 三毒实性净 — 叹净品 · 毕竟净故</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十三：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 63
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十三</b>（信谤品之余 · 叹净品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>卷六十三续释〈信谤品〉，卷中开〈叹净品〉。前半讲<b>破法之罪</b>：但以口业毁呰般若，便一破破到底——破三宝、破正见、破一切种智；愚痴人破法有<b>四因缘</b>。后半转成<b>赞歌</b>：色乃至一切种智不缚不解、三毒实性净、净甚深——佛的固定答案只有四个字：<b>毕竟净故</b>。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>页内以分隔条标出<b>经文</b>与<b>论释</b>：<span class="fu-demo">【经】</span>是《摩诃般若波罗蜜经》原经文，用青铜色「经」声部；<span class="fu-demo">【论】</span>是龙树的解释。论中<b>问曰</b>多是设问或代人发难，<b>答曰</b>是作答；左侧<b>因缘轨</b>标出全卷十九重推进。</p>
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
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一＋论释一：破法四因缘（20 分钟）→ ② 经二＋论释二：不缚不解（20 分钟）→ ③ 经三＋论释三：三毒实性净（15 分钟）→ ④ 叹净品连珠问答（15 分钟）→ ⑤ 经五＋论释五：我净故色净（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">破法四因缘</div><div class="sub">魔使 · 不信 · 恶友 · 瞋慢</div><div class="tap">点击展开</div></div>
    <div class="back">四因缘皆内外缘和合：阿难得初道犹为魔娆三不答佛，何况凡人；瞋相即不信相，世世多集瞋恚、刚强自高轻贱说法人，故破般若。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">缚空故解亦空</div><div class="sub">不缚不解 · 无所有性</div><div class="tap">点击展开</div></div>
    <div class="back">三毒是缚、三解脱门是解；缚若实有自性则不可解——三毒虚诳从和合生，无自性故无缚，无缚亦无解；本际、后际、现在际皆然。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">毕竟空即毕竟清净</div><div class="sub">以人畏空 · 故言清净</div><div class="tap">点击展开</div></div>
    <div class="back">调达与祇域同出佛身血，心异故一罪一福——破般若亦然，着心论议不名破。毕竟空但为破着心故说，非实空；知道种故，般若无定相而能分别说。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="破般若有二种：一者谤「非佛说，魔所作」者，堕大地狱；二者着心分别取相论议者，不名为破——如调达祇域同出血，心异故得罪得福。"><b>问一</b>破般若有哪二种？哪种堕大地狱？</div>
  <div class="qz" data-a="毕竟空即是毕竟清净，同实异名；众生畏惧「空」字，佛便改言「清净」——离智离缘，诸法实相本自清净，有佛无佛常住不坏。"><b>问二</b>为什么说「以人畏空，故言清净」？</div>
  <div class="qz" data-a="一切法空故不相知，不相知故无所作——破受者与所施物；以方便力不作「我施我持戒」等念，十三空破诸法尽，名菩萨无所碍。"><b>问三</b>「色不知色」是什么意思？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十四</b>　〈叹净品〉余义收束、〈无作实相品〉接着展开：「无作」与「实相」的深义，以及信行者的种种功德校量，将在下一卷继续。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd63-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/63.md 双语对勘版与 split/63.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十三</div>',
              FOOT, count=1, flags=re.S)
FOOT = FOOT.replace("querySelectorAll('.seg[id^=\"ch-\"]')",
                    "querySelectorAll('.seg[id^=\"ch-\"],.qcard[id^=\"ch-\"]')")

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
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split('：')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(150)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(151)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(151)), '有段落未落盘'
assert covered == set(range(151)), f'段落覆盖异常: 缺 {sorted(set(range(151)) - covered)}'
n_no_trans = sum(1 for b in BLOCKS if not b['trans'])
assert n_no_trans == 0, f'无译文块: {n_no_trans}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, qcards={len(QCARD)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
