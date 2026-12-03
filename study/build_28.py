#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十八 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_28.py split/28.md split/28.notes.md study/28.html

数据：
    split/28.md        原文＋白话逐段对照
    split/28.notes.md  ① 术语　释义……（42 条）
输出：
    study/28.html      单文件自包含教学页（一卷一页）

卷二十八结构（通读 split/28.md 后手工标注；【经】/【论】交替五次，
末尾另起小节「布施随喜心过上第四十四」）：
    章壹   欲住六神通——五通菩萨所得、六通佛所得（漏尽通二种）；漏尽
           受生之辩二回合（菩萨漏尽云何复生→法性生身非三界生；罗汉习
           未尽何以不生→无大悲无本誓）；神通次第：神足通修法（系心虚
           空、常坏色粗重相）、与一切入之别（观相 vs 实水）、变化皆实
           （法无定相）；三种神通唯佛具足；天耳通；《禅经》次第难；
           佛三夜降魔得通（缘）；二种菩萨；四禅各通易得
    章贰   一切众生意所趣向——他心通知境少（欲色界现在）；凡夫声闻
           辟支佛通知境递广；无碍解脱；心去不去之难（心不去不住而能
           知，性诳无来去）；有边无边之辩二回合（悉知则有边？→二俱无
           边函大盖大；佛何以说无边→着无边是邪见、无常入真谛）；波梨
           国四十比丘五恒河血·积骨过山（缘）；无边故发不杀戒
    章叁   胜二乘智慧——声闻智慧（总相别相、二三四门、苦法忍至空空
           三昧）；辟支佛三别（时节利根福德）；果圣佛子皆无菩萨之难
           （答：佛法二种，摩诃衍广大）；宝顶经轮王千子·频伽鸟喻；
           《明网经》普华菩萨与舍利弗法性之辩（缘＋对，全卷戏剧高潮）；
           本生经骨笔血墨合集众智；五度庄严
    章肆   陀罗尼门·三昧门——闻持陀罗尼四方便（周利槃陀迦）；入音声
           陀罗尼（骂不瞋赞不喜）；字入门陀罗尼（四十二字）；五百陀罗
           尼门；声闻三昧与摩诃衍三昧；三昧名目列举（无量净至一切乐
           说）；三昧即是门（牵衣一角·蜂王喻）；展转为门；尸罗近门、
           余度远门；陀罗尼与三昧之别（心相应/心不相应、坏瓶得火喻）；
           声闻法何以无陀罗尼（掬水与瓶瓮喻）
    章伍   布施随喜心过上（第四十四）——随喜义（卖香喻，无损二主）；
           随喜何以胜二乘六事（回向菩提、吹贝少气大音、少水入海）；
           有何奇特之难（工匠指授·主将受功喻）；何以但说菩萨随喜胜；
           六事摄一切二乘法；胜名义（一华色香·蜂取味喻）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；重复【经】/【论】标记用
find_from「自某块起向后」查找。
标注取舍（宁保守）：
  · 佛三夜降魔得通为独立叙事段，标「缘」；波梨国四十比丘（五恒河血、
    积骨过鞞浮罗山）两段标「缘」；
  · 《明网经》普华菩萨与舍利弗之法性问答整段标「缘」（论辩框架），段内
    以「舍利弗言／普华言」等起头的对白块按「对」声部渲染——本卷 voice_of
    将 CUES 判定置于 story 判定之前（有意的局部调整，使对白在对声部）；
  · 他宗问难判定：漏尽受生二难、心去不去难、有边无边二难、果圣佛子皆
    无菩萨之难标「问难」；其余多为论主设问／经文相违之设问。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '28'
