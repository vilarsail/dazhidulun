#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷五十四（天主品）教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复【经】/【论】标记查找（卷 23 先例）；【经】后连续经文块时
 jing_next 持续到【论】复位、仅首块且 ≤60 字出经文卡（卷 50/52 先例）；
 链条问卡补链号轨（卷 27/44 先例）；节界锚点 SEC_STARTS 单调断言
 fail fast（卷 37 先例）；「回答道/回答/回答说」归一为「答：」对位
 （卷 50 先例）。）

用法（在项目根目录运行）：
    python3 study/build_54.py split/54.md split/54.notes.md study/54.html

数据：
    split/54.md        原文＋白话逐段对照
    split/54.notes.md  ①—㊹ 术语注释（本卷实际 44 条，模板 ≥40 断言
                       按实际放宽并注明）
输出：
    study/54.html      单文件自包含教学页（一卷一页）

卷五十四结构（通读 split/54.md 后手工标注；释天主品第二十七，
三组【经】/【论】交替）：
    章壹  天主来集·三问般若——诸天云集，业报身光于佛常光边不现（焦炷
          喻阎浮檀金）；帝释三问「云何住？何等是般若？云何行？」；须菩
          提答应萨婆若心念色无常乃至观寂灭，以无所得故；论：后会/前会
          之答、般若体行住三问释义、如病如痈如箭三喻与三根、无作者十法
          各有力（木人幻人喻）、初发意回向作佛因缘、帝释难回向心菩提心
          互不可得（乘车喻）、示教利喜
    章贰  色空菩萨空·应住不应住——经：色空菩萨空不二不别应如是住；
          不应住者遍历蕴处界三乘诸法，以有所得故；舍利弗心念，须菩
          提示诸佛无住、非住非不住
    章叁  破「住」释疑——论：住义五众相空（十八空观）、不住即是住、
          无为相次第之难、佛福田何故不住（平等心布施）、不破清净住但
          破计我取相（治田喻）、八人位次、无名字世界难信（实相之音）
    章肆  无说无听·四喻——经：诸天子疑「夜叉语尚可了知，般若了不可
          知」，须菩提七回合开示：不说一字、化人喻、梦喻、深涧喻、幻
          师喻、转深转妙、法中不说名字；论：夜叉语况（深渊得船喻）、
          毕竟空言语道断、诸观灭故入涅槃

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · CHAIN 41 单元：壹 18＋贰 9＋叁 9＋肆 5；「不应住」清单压缩为
    4 单元（不应住总纲·常无常·无为相福田·初发心度生·劫寿相好·无名字
    世界），清单细节由领读承担；论释名目块（诸天名号、业报身光、饥渴
    喻等）并入相邻单元跨度，不再单列；
  · 一组嵌套攻防立 ROUND_GROUPS：无说之辩 7 回合（经三 100–106：天子
    之疑·化人喻·梦喻·深涧喻·幻师喻·转深转妙·不说名字），组止点取其
    后【论】分隔条；其余问答皆线性自设问，由问卡/问难签承担；
  · 他宗问难十二处（虚线问难签）：初品已放光何以更说（重复之难）、不
    任者何以随喜（前后相违）、五众但十五恶更有余事（详略之难）、何以
    常说四事（详略之难）、应说般若相何以中间说因缘（次第之难）、无菩
    提心何所回向（立论之难）、应说住义何以说不住（立论之难）、无为相
    不应住有何次第（次第之难）、佛福田何故不住（平等之难）、从初发心
    应行六度何以皆言不应住（前后相违）、无名字世界是难可信（现量之
    难）、夜叉语何以相况（比喻之难）；
  · 「释提桓因难：何以回向心不在菩提心中可得」（块 47）无 问曰/答曰
    标记，保持论声部、由链标签「二心皆空·乘车喻」承担发问（卷 43 先
    例）；本卷无论中叙事，STORIES 留空；无序跋，PREF_LEADS 留空。
