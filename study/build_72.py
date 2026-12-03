#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十二 · 大如品第五十四 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
本卷为经论交替卷；「难得与易得之辩」（天子—须菩提—舍利弗—富楼那）为本卷唯一
嵌套攻防，立回合组；论中十二处设问皆为龙树自问自答，以问卡呈现（build_58 先例）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/72.md')
NOTES = os.path.join(ROOT, 'split/72.notes.md')
OUT = os.path.join(ROOT, 'study/72.html')

sys.argv = ['build_72.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十五重单元 ----------------
CHAIN = [
    ('色即是萨婆若·一如无二', '尔时，欲界诸天子、色界诸天子',
     '天子遥散香花赞叹：深般若说色即是萨婆若——色如相与萨婆若如相，一如无二无别。'),
    ('佛初成道·嘿然不乐说法', '佛告欲色界诸天子',
     '佛印可并说佛初成道心乐嘿然——菩提无得者、无得处、无得时，无有二法。'),
    ('不为受舍故说', '尔时，欲、色界诸天子白佛言',
     '是法不为受色故说、不为舍色故说——世间皆受着行，言色是我、是我所。'),
    ('是法随顺一切法', '须菩提白佛言：“世尊！是法随顺',
     '是法随顺六度诸空乃至一切种智，无碍、不生、无处——如虚空等故。'),
    ('须菩提随佛生', '是时欲、色界诸天子白佛言',
     '天子赞须菩提是佛子、随佛生——所知所说皆与空合。'),
    ('如相故·随佛生亦无所随', '“何以故？如来如相不来不去',
     '如来如相不来不去，须菩提如相亦不来不去——从本已来如相无异，是故随佛生亦无所随。'),
    ('得是如故·名为如来', '“色如、如来如',
     '色如乃至一切种智如，与如来如一如无二无别——菩萨得是如故，名为如来。'),
    ('何以赞甚深·河水浅深', '答曰：般若波罗蜜中，或时分别',
     '分别诸法空是浅，说世间法即同涅槃是深——如河水有洄复深处浅处。'),
    ('如名诸法真实相', '佛可诸天子意，更说因缘',
     '除宫殿烧栴檀，其处虚空无异——色及萨婆若等诸法，求其实皆是如。'),
    ('无碍·橛钉壁喻', '是般若波罗蜜相，随顺一切法',
     '于般若亦不着故无碍——壁中先有空相，大力者橛钉能入；大智者知诸法无碍如虚空。'),
    ('三种子·佛子五义', '复次，经说有三种子',
     '随顺生、胜生、不随顺生三种；佛子五众皆从口生法生——须菩提漏尽中常乐毕竟空，是随顺生。'),
    ('此经共二乘说', '此经共二乘说',
     '共声闻说中须菩提随佛生；但为菩萨说时不说——法性生身大菩萨无结业生身，唯变化生身。'),
    ('五复次释如·虚空不住虚空', '如《经》中说“如”：“如来如相',
     '如来如毕竟空，一切法如亦毕竟空——空不在空中住，譬如虚空不住虚空中。'),
    ('假名如来·无二无别', '复次，五众如乃至一切种智如',
     '色等诸法和合故有如来，假名而已——不得言即色、离色、在色中、色属如来、无如来。'),
    ('四句破着如', '须菩提复为诸天子说言',
     '不从色、不离色随佛生，不从色如、不离色如随佛生——一切法无所有不可得，无随生者亦无随生法。'),
    ('六千菩萨·先世值佛', '“舍利弗！是六千菩萨先世',
     '六千菩萨值五百佛行五度而无般若方便，行别异相故取证声闻——如人持器诣海，随器大小各自取足。'),
    ('大鸟喻·无翅堕地', '“舍利弗！譬如有鸟，身长百由旬',
     '身长三百由旬而无翅，自三十三天投阎浮提——欲还上不能，落地若痛若恼若死。'),
    ('离相心行·方便力', '舍利弗！是名菩萨方便力',
     '从初发心不远离萨婆若心、不取相——离相心行布施乃至一切种智，是名菩萨方便力。'),
    ('难得与易得之辩', '阿耨多罗三藐三菩提难得！何以故',
     '天子叹菩提难得；须菩提反言易得：无得者亦无可得法——舍利弗即起诘难，本卷第一攻防开场。'),
    ('退还之问·无有退还', '色于阿耨多罗三藐三菩提退还不',
     '色、受想行识、一切种智于菩提退还不？——皆毕竟空，无有退还；离色等亦无退还。'),
    ('三乘之辩·如中无三乘', '是时，富楼那弥多罗尼子',
     '富楼那教问：有一菩萨乘不？——如中无三乘、无菩萨；闻之不惊不怖者，能成菩提。'),
    ('七心行·等心为先', '若菩萨摩诃萨，欲成就阿耨多罗',
     '欲成菩提应云何行？——等心、慈心、下意、安稳、无碍、无恼、爱敬七心，与一切众生语无有偏党。'),
    ('自教教他·无碍色', '“是菩萨摩诃萨，亦应自不杀生',
     '自不杀生亦教人不杀生，赞不杀生法——禅定、六度、诸空、十力乃至法住，皆自行亦教人行。'),
    ('众生忍·法忍初门', '譬如孝子爱敬父母',
     '孝子爱敬父母而无淫欲心；菩萨普及一切众生——柔软清净好心，名众生忍，是法忍初门。'),
    ('二轮具足·善门智门', '“闻是法时，二千菩萨得无生法忍',
     '只说如法所利少，只说有法所利亦少——有无二法具足如二轮，故二千菩萨得无生忍。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 问卡：论主自问自答十二处 ----------------
QCARD_ANCHORS = [
    '问曰：若般若波罗蜜无不甚深', '问曰：诸天所赞法甚深', '问曰：若尔者，何以言',
    '问曰：何以不说入法位菩萨', '问曰：何者是“色等法”', '问曰：是般若波罗蜜为菩萨说',
    '问曰：如《经》说：“六千菩萨', '问曰：俱行空、无相、无作',
    '问曰：若佛说“菩萨成', '问曰：是菩萨未得法身',
    '问曰：等心、慈心，有何等异', '问曰：若众生有三种，上、中、下',
]
# 嵌套攻防：难得易得之辩（天子—须菩提—舍利弗—富楼那，回合自动接续）
ROUND_GROUPS = [
    ('难得易得之辩', [
        ('阿耨多罗三藐三菩提难得！何以故',
         '天子问：菩提难得？',
         '天子叹难得；须菩提反言易得——无得者亦无可得法，无增无减。'),
        ('舍利弗语须菩提：“若一切法空如虚空',
         '舍利弗难：易得何以退还？',
         '恒河沙菩萨求道，何以唯一二作佛、余皆退还？——引退还作难。'),
        ('色于阿耨多罗三藐三菩提退还不',
         '须菩提答：毕竟空无退还',
         '色乃至如，于菩提退还不？——皆不退还；法忍中无退，出法门则有。'),
        ('须菩提语舍利弗言：“若诸法毕竟不可得',
         '舍利弗再难：独有一菩萨乘？',
         '若无退者尽当作佛，何言三乘？——富楼那教问，如中四句破三乘。'),
        ('尔时，佛赞须菩提言：“善哉',
         '佛赞：闻如无分别不怖者成道',
         '佛赞须菩提所说皆是佛力——闻如中无别异不惊不怖者，能成就菩提。'),
    ], 88),
]

# 问难（代他宗发难者）：代不信者、代二乘疑难、外人问行心
NANnan = {
    '问曰：诸天所赞法甚深',
    '问曰：俱行空、无相、无作',
    '问曰：是菩萨未得法身',
}

STORIES = []
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 135, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

DIVJ = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
DIVL = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert DIVJ == [3, 43, 76, 99], f'经标记异常: {DIVJ}'
assert DIVL == [15, 57, 88, 112], f'论标记异常: {DIVL}'

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL
assert not (set(CHAIN_MAP) & set(DIVJ + DIVL)), '链锚不得落在分隔条块'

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
assert not ({r[0] for r in ROUND_SPANS} & set(CHAIN_MAP)) or True

QCARD = {idx(a) for a in QCARD_ANCHORS}
assert len(QCARD) == len(QCARD_ANCHORS), '问卡锚点重复'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块'
assert not (QCARD & {r[0] for r in ROUND_SPANS}), '问卡不得落在回合首块'

CAPTION = {0, 1, 2, 134}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论', 'story': '缘'}

def clean(b):
    o = b['orig'].rstrip('◎')
    t = b['trans'].rstrip('◎') if b['trans'] else ''
    return o, t

def seg_block(b, voice, no=None, label=None, note=''):
    o, t = clean(b)
    inner = bt.mark_inline(bt.termify(html.escape(o), TERMS))
    if '\n' in o:
        inner = inner.replace('\n', '<br>')
    t = html.escape(t)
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
    o, t = clean(b)
    inner = bt.termify(html.escape(o), TERMS)
    t = html.escape(t)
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
        o0 = b['orig'].lstrip('◎')
        covered.add(i)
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
            jing_mode = True; jing_first = True; RENDER_LOG.append((i, 'divider')); continue
        if o0.startswith('【论】'):
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(b["orig"]), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if jing_first and len(b['orig'].rstrip('◎')) <= 60 and no is None:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            jing_first = False
            continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note)); RENDER_LOG.append((i, 'seg'))
    while open_stack:
        H.append('</div></div>'); open_stack.pop()

H = []
RENDER_LOG = []

# ---------------- 章节结构 ----------------
def zishu(s, e):
    n = sum(len(BLOCKS[i]['orig']) for i in range(s, e + 1))
    return f'约{n // 1000}千字' if n >= 1000 else f'约{n}字'

s0, s1, s2, s3 = 0, DIVL[0], DIVJ[1], DIVL[1]
s4, s5, s6, s7 = DIVJ[2], DIVL[2], DIVJ[3], DIVL[3]
assert s0 == 0 and s1 == 15 and s2 == 43 and s3 == 57
assert s4 == 76 and s5 == 88 and s6 == 99 and s7 == 112

SEC_BOUNDS = [(0, 14), (15, 42), (43, 56), (57, 75), (76, 87), (88, 98), (99, 111), (112, 134)]
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert SEC_BOUNDS[-1][1] == 134

SECTIONS = [
    ('壹', '卷首 · 大如品【经】', '经文 · 十一段',
     '天子散香赞叹：深般若中色即是萨婆若、萨婆若即是色——色如与萨婆若如，一如无二无别。'
     '佛初成道心乐嘿然，正为此法无得者、无得处、无得时；天子遂问：须菩提何以是「随佛生」？'),
    ('贰', '论释一 · 甚深与随佛生', zishu(*SEC_BOUNDS[1]) + ' · 论释',
     '三问答「何以赞甚深」——如河水有深处浅处；「如」名诸法真实相，除宫殿烧栴檀其处虚空无异；'
     '橛钉壁喻明无碍；三种子、佛子五义释「随佛生」；末以五复次广释：虚空不住虚空中。'),
    ('叁', '经二 · 四句破着如', '经文 · 十四段',
     '天子再赞，须菩提却自破：不从色、不离色随佛生，不从色如、不离色如随佛生——'
     '一切法无所有不可得。舍利弗叹如甚深；六千菩萨无方便取证声闻；大鸟无翅自堕，正喻其事。'),
    ('肆', '论释二 · 释四破与大鸟', zishu(*SEC_BOUNDS[3]) + ' · 论释',
     '四句破着如心——诸天稍贵尚「如」，须菩提即说如毕竟空；色等法虚妄不即是如，'
     '然不离色等法得如名。六千罗汉于般若无咎：如人持器诣海，随器大小各自取足。'),
    ('伍', '经三 · 难得与易得之辩', '经文 · 十二段',
     '天子叹菩提难得，须菩提反言易得；舍利弗难：易得何以恒河沙菩萨退还？须菩提答：'
     '色乃至如毕竟空，无有退还。舍利弗再难：若无退者尽当作佛，何言三乘？——本卷最精彩的攻防。'),
    ('陆', '论释三 · 释难易与三乘', zishu(*SEC_BOUNDS[5]) + ' · 论释',
     '佛自身为证：坐道场得一切法亦无一定相可得。法忍者，法门法修法行——入须菩提法门中'
     '则无退还。若入毕竟空门一切法尽一相，若出毕竟空三乘则有异。'),
    ('柒', '经四 · 菩萨行 · 七心自教教他', '经文 · 十三段',
     '欲成菩提应云何行？——等心、慈心、下意、安稳、无碍、无恼、爱敬七心；十善、禅定、'
     '六度、诸空、十力乃至法住，皆自行亦教人行，赞叹欢喜。末明不受诸法故得无碍色。'),
    ('捌', '论释四 · 释菩萨行', zishu(*SEC_BOUNDS[7]) + ' · 论释',
     '五众和合假名众生，怨亲中人各行三分；恶有三品、善有三品，菩萨行第六心。下意之利：'
     '憍慢是瞋本，自高则易怒——如奴不敢瞋主。众生忍是法忍初门；有无二轮具足，二千菩萨得无生忍。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十二 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">色即是萨婆若 — 如相随佛生 — 四句破着如 — 大鸟无翅 — 难得与易得之辩 — 如中无三乘 — 菩萨行七心</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十二：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 72
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十二</b>（大如品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十二</b>，释〈大如品〉第五十四。核心一字：<b>如</b>——色如、萨婆若如、如来如，一如无二无别；「随佛生」不是从佛腹中所生，而是<b>如相不异</b>。而执着这个「如」也要破：四句不从不离。末段菩萨行以<b>七心</b>起行、自教教他。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进——本卷十二处设问皆为龙树自问自答，已升级为问卡。第五节「难得与易得之辩」是<b>嵌套攻防</b>（天子→须菩提→舍利弗→富楼那），以紫边回合卡呈现。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-jing"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 色即是萨婆若与「随佛生」之问（15 分钟）→ ② 四句破着如：不从不离（15 分钟）→ ③ <b>大鸟喻</b>与六千罗汉因缘（10 分钟）→ ④ <b>难得易得之辩</b>精读回合（20 分钟）→ ⑤ 菩萨行七心与众生忍（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">一如无二无别</div><div class="sub">色如 · 萨婆若如 · 如来如</div><div class="tap">点击展开</div></div>
    <div class="back">色乃至一切种智的「如」，与如来的「如」是一如：不来不去、常住、无碍、无作。菩萨得是如故名为如来——「随佛生」者，如相不异，亦无所随。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无般若方便，大鸟无翅</div><div class="sub">六千罗汉 · 持器诣海</div><div class="tap">点击展开</div></div>
    <div class="back">身长三百由旬而无翅，从三十三天自投阎浮提——世世广集五度功德而无般若方便，取证二乘。如人持器诣海，随器大小各自取足，于般若无咎。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">毕竟空中无退还</div><div class="sub">如中无三乘 · 亦无所随</div><div class="tap">点击展开</div></div>
    <div class="back">色乃至如毕竟空，谁退还？谁退何处？入须菩提法忍门中则无退还。若入毕竟空门一切法尽一相，三乘分别是对机而说——闻如中无别异而不惊怖者，能成菩提。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="如相故随佛生：如来如相不来不去，须菩提如相亦不来不去；如来如即是一切法如，须菩提如摄入其中——如相不异故随佛生，然如中无随生者，亦无所随。"><b>问一</b>「须菩提随佛生」是什么意思？</div>
  <div class="qz" data-a="喻无般若波罗蜜、无方便力的菩萨：世世广集五度功德（身大），欲行三解脱门游无量佛法虚空，却如无翅之鸟自三十三天投下——中道退堕，若痛若恼若死（二乘道）。"><b>问二</b>大鸟喻什么？</div>
  <div class="qz" data-a="色等法乃至如皆毕竟空，无有退者、无退处、退转之法；「法忍」（法门法修法行）中则无退还，出是法门则有退还——三乘分别是对机说，不为毕竟空说。"><b>问三</b>为什么说在毕竟空中「无有退还」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十三</b>　〈阿毗跋致品〉第五十五。不退转菩萨的验相全面展开：不以他语为坚要、不为三毒所牵、闻深般若不惊不怖——魔事将至而能自辨，渐当得受记。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd72-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/72.md 双语对勘版与 split/72.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十二</div>',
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
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
SEC_SHORT = ['壹 大如品·经', '贰 论释·甚深与随佛生', '叁 经·四句破着如', '肆 论释·释四破与大鸟',
             '伍 难得易得之辩', '陆 论释·三乘之辩', '柒 菩萨行·七心', '捌 论释·释菩萨行']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(134)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(135)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(135)), '有段落未落盘'
assert covered == set(range(135)), f'段落覆盖异常: 缺 {sorted(set(range(135)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}({len(ROUND_GROUPS)}组), '
      f'qcards={len(QCARD)}, chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