SRC   = os.path.join(BASE, 'split', '28.md')
NOTES = os.path.join(BASE, 'split', '28.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '28.html')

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

# ---------------- 2. 语义标注层 ◆ 卷二十八（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：六神通（24 目）——
CHAIN1 = [
    ('设问：五通与六神通', '问曰：如〈赞菩萨品〉中言',
     '〈赞菩萨品〉言菩萨皆得五神通，今何以言住六神通？——五通菩萨所得，六通佛所得。'),
    ('难：往生品说住六神通', '问曰：〈往生品〉中说',
     '〈往生品〉又说菩萨住六神通——两经如何会通？'),
    ('答：漏尽通有二种', '答曰：第六漏尽神通有二种',
     '漏习俱尽是佛、漏尽习不尽是菩萨——习不尽故言五通，漏尽故言住六通。'),
    ('难：菩萨漏尽云何复生', '问曰：若菩萨漏尽，云何复生',
     '难：一切受生皆由爱相续，如米已去壳不生——漏尽云何还受生。'),
    ('答：法性生身，非三界生', '答曰：先已说：“菩萨入法位',
     '入法位住阿鞞跋致，末后肉身尽得法性生身——烦恼习因缘受生，非三界生。'),
    ('难：罗汉习未尽何以不生', '问曰：阿罗汉烦恼已尽',
     '罗汉烦恼已尽习亦未尽，何以不生法性身还入世间？'),
    ('答：无大悲无本誓', '答曰：阿罗汉无大慈悲',
     '罗汉无大慈悲、无本誓愿度众生，又以实际作证已离生死——故不受生。'),
    ('设问：神通次第·神足通修法', '问曰：神通有何次第',
     '菩萨离五欲得诸禅，为众生取神通现希有事；系心身中虚空、常取空轻相。'),
    ('神足通：飞与变化诸物', '未筹量已，自知心力大',
     '常坏色粗重相、常修轻空相便能飞；令地作水、金作瓦砾——诸物各能令化。'),
    ('难：与一切入何异', '问曰：若尔，与“一切入',
     '既如此，与禅定「一切入」观想有何差别？'),
    ('答：一切入是神通初道', '答曰：“一切入”是神通初道',
     '先以一切入、背舍、胜处柔伏其心；一切入但自见水相，神通则自他皆见实水。'),
    ('难：一切入何以不实水', '问曰：一切入亦是大定',
     '一切入亦是大定，何以不能令实水自他皆见？'),
    ('难：二定变化事为实为虚', '问曰：二定变化事为实为虚',
     '若实，石云何作金？若虚，圣人云何行不实法？'),
    ('答：变化皆实·法无定相', '答曰：皆实，圣人无虚也',
     '三毒已拔故皆实——一切法无定相，酥蜡得火成湿、水得寒成冰，故可转；若本有定相则不可变。'),
    ('三种神通：唯佛具足', '三者、诸贤圣神通',
     '贤圣神通于六尘中随意自在（见好生厌、见丑生乐、离好丑行舍）——此自在神通唯佛具足。'),
    ('天耳通：游诸佛国求远闻', '菩萨得是神通，游诸佛国',
     '异国语言不同、远微细声不闻故求天耳——得色界四大造清净色，粗细远近通达无碍。'),
    ('难：《禅经》次第与先如意相违', '问曰：如《禅经》中说',
     '《禅经》说先得天眼乃至最后求如意通——何以论中先说如意神通？'),
    ('答：粗者多细者少·天眼易得', '答曰：众生粗者多、细者少',
     '如意通能兼粗细度人多故先说；得法异、数法异——多先求天眼以易得故。'),
    ('缘：佛三夜降魔得通', '复次，初夜时，魔王来欲',
     '佛传式叙事：初夜降魔兵器化璎珞得如意通，中夜魔去生天耳天眼，后夜知心求漏尽。'),
    ('难：已得无生忍何以自疑', '问曰：菩萨已得无生法忍',
     '菩萨世世常得果报神通，何以树下自疑「见而不知其心」？'),
    ('答：二种菩萨·三夜是佛神通', '答曰：有二种菩萨',
     '法性生身菩萨与方便受人法菩萨；三夜所得是佛神通——行人法故自疑无咎。'),
    ('设问：次第亦有不尔时耶', '问曰：六神通次第，常初天眼',
     '六通常先天眼后漏尽，亦有不按次第的吗？'),
    ('答：四禅各通易得', '答曰：多先天眼、后漏尽智',
     '或随所好修：初禅天耳易得（有觉观）、二禅天眼易得、三禅如意易得、四禅诸通皆易得。'),
    ('收束：宿命等三通如十力说', '宿命等三神通义',
     '宿命、他心、漏尽三通之义如「十力」中说——本卷不再重复。'),
]

# —— 章贰链：一切众生意所趣向（15 目）——
CHAIN2 = [
    ('难：他心通已说，何以重说', '问曰：六通中已说',
     '六通中已说「知他心通」，今何以重说？——他心通境界少，但知欲色界现在心。'),
    ('答：他心通境界少', '答曰：知他心通境界少',
     '但知欲界色界现在众生心心数法，不知过去未来及无色界。'),
    ('凡夫·声闻·辟支佛通知境', '凡夫通，于上四禅地',
     '凡夫知四天下、声闻知千世界、辟支佛知百千世界；上地钝根不知下地利根心。'),
    ('问：以何智能知一切心', '问曰：以何智能知一切',
     '究竟凭何等智慧，能悉知一切众生心心数法？'),
    ('答：无碍解脱', '答曰：诸佛有无碍解脱',
     '诸佛入无碍解脱能知一切心；大菩萨得相似无碍解脱；新学菩萨求之。'),
    ('难：心去耶？不去耶？', '问曰：“心所趣向”',
     '难：心若去则无心如死人；若不去，云何能知？——依意缘法意识生，不去则无和合。'),
    ('答：心不去不住而能知', '答曰：心不去、不住而能知',
     '一切法无来无去相；有来去即堕常见——心如幻化，无有知者见者而能遍知。'),
    ('引〈叹摩诃衍品〉：性诳故知', '如〈叹摩诃衍',
     '心心数法性实虚诳无来无去，故佛能知；若性实不诳，佛反不能知。'),
    ('比丘贪求喻：不取相则知', '譬如比丘，贪求者不得',
     '贪求者不得供养、无所贪求则无所乏短——分别取相不得实法，不取相则通达无碍。'),
    ('难：悉知则有边，云何一切种智', '问曰：一切众生诸心可得',
     '若悉知则众生有边；若不知，云何说悉知、云何有一切种智？'),
    ('答：二俱无边，函大盖大', '答曰：一切众生心心数法',
     '佛语皆实必有一切智人；众生无边、一切种智亦无边——如函大盖亦大。'),
    ('难：佛何以处处说无边', '问曰：若有边、无边二俱不实',
     '有边无边既属戏论，佛何以处处说「无边」？'),
    ('答：着无边是邪见·无常入真谛', '答曰：众生无边，佛智慧',
     '着无边取相戏论是邪见，如常无常入十四难；依无常观入诸法空便是实——说无边令厌生死。'),
    ('缘：波梨国四十比丘·五恒河血', '譬如波梨国四十比丘',
     '五恒河水不如一劫畜生中屠割之血；一劫积骨过于鞞浮罗大山——诸比丘闻已即时得道。'),
    ('复次：无边故发受不杀戒', '复次，闻十方众生无边故',
     '闻众生无边受不杀戒得无边福德；初发意菩萨应受供养——佛悉知心如日照天下。'),
]

# —— 章叁链：胜二乘智慧（13 目）——
CHAIN3 = [
    ('问：何等是声闻智慧', '问曰：何等是声闻、辟支佛',
     '欲胜二乘智慧，先要知道二乘智慧是什么。'),
    ('答：总相别相观诸法实相', '答曰：以总相、别相观诸法',
     '初以分别诸法智慧（别相），后用涅槃智慧（总相）——是声闻智慧。'),
    ('复次：二门·三门·四门分别', '复次，知是法为解',
     '解缚、流还、生灭、味患、逆顺、此岸彼岸等二门；味患离三解脱门相应三门；四念处等四门。'),
    ('苦法忍至空空三昧皆声闻智', '复次，从苦法智忍',
     '从苦法智忍慧乃至空空三昧智皆是声闻智；略说厌世念涅槃——与菩萨是一智慧，但无方便大悲为异。'),
    ('问：辟支佛智慧云何', '问曰：声闻如是，辟支佛',
     '声闻智慧已明，辟支佛智慧又如何？'),
    ('答：时节·利根·福德三别', '答曰：声闻智慧即是辟支佛',
     '体同而时节（无佛世）、利根（深入）、福德（有相）有别；疾者四世、久者百劫。'),
    ('难：果圣佛子皆无菩萨', '问曰：如佛说有四种沙门果',
     '四沙门果、五佛子、三菩提中皆无菩萨——云何言菩萨胜二乘智慧？'),
    ('答：佛法二种·摩诃衍广大', '答曰：佛法有二种',
     '声闻法但赞声闻事；摩诃衍广大故说菩萨发心、十地入位、净佛世界、成就众生——菩萨次佛。'),
    ('宝顶经：轮王千子·频伽鸟喻', '如是摩诃衍经中，处处赞',
     '轮王九百九十九子不贵、胎中王种七日诸天敬重；频伽鸟在㲉其音已胜众鸟。'),
    ('缘：《明网经》普华之辩', '如《明网经',
     '全卷戏剧高潮：舍利弗叹菩萨乐说法要，普华菩萨连环追问法性——法性无境界、非得相、常灭、凡圣一如。'),
    ('问：菩萨智慧何以胜', '问曰：何因缘故，菩萨智慧',
     '义理之外，何等因缘令菩萨智慧胜二乘？'),
    ('答：本生经：骨笔血墨·合集众智', '答曰：如一本生经中说',
     '无量劫无苦不行：赴火投岩、剥皮为纸、骨笔血墨书写经法——合集众智故云何不胜。'),
    ('复次：五度庄严·十地势力', '复次，菩萨智慧，五波罗蜜',
     '五波罗蜜佐助庄严、方便慈悲故不为邪见妨；住十地中智慧势力深大故胜。'),
]

# —— 章肆链：陀罗尼门·三昧门（26 目）——
CHAIN4 = [
    ('闻持陀罗尼：周利槃陀迦', '“陀罗尼”，如〈赞菩萨品〉',
     '「门」是得陀罗尼的方便：系心拭革屣等相似事——初学三闻能得，成者一闻不忘。'),
    ('神咒力·先世行业二方便', '或时神咒力故',
     '第二方便入禅定得不忘解脱；或神咒力、或先世行业因缘——所闻皆持。'),
    ('入音声陀罗尼：骂不瞋赞不喜', '复次，菩萨闻一切音声语言',
     '知音声念念生灭如响，鼓声无作者毕竟空——百千劫骂詈不瞋、称赞不喜。'),
    ('字入门陀罗尼：四十二字', '复次，有陀罗尼，以是四十',
     '阿提言初、阿耨波柰言不生——闻阿字即入一切法初不生；字字皆入实相。'),
    ('五百陀罗尼门：善法功德藏', '复次，菩萨得是一切三世无碍',
     '得三世无碍明等诸三昧，一一三昧中得无量陀罗尼——和合名五百陀罗尼门。'),
    ('声闻三昧：三三昧·空空三昧', '“诸三昧门”者，三昧有二种',
     '三昧分声闻、摩诃衍二种：三三昧、空空三昧、有觉有观等——一切禅定亦名三昧。'),
    ('四禅亦禅亦定·欲界有三昧', '四禅亦名禅，亦名定',
     '四禅亦禅亦定亦三昧；欲界有二十二道品故知有三昧——三昧在十一地中。'),
    ('摩诃衍三昧：首楞严乃至虚空际', '“摩诃衍三昧”者，从“首楞严三',
     '从首楞严三昧乃至虚空际无所著解脱三昧、见一切佛三昧——无量阿僧祇菩萨三昧。'),
    ('三昧名目：无量净·威相', '如有三昧名“无量净”',
     '无量净能示现一切清净身；威相能夺日月威德。'),
    ('三昧名目：焰山·雷音·娱乐', '有三昧名“焰山”',
     '焰山夺释梵威德、出尘灭三毒、无碍光照一切佛国、不忘一切法、声如雷音、能娱乐一切众生。'),
    ('三昧名目：喜见无厌·陀罗尼王', '有三昧名“喜见无厌”',
     '喜见无厌、功德报不可思议一缘中乐、知一切音声语言、集一切福富乐果报（默然而众闻法）、出高一切陀罗尼王、一切乐说。'),
    ('收束：无量力势三昧', '如是等无量力势三昧',
     '如是等名目繁多、具无量力势之大三昧。'),
    ('问：三昧即是三昧门不', '问曰：是三昧即是三昧门不',
     '这三昧本身，是不是就是「三昧门」？'),
    ('答：即是', '答曰：三昧即是三昧门',
     '三昧即是三昧门——体一而名二。'),
    ('问：何不但说三昧说三昧门', '问曰：若尔者，何以不但说',
     '既是同一事，何必加一「门」字？'),
    ('答：牵衣一角·蜂王喻', '答曰：佛诸三昧无量无数',
     '佛三昧如虚空无边，尽说则菩萨心退没——入一门摄无量三昧，如牵衣一角举衣皆得。'),
    ('复次：展转为门·暖顶忍', '复次，展转为门',
     '欲界系三昧是未到地门、未到地是初禅门……暖顶忍世第一展转乃至苦法忍是金刚三昧门。'),
    ('三昧三相：入住出', '略说“一切三昧有三相',
     '一切三昧有入住出三相：出相入相名为门，住相是三昧体。'),
    ('尸罗是近门：戒定慧三支', '复次，尸罗波罗蜜',
     '清净戒支是定支门、定支生慧支，三支断烦恼与涅槃——尸罗及智慧名三昧近门。'),
    ('余三度远门·十地展转为门', '复次，初地是二地三昧门',
     '布施忍辱精进是远门；初地是二地门……十地是无量诸佛三昧门。'),
    ('问：陀罗尼门三昧门同异', '问曰：陀罗尼门、三昧门为同',
     '陀罗尼门与三昧门为同为异？若同何重说？若异有何义？'),
    ('答：三昧心相应·陀罗尼俱', '答曰：先已说三昧门',
     '三昧但是心相应法；陀罗尼亦心相应、亦心不相应。'),
    ('问：云何知心不相应', '问曰：云何知陀罗尼是心不相应',
     '凭什么说陀罗尼是「心不相应」（不待意识维持）？'),
    ('答：闻持不失·坏瓶得火喻', '答曰：如人得“闻持陀罗尼”',
     '得闻持者虽瞋恚亦不失、如影随形；三昧久习成陀罗尼——坏瓶得火烧熟能持水、能度河。'),
    ('问：声闻法何以无陀罗尼', '问曰：声闻法中何以无是',
     '声闻法中何以无「陀罗尼」之名？'),
    ('答：小法无大·掬水与瓶瓮', '答曰：小法中无大',
     '小法无大不应问，如小家无金银；声闻如渴得一掬水足，菩萨供大众须瓶瓮持水——陀罗尼世世常随。'),
]

# —— 章伍链：布施随喜心过上（14 目）——
CHAIN5 = [
    ('随喜心：卖香喻', '“随喜心”者，如〈随喜品〉',
     '见人作福心随欢喜赞言善哉——如卖香买香傍者得香，无损二主，功德俱得。'),
    ('问：云何随喜胜财施', '问曰：菩萨云何能以随喜心',
     '菩萨何以能凭一念随喜，胜过二乘亲身财布施？'),
    ('答：回向菩提·吹贝少气大音', '答曰：声闻、辟支佛行是布施',
     '随喜福德回向菩提度一切众生；以实相智慧心随喜；如少物献王报多、吹贝气少音大、少水入海穷劫不尽。'),
    ('持戒解脱知见亦如是', '持戒、三昧、智慧、解脱、解',
     '随喜胜过之理，于持戒、三昧、智慧、解脱、解脱知见亦复如是。'),
    ('难：次第本然，有何奇特', '问曰：若诸佛次第有菩萨',
     '佛下有菩萨、菩萨下有二乘，随喜胜之何足为奇？'),
    ('答：工匠指授·主将受功', '答曰：不以声闻、辟支佛布施',
     '非以正行比正行——随喜且胜何况自行；如工匠指授三倍受赏、主将坐受战功。'),
    ('难：何以但说菩萨随喜胜', '问曰：若随喜心故胜于布施',
     '随喜既能胜，何以经中只说菩萨随喜能胜？'),
    ('答：凡夫烦恼覆心不能胜', '答曰：凡夫人烦恼覆心',
     '凡夫烦恼覆心、吾我未断、着世间乐不能胜；声闻辟支佛同在声闻地故互不说胜。'),
    ('问：何以但说六事', '问曰：声闻、辟支佛功德法甚多',
     '二乘功德法甚多，何以经中只说六事（施戒定慧解脱解脱知见）？'),
    ('答：六事摄一切二乘法', '答曰：此六事法中摄一切',
     '布施摄信闻、持戒摄三戒、定摄诸禅、慧摄三慧、解脱摄二解脱、解脱知见摄尽智。'),
    ('复次：不向涅槃不说过上', '复次，若不向涅槃功德',
     '不指向涅槃的功德浅薄，故不在此说「过其上」。'),
    ('问：胜名义云何', '问曰：“胜”名力势相夺',
     '「胜」含力势相夺之义，菩萨不与二乘竞，云何言胜？'),
    ('答：一华色香·蜂取味喻', '答曰：“胜”名但于一事中',
     '同一事中以智慧方便心力故得福多：人取色香、蜂取味成蜜；器大得水多。'),
    ('收束：六事如诸品中说', '是六法，初、布施',
     '六事分别声闻辟支佛法：布施如檀波罗蜜义、持戒如尸罗义、后四如念佛义中说。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：壹「漏尽受生之辩」二回合、贰「有边无边之辩」二回合
ROUND_GROUPS = [
    ('漏尽受生之辩', [
        ('问曰：若菩萨漏尽，云何复生', '菩萨漏尽，云何还受生？',
         '难：受生皆由爱相续，如米去壳不生——答：入法位得法性生身，习气因缘受生非三界生。'),
        ('问曰：阿罗汉烦恼已尽', '罗汉习未尽，何以不生？',
         '答：罗汉无大慈悲、无本誓愿，又以实际作证已离生死——故不受法性生身。'),
    ], '问曰：神通有何次第'),
    ('有边无边之辩', [
        ('问曰：一切众生诸心可得悉知不', '悉知则有边，云何一切种智？',
         '答：佛语皆实必有一切智人；众生无边、种智亦无边——函大盖亦大。'),
        ('问曰：若有边、无边二俱不实', '佛何以处处说无边？',
         '答：着无边取相是邪见（十四难）；依无常入空便是实——说无边令厌生死长久。'),
    ], '复次，闻十方众生无边故'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：若菩萨漏尽，云何复生',       # 声闻立场难：漏尽不应受生
    '问曰：阿罗汉烦恼已尽',             # 再难：罗汉习未尽何以不生
    '问曰：“心所趣向”',                 # 外人难：心去则无心，不去云何知
    '问曰：一切众生诸心可得',           # 有边无边难
    '问曰：若有边、无边二俱不实',       # 再难：佛何以处处说无边
    '问曰：如佛说有四种沙门果',         # 声闻地难：果圣佛子皆无菩萨
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('复次，初夜时，魔王来欲', '复次，初夜时，魔王来欲'),      # 佛三夜降魔得通（单块叙事）
    ('譬如波梨国四十比丘', '诸比丘闻是已'),                    # 五恒河血·积骨过鞞浮罗山
    ('如《明网经', '是名法性相如'),                      # 普华菩萨与舍利弗法性之辩（含维摩诘经收束）
]
# 对白引文起头（本卷 voice_of 先判 CUES 再判 story，使《明网经》对白入「对」声部）
CUES = ('舍利弗言：', '普华言：', '普华又问：', '普华复问：', '舍利弗语普华言：',
        '舍利弗白佛言：', '答言：', '又问：')

PREF_LEADS = {}

QCARD_ANCHORS = [
    '问曰：如〈赞菩萨品〉中言',     # 壹章开篇之问
    '问曰：六通中已说',             # 贰章开篇之问
    '问曰：何等是声闻、辟支佛',     # 叁章开篇之问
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

# ---------------- 4. 渲染（与模板一致；qcard 补链号轨） ----------------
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
    o_esc = html.escape(b['orig'])
    is_verse = '\n' in b['orig'] and voice != 'jing'
    inner = mark_inline(termify(o_esc, TERMS))
    if is_verse:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has_trans = ' has-trans' if t else ''
    is_nan = voice == 'q' and b['orig'].startswith(tuple(NANnan))
    kind = ' nan' if is_nan else ''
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

    # ---- 卷内定位 ----
    i_title = find(blocks, '大智度论初品中欲住六神通')        # 卷首标题
    i_tract = find(blocks, '◎大智度论释布施随喜心')           # 末尾另起小节标题
    J = []
    st = 0
    for _ in range(5):                                        # 五段【经】
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_volend = find(blocks, '大智度论卷第二十八')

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

    caption_set = {i_title, i_tract}

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'      # 偈颂仍按偈声部
        if o.startswith(CUES): return 'cue'   # 对白优先于 story（本卷《明网经》对白）
        if i in story_set: return 'story'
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
                tr = (f'<p class="trans">{html.escape(b["trans"])}</p>'
                      if b['trans'] else '')
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}{tr}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第二十八 终 ——</div>')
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

    # —— 壹 六神通 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>欲住六神通</h2>
    <span class="meta">二十四目 + 二回合 · 约{chars(J[0], J[1])}千字</span></div>
    <p class="lead">【经】一句「欲住六神通，当学般若波罗蜜」。【论】先辨五通六通（<b>漏尽通有二种</b>）与漏尽受生之辩；次说神通次第：<b>神足通修法、与一切入之别、变化皆实法无定相</b>；三夜降魔得通（缘）；四禅各通易得。</p>''')
    emit_range(i_title, J[1] - 1)
    H.append('</section>')

    # —— 贰 一切众生意所趣向 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>知一切众生意所趣向</h2>
    <span class="meta">十五目 + 二回合 · 约{chars(J[1], J[2])}千字</span></div>
    <p class="lead">【经】欲知一切众生意所趣向。【论】他心通知境少，佛以<b>无碍解脱</b>悉知一切心；<b>心不去不住而能知</b>（性诳无来去）；<b>有边无边之辩</b>——众生无边、种智亦无边，如函大盖大；波梨国四十比丘五恒河血、积骨过山（缘）。</p>''')
    emit_range(J[1], J[2] - 1)
    H.append('</section>')

    # —— 叁 胜二乘智慧 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>胜二乘智慧</h2>
    <span class="meta">十三目 · 约{chars(J[2], J[3])}千字</span></div>
    <p class="lead">【经】欲胜一切声闻辟支佛智慧。【论】先释二乘智慧（总相别相、四门分别），再答「果圣佛子皆无菩萨」之难——<b>摩诃衍广大故说菩萨事</b>；宝顶经轮王千子喻；全卷戏剧高潮<b>《明网经》普华菩萨与舍利弗法性之辩</b>（凡圣皆不出法性等相）；本生经骨笔血墨合集众智。</p>''')
    emit_range(J[2], J[3] - 1)
    H.append('</section>')

    # —— 肆 陀罗尼门·三昧门 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>陀罗尼门 · 三昧门</h2>
    <span class="meta">二十六目 · 约{chars(J[3], i_tract)}千字</span></div>
    <p class="lead">【经】欲得诸陀罗尼门、诸三昧门。【论】闻持、入音声、字入门、五百陀罗尼；三昧分声闻与摩诃衍（首楞严乃至虚空际）；<b>入一门摄无量三昧</b>（牵衣一角·蜂王喻）；陀罗尼与三昧之别：<b>三昧但心相应，陀罗尼世世常随</b>（坏瓶得火喻、掬水瓶瓮喻）。</p>''')
    emit_range(J[3], i_tract - 1)
    H.append('</section>')

    # —— 伍 布施随喜心过上 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>布施随喜心过上（第四十四）</h2>
    <span class="meta">十四目 · 约{chars(i_tract, i_volend + 1)}千字</span></div>
    <p class="lead">新起小节释「随喜过上」。随喜如<b>卖香喻</b>：傍人得香无损二主；菩萨以随喜福德<b>回向菩提</b>故胜二乘六事——如吹贝气少音大、少水入海穷劫不尽；工匠指授三倍受赏、主将坐受战功；六事摄尽二乘法。</p>''')
    emit_range(i_tract, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 欲住六神通', CHAIN1),
                             ('sec-2', '贰 知一切众生意趣', CHAIN2),
                             ('sec-3', '叁 胜二乘智慧', CHAIN3),
                             ('sec-4', '肆 陀罗尼门·三昧门', CHAIN4),
                             ('sec-5', '伍 布施随喜过上', CHAIN5)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷二十八已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十八）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 28  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十八</b>（六神通）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷二十七说菩萨位与不退转，本卷接着讲神通与智慧：<b>欲住六神通→知一切众生意趣→胜二乘智慧→陀罗尼门三昧门</b>，末尾新起小节<b>布施随喜心过上</b>（卷二十九续完）。本卷藏一个名场面：普华菩萨与舍利弗的「法性之辩」。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：三组关键分界</h3>
    <p>①五通与六通（漏尽通二种，罗汉无大悲故不生）；②他心通与佛「悉知一切心」（心不去不住而能知）；③三昧与陀罗尼（三昧但心相应，陀罗尼世世常随——坏瓶得火喻）。神通变化为何是实的？答：<b>一切法无定相</b>。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替五次，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章六神通＋漏尽受生之辩（20 分钟）→ ② 贰章有边无边之辩＋波梨国故事（15 分钟）→ ③ 叁章直奔《明网经》普华之辩（20 分钟，本卷精华）→ ④ 肆章抓「坏瓶得火」与「掬水瓶瓮」二喻（20 分钟）→ ⑤ 伍章随喜六事速读（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">五通菩萨，六通属佛</div><div class="sub">漏尽通有二种</div><div class="tap">点击展开</div></div>
    <div class="back">漏习俱尽是佛、漏尽而习不尽是菩萨（故言五通又说住六通）。罗汉漏尽习未尽而不受生：无大慈悲、无本誓愿、实际作证已离生死；菩萨以习气因缘受法性生身，非三界生。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">心不去不住而能知</div><div class="sub">有边无边，函大盖大</div><div class="tap">点击展开</div></div>
    <div class="back">心若去则无心如死人，若不去云何能知？答：心不去不住，一切法无来无去相、性实虚诳——故佛能悉知；众生无边、种智亦无边，如函大盖亦大；有边无边是十四难戏论。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">坏瓶得火，方能持水</div><div class="sub">三昧与陀罗尼之别</div><div class="tap">点击展开</div></div>
    <div class="back">三昧但心相应，陀罗尼亦心不相应——得闻持者虽瞋不失、如影随形、世世常随。禅定无智慧如坏瓶遇水即化；得实相智慧如坏瓶得火烧熟，能持水、能度河。声闻如渴得一掬水，菩萨须瓶瓮持水供大众。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="漏尽通有二种：漏习俱尽（佛）与漏尽习不尽（菩萨）——习不尽故言皆得五通，漏尽故言住六神通。罗汉虽漏尽而不受生：无大慈悲、无本誓愿度众生，且以实际作证已离生死。"><b>问一</b>〈赞菩萨品〉说菩萨得五神通，〈往生品〉又说住六神通，如何会通？罗汉何以不受生？</div>
  <div class="qz" data-a="悉知则有边之难答：佛语皆实，必有一切智人；众生无边、一切种智亦无边——如函大盖亦大。心去不去之难答：心不去不住而能知，一切法无来无去相，性实虚诳故佛能知——无有知者见者。"><b>问二</b>「悉知一切众生心」岂非意味众生有边？「心去耶不去耶」之难如何答？</div>
  <div class="qz" data-a="三昧但心相应；陀罗尼亦心相应亦心不相应——虽瞋恚亦不失，如影随形，世世常随。坏瓶得火烧熟方能持水度人：禅定无智慧如坏瓶，得实相慧则能持菩萨二世无量功德。声闻如渴得一掬水，菩萨须瓶瓮持水。"><b>问三</b>陀罗尼与三昧有何差别？「坏瓶得火」喻说什么？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十九</b>　布施随喜心过上之余（禅定解脱三昧之随喜）——随后转入<b>回向释论第四十五</b>：随喜福德与回向阿耨多罗三藐三菩提，成就众生、常不离诸佛（金翅鸟二翅喻）。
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
<div class="credits">生成自 split/28.md 双语对勘版与 split/28.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十八（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d28-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d28-trans')}catch(e){}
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
<title>大智度论 · 卷二十八 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十八：纸面排印风 ============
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
/* 经→论交替（本卷【经】/【论】交替五次） */
.divider{display:flex;align-items:center;gap:12px;margin:26px 0 12px;font-size:.76rem;letter-spacing:.28em}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--line)}
.divider span{padding:1px 10px 1px 14px;border-radius:999px;border:1px solid}
.divider.d-jing span{color:var(--bronze);border-color:var(--bronze)}
.divider.d-lun span{color:var(--cinnabar);border-color:var(--cinnabar)}
.v-jing .who{background:var(--bronze);color:#fdfaf2}
.v-jing{background:#f6f1df;border-left:2px solid var(--bronze);padding-left:13px}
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
.qcard.nan{border-top-style:dashed}
.qcard.nan .qk{letter-spacing:.12em}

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
  <h1>大智度论<span class="vol">卷第二十八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">欲住六神通 — 知一切众生意趣 — 胜二乘智慧 — 陀罗尼门·三昧门 — 布施随喜过上</div>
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