"""
import re, os, html, sys

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用，卷 6/62 先例）
    SRC = os.path.join(_BASE, 'split', '54.md')
    NOTES = os.path.join(_BASE, 'split', '54.notes.md')
    OUT = os.path.join(_BASE, 'study', '54.html')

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
    t = trans.replace('回答道：', '答：').replace('回答：', '答：').replace('回答说：', '答：') \
        if trans else trans   # 「回答X：」回字会残留在上一片译文尾部，统一归一为「答：」再对位
    tps = [t for t in re.split(r'(?=(?:问：|答：))', t) if t] if t else []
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
# 链条 41 单元：（标签, 锚点, 领读）——壹 18＋贰 9＋叁 9＋肆 5
CHAIN = [
    # —— 壹 天主来集·三问般若 ——
    ('经·诸天来集·佛光蔽天', '尔时，三千大千世界诸四天王天',
     '四天王乃至净居诸天云集；业报身光于佛常光边不照不现——如焦炷比阎浮檀金。'),
    ('经·帝释三问', '尔时，释提桓因白大德',
     '帝释代众问：云何住般若波罗蜜中？何等是般若波罗蜜？云何应行？——本卷三问总纲。'),
    ('经·般若相：念色无常', '“憍尸迦！何等是般若波罗蜜',
     '答：应萨婆若心，念色无常苦空无我、如病如痈如箭入身——以无所得故。'),
    ('经·十二因缘无所得', '观无明缘诸行，乃至老死',
     '应萨婆若心观无明缘行乃至老死集，亦观无明灭乃至老死灭——皆以无所得故。'),
    ('经·回向心不可得', '但诸法诸法共相因缘',
     '诸法共相因缘润益增长，中无我无我所；回向心与菩提心互不在中、互不可得。'),
    ('经·帝释问·非心相', '释提桓因问大德须菩提',
     '帝释连环四问「云何不在/不可得」——答：是二心非心；非心相常非心相，不可思议。'),
    ('经·佛赞·报恩', '尔时，佛赞须菩提言：“善哉',
     '佛赞「安慰诸菩萨心」；须菩提言我应报恩——过去诸佛亦为菩萨说六度示教利喜。'),
    ('论·后会前会之答', '问曰：初品中佛放殊胜光明',
     '问：初品已放光集众，此间何以更说？—答：一说后会，一说即是前会——须菩提善说深般若，诸天欢喜故佛微笑。'),
    ('论·三问：体·行·住', '“云何是般若波罗蜜”者',
     '三问分别：云何是般若—问体；云何行—问初入方便；云何住—问深入究竟住。'),
    ('论·随喜发心之由', '问曰：若是人不任者',
     '问：不任者何以随喜？—答：须菩提常习行空不着声闻道；不障福德、上人求上法，无咎。'),
    ('论·如病如痈如箭', '“何等是般若波罗蜜”者',
     '呵五众十五恶：如病、如痈疽、如箭镝入体不可得出——痛、恼、衰、坏、忧、畏、不安。'),
    ('论·三根说四事八事', '问曰：何以常说无常',
     '答：人有上中下——利根闻四事入苦谛，中根须八事，钝根更说痛恼七事乃厌。'),
    ('论·寂灭相三乘渐顿', '若行者观五众等寂灭',
     '寂灭远离不生不灭相，但为般若故说——声闻先观无常入第三谛乃观寂灭，菩萨利根初观便得。'),
    ('论·般若相·五众实相即涅槃', '“般若相”者，不离五众',
     '不离五众有涅槃，不离涅槃有五众——五众实相即是涅槃；钝根先用无常观后入寂灭。'),
    ('论·无作者·十法各有力', '问曰：应说般若波罗蜜相行',
     '问：何以中间说诸法共相因缘？—答谁修行得佛：四大六识十法各各有力，如木人幻人无有作者。'),
    ('论·何所回向之难', '问曰：若初发心回向时无菩提心',
     '问：初回向时无菩提心，何所回向？—答：实相中非常非无常；菩提非三世摄，一如无二。'),
    ('论·二心皆空·乘车喻', '释提桓因难：“何以故',
     '难：回向心菩提心何以互不可得？—答：第一义中二心皆空；有二法方可回向，如乘车西行别有止宿处。'),
    ('论·示教利喜', '六波罗蜜，如先说',
     '说法四事庄严：示人好丑、教舍恶行善、引导令心利、随行赞叹令喜。'),
    # —— 贰 色空菩萨空·应住不应住（经） ——
    ('经·应住：色空菩萨空', '尔时，须菩提语释提桓因言',
     '色空菩萨空不二不别，受想行识乃至十二入亦如是——般若中应如是住。'),
    ('经·三乘佛乘亦如是', '“檀波罗蜜乃至般若波罗蜜',
     '六度、十八空、三乘、声闻辟支佛菩萨佛、一切种智空——与菩萨空皆不二不别。'),
    ('经·不应住：以有所得故', '尔时，释提桓因问须菩提',
     '问：云何不应住？—答：不应色中住乃至不应一切种智中住，以有所得故。'),
    ('经·常无常俱不应住', '色是常不应住，色是无常',
     '常与无常、乐苦净秽我无我、空不空、寂灭不寂灭——二边俱不应住，以有所得故。'),
    ('经·无为相福田不应住', '须陀洹果无为相',
     '四果无为相、辟支佛道佛道无为相、须陀洹乃至佛福田皆不应住；初地乃至十地亦如是。'),
    ('经·初发心度生不应住', '住初发心中，我当具足',
     '我当具足六度、入菩萨位、住阿鞞跋致、具五神通、游佛界、庄严世界、成就众生——皆不应住。'),
    ('经·劫寿相好不应住', '入是三昧住如恒河沙等劫寿',
     '四如意足、恒沙劫寿、百福相好、纯金刚世界、菩提树香度众生——皆不应住。'),
    ('经·无名字世界不应住', '“当使我世界中无有色',
     '无色受想行识名字、无六度乃至佛名字——诸佛得菩提时一切诸法无所得故。'),
    ('经·舍利弗心念·诸佛无住', '尔时，舍利弗心念',
     '舍利弗念：都无所住，云何成佛？—答：诸佛无有住处；菩萨应如诸佛住，非住非不住。'),
    # —— 叁 破「住」释疑（论） ——
    ('论·住义：五众相空', '者言：“般若波罗蜜中住者',
     '所谓住般若，即五众相空——以十八空观故。'),
    ('论·二空无二无别', '复次，《般若波罗蜜经》',
     '众生空除众生、法空除五众——如栴檀火灭粪草木火灭，灭法无异。'),
    ('论·不住即是住', '“不应住”者，所谓五众中',
     '问：应说住义，何以说不住？—答：于五众心离不住，则是住义。'),
    ('论·无为相次第之难', '问曰：须陀洹果等无为相',
     '问：无为相不应住有何次第？—答：菩萨观空恐退取涅槃，故说四果乃至佛无为相不应住。'),
    ('论·佛福田何故不住', '问曰：二乘小故',
     '问：二乘小应过，佛福田何故不住？—答：菩萨于诸法应平等，分别福田则破大悲、破三分清净施。'),
    ('论·不破清净住·治田喻', '问曰：若菩萨摩诃萨法',
     '问：从初发心应行六度，何以皆言不应住？—答：不破清净住，但破计我取相心住——如治田去秽草。'),
    ('论·八人位次', '“八人”者，所谓见谛道中',
     '八人信行法行；须陀洹七生、家家、一种子，阿那含多种，阿罗汉九种——位次差别皆不应住。'),
    ('论·无名字世界难信', '问曰：此中事虽希有',
     '问：无名字世界难可信！—答：大福德世界树木虚空常出实相之音，众生生便闻，自然得忍。'),
    ('论·佛子随佛学', '今舍利弗作是念',
     '若都无所住，何处成佛？—诸菩萨皆是佛子，子法应如父所行：随佛无所住而学。'),
    # —— 肆 无说无听·四喻 ——
    ('论·夜叉语况·深渊得船', '问曰：诸夜叉语虽隐覆不正',
     '问：夜叉语鄙近，深般若玄远，何以相况？—答：以人所不解况己未悟；夜叉语得船可渡，般若不可传译。'),
    ('论·毕竟空言语道断', '须菩提所说般若波罗蜜',
     '毕竟空无定相：不得言有无、非有非无——一切心行处灭，言语道断，故天子惊疑迷闷。'),
    ('论·无说无听何以聚会', '诸天子作是念：“若无说',
     '天子念：无说无听，聚会何为？—譬喻以粗喻细，而此喻转更微妙无定相。'),
    ('论·非我独尔', '须菩提知诸天子心，答言',
     '非我独尔，佛得菩提时亦无说——四果佛道皆因无为法而有；发心至佛，一切法无说无闻。'),
    ('论·诸观灭故入涅槃', '诸观灭故、语言断故',
     '不可说故不可听，不可听故不可知——于一切法无受无著，则入涅槃。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# （止点写 '【论】§N' 时，实际止点是该组首块之后第一个【论】分隔条，
#   分隔条不落回合容器内）
ROUND_GROUPS = [
    ('无说之辩', [
        ('尔时，会中有诸天子作是念', '天子之疑：般若了不可知',
         '疑：夜叉语尚可了知，须菩提所说了不可知——答：我无所论说，乃至不说一字，亦无听者。'),
        ('“诸天子！如佛化作化人', '化人喻：无说者听者',
         '化人于化四部众中说法，有说者听者知者不？——一切法皆如化。'),
        ('譬如人梦中见佛说法', '梦喻：无说无听',
         '梦中见佛说法，是中有说者听者知者不？——一切法皆如梦。'),
        ('譬如二人在大深涧', '深涧喻：展转不相解',
         '二人隔深涧各赞佛法众，展转相解不？——不也！'),
        ('一切法亦如是，无说、无听', '幻师喻：诸法如幻',
         '幻师于四衢道化作佛说法，无说者听者知者——一切诸法如幻。'),
        ('尔时，诸天子心念', '转深转妙？',
         '天子念：欲令易解，转深转妙！—答：色非深非妙，色性非深非妙，乃至一切种智亦如是。'),
        ('诸天子复作是念', '法中不说名字',
         '法中不说名字语言；欲证四果佛道皆不离是忍——以无说无听故，般若中应如是住。'),
    ], '【论】§肆'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：初品中佛放殊胜光明',   # 重复之难
    '问曰：若是人不任者',         # 前后相违之难
    '问曰：五众但有此十五种恶',   # 详略之难
    '问曰：何以常说无常',         # 详略之难
    '问曰：应说般若波罗蜜相行',   # 次第之难
    '问曰：若初发心回向时无菩提心', # 立论之难
    '问曰：应说如住义',           # 立论之难
    '问曰：须陀洹果等无为相',     # 次第之难
    '问曰：二乘小故',             # 平等之难
    '问曰：若菩萨摩诃萨法，从初发心', # 前后相违之难
    '问曰：此中事虽希有',         # 现量之难
    '问曰：诸夜叉语虽隐覆不正',   # 比喻之难
}

STORIES = []   # 本卷无论中叙事，四喻皆为设喻
CUES = ()      # 本卷无对话引文声部

PREF_LEADS = {}   # 本卷无序跋

# ---------------- 3. 定位 ----------------
def find(blocks, anchor):
    for i, b in enumerate(blocks):
        o = b['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit('锚点未找到: ' + anchor)

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找——卷 23 先例"""
    for i in range(start, len(blocks)):
        if blocks[i]['orig'].strip() == anchor:
            return i
    raise SystemExit('锚点未找到(自后查找): ' + anchor)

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
        rail = (f'<span class="rail" title="单元 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has_trans}"{chain_attr}>'
            f'{rail}<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard_html(b, ch=None):
    """小问卡：与大问卡同族样式的细粒度问题卡
    （问卡若是某链条单元，补链号锚点与进度轨——卷 27/33/44 先例）"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="qcard{nan} has-trans"{ch_attr}>{rail}<span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card_html(b, ch=None):
    """经文卡：【经】分隔条后紧邻的短经文（≤60字），含白话对照。
    经文卡若是链条单元，补链号锚点与进度轨（卷 44 先例）。"""
    inner = termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="lemma-card"{ch_attr}>{rail}<span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    # 本卷注释实有 44 条（①—㊹），模板默认 ≥40 按实际放宽并注明
    assert len(TERMS) >= 44, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位（三组【经】/【论】交替） ----
    i_title  = find(blocks, '大智度论释天主品')               # 块0 卷首标题
    i_volend = find(blocks, '大智度论卷第五十四')
    J, st = [], 0
    for _ in range(3):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_s1, i_s2, i_s3 = J
    L, st = [], 0
    for _ in range(3):
        k = find_from(blocks, '【论】', st)
        L.append(k); st = k + 1
    i_l1, i_l2, i_l3 = L

    SEC_STARTS = [i_s1, i_s2, i_l2, i_s3, i_volend]
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'大节边界非单调: {a} >= {b2}'   # fail fast（build_37 先例）

    chain_idx = [find(blocks, a) for _, a, _ in CHAIN]
    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        # 组止点形如 '【论】§N'：实际止点是其首块之后第一个【论】分隔条
        gm = re.match(r'^【论】§(.+)$', gend)
        g0 = find(blocks, rounds[0][0])
        e = find_from(blocks, '【论】', g0 + 1) if gm else find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            assert en > s, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s, en, gname, lab, lead, k + 1))

    # 小问卡：回合内问曰起头块 ＋ 手工节开篇之问（论壹开篇，链条单元 8）
    qcard_set = set()
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])
    qcard_set.add(find(blocks, '问曰：初品中佛放殊胜光明'))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    caption_set = {i_title}

    def voice_of(i, b):
        o = b['orig']
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e):
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 上一块是否为【经】标记
        jing_first = False  # 【经】后首块（短则出经文卡，其余一律经声部）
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
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True; jing_first = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            # 本卷【经】后有连续多个经文块：jing_next 持续到【论】分隔条才复位
            # （卷 50/52 先例）；但仅首块且 ≤60 字出经文卡，其余一律经声部
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                no, lab, note = chain_map.get(i, (None, None, ''))
                if len(o) <= 60 and jing_first and i not in story_set:
                    H.append(lemma_card_html(b, (no, lab) if no else None))
                else:
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_first = False
                continue
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第五十四 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b, chain_map.get(i)))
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

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 天主来集·三问般若 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>天主来集 · 三问般若</h2>
    <span class="meta">十八目 · 约{chars(0, i_s2)}千字</span></div>
    <p class="lead">【经】诸天云集，业报身光于佛常光边不现（焦炷喻阎浮檀金）；帝释三问「云何住？何等是般若？云何行？」须菩提答：应萨婆若心念色无常乃至观寂灭，以无所得故；回向心与菩提心互不可得。【论】后会/前会之答；三问释体行住；如病如痈如箭与三根；无作者十法各有力（木人幻人喻）；帝释之难与乘车喻；示教利喜。</p>
    <div class="bigq"><span class="bq-tag">问</span><p>菩萨摩诃萨云何应住般若波罗蜜中？何等是菩萨摩诃萨般若波罗蜜？云何菩萨摩诃萨应行般若波罗蜜？</p>
    <p class="trans">帝释代大众问的三个问题贯穿全卷：云何住（深入究竟住）、何等是般若波罗蜜（问体）、云何行（初入方便行）——须菩提的答法是一条主线：应萨婆若心，观一切法无常乃至寂灭，「以无所得故」。</p></div>''')
    emit_range(0, i_s2 - 1)
    H.append('</section>')

    # —— 贰 色空菩萨空·应住不应住（经） ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>色空菩萨空 · 应住不应住</h2>
    <span class="meta">九目 · 约{chars(i_s2, i_l2)}千字</span></div>
    <p class="lead">【经】色空菩萨空不二不别，受想行识、十二入、十二因缘、六度三乘乃至一切种智空——皆与菩萨空不二不别，般若中应如是住。反之，「不应住」的清单遍历蕴处界、四果福田、十地、六度行相乃至无名字世界——凡有所得，皆不应住。舍利弗心念「都无所住云何成佛」，须菩提示诸佛无有住处、非住非不住。</p>''')
    emit_range(i_s2, i_l2 - 1)
    H.append('</section>')

    # —— 叁 破「住」释疑（论） ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>破「住」释疑 · 位次差别</h2>
    <span class="meta">九目 · 约{chars(i_l2, i_s3)}千字</span></div>
    <p class="lead">【论】住义即五众相空（十八空观），二空无二无别（栴檀火灭粪草木火灭灭法无异）；不住即是住；无为相次第之难；佛福田何故不住——平等心布施，分别福田破大悲；不破清净住，但破计我取相（治田去秽草喻）；八人位次差别；无名字世界（树木虚空常出实相之音）。</p>''')
    emit_range(i_l2, i_s3 - 1)
    H.append('</section>')

    # —— 肆 无说无听·四喻 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>无说无听 · 四喻</h2>
    <span class="meta">五目 · 一辩七回合 · 约{chars(i_s3, len(blocks))}千字</span></div>
    <p class="lead">【经】诸天子疑：「夜叉语尚可了知，般若论义了不可知！」须菩提七回合开示：我无所论说乃至不说一字；化人喻、梦喻、深涧喻、幻师喻——一切法无说者无听者无知者；色非深非妙；法中不说名字。【论】夜叉语况（深渊驶水得船可渡）；毕竟空言语道断；诸观灭故语言断故，不可说不可听不可知，无受无著则入涅槃。</p>''')
    emit_range(i_s3, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(offs):
        return ''.join(f'<a class="ol-ch" href="#ch-{n}">{n}　{CHAIN[n-1][0]}</a>'
                       for n in offs)
    CH_SEC = [(1, range(1, 19)), (2, range(19, 28)), (3, range(28, 37)),
              (4, range(37, 42))]
    ol = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, num, title in [('sec-1', '壹', '天主来集·三问般若'), ('sec-2', '贰', '色空菩萨空·应住不应住'),
                            ('sec-3', '叁', '破「住」释疑·位次差别'), ('sec-4', '肆', '无说无听·四喻')]:
        ol += f'<a class="ol-sec" href="#{sid}">{num} {title}</a>'
        for s, rng in CH_SEC:
            if f'sec-{s}' == sid:
                ol += chain_links(rng)
    ol += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    H.append(FOOT_HTML.replace('OL_SECS', ol))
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
HERE = 54  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十四</b>（天主品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这是一部什么书？</h3>
    <p>《大智度论》是<b>龙树</b>（约二三世纪）为《摩诃般若波罗蜜经》（大品般若经，90 品）所写的<b>注释</b>，后秦时由<b>鸠摩罗什</b>在长安逍遥园译出。梵本十万偈，罗什「三分除二」译为一百卷——本页为卷五十四，释「天主品」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题，标注为「问」；少数是代外道、声闻发出的<b>问难</b>，标注为「问·难」。本卷看点：帝释代诸天请法的<b>三问总纲</b>，与末章诸天子「般若了不可知」引发的<b>无说之辩</b>七回合。<span class="fu-demo">复次</span>表示「再补充一条理由」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-jing"></i>经 · 经文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替三组。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（45–75 分钟）</h3>
    <p>① 壹章三问总纲＋bigq，论中选读<b>三问释体行住</b>与<b>十法各有力</b>（15 分钟）→ ② 贰章色空菩萨空与「不应住」清单扫读（10 分钟）→ ③ 叁章破住释疑选读<b>治田喻</b>（10 分钟）→ ④ 肆章<b>无说之辩</b>七回合与四喻精读（15 分钟）＋读毕自测。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">以无所得故</div><div class="sub">三问的统一答法</div><div class="tap">点击展开</div></div>
    <div class="back">云何住、何等是般若、云何行——答案都是同一条：应萨婆若心，观色无常乃至寂灭，「以无所得故」。有所得即不应住，无所得方名般若波罗蜜。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不应住＝真住</div><div class="sub">色空菩萨空不二不别</div><div class="tap">点击展开</div></div>
    <div class="back">「若能于五众中心离不住，则是住义」——不破清净住，但破计我取相心住，如治田去其秽草。诸佛无有住处，菩萨随佛学：非住非不住。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无说无听</div><div class="sub">般若中无说者听者知者</div><div class="tap">点击展开</div></div>
    <div class="back">文字非般若波罗蜜；一切法如化如梦如幻——无说者、无听者、无知者。诸观灭故语言断，不可说不可听不可知，无受无著则入涅槃。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="云何是般若—问体；云何行—问初入方便行；云何住—问深入究竟住。三层由浅入深，帝释一问实含三问。"><b>问一</b>帝释三问（是般若／行／住）论中如何分别？</div>
  <div class="qz" data-a="先观诸法空无所有，心退没欲取涅槃——涅槃即无为相；故说四果乃至佛无为相不应住。有为相虚诳亦不住；福田亦不住，以菩萨应等心布施、破分别福田。"><b>问二</b>为什么连「须陀洹果无为相」「佛福田」也不应住？</div>
  <div class="qz" data-a="以人所不解况己未悟，不必事趣皆同；夜叉语眼见相传皆可知，如深渊驶水得船可渡；深般若毕竟空无定相，不可传译得悟——言语道断。"><b>问三</b>诸天子何以举夜叉语与般若相况？须菩提如何答？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十五</b>　幻人听法品：帝释问「幻人何故听法？」须菩提以幻人答——化人说法、听者亦化；般若波罗蜜不异幻人，幻人不异般若波罗蜜。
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
<div class="credits">生成自 split/54.md 双语对勘版与 split/54.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十四</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d54-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d54-trans')}catch(e){}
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
  var segs=[].slice.call(document.querySelectorAll('.seg[id^="ch-"],.qcard[id^="ch-"],.lemma-card[id^="ch-"]'));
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
<title>大智度论 · 卷五十四 · 对话流剧场</title>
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
.sw-jing{background:var(--bronze)}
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
  <h1>大智度论<span class="vol">卷第五十四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">天主品——天主来集·三问般若 — 色空菩萨空·应住不应住 — 破住释疑·位次差别 — 无说无听·四喻</div>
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
