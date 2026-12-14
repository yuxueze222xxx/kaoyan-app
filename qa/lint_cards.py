# -*- coding: utf-8 -*-
"""题库体检器 —— 把用户报过的每一类错题变成可复跑规则。

规则（每报一类错就新增一条）：
 R1 末尾挂标题：答案最后一行是下一节的标题，正文不在这张卡里
 R2 分点碎片卡：答案就是母题里的某一个分点
 R3 题名万能词：题名是“共同点/缺点/优点/作用/概念/内容/意义”这类空标题
 R4 同题重复：同科目同题名出现多次
 R5 OCR 错字：常见 OCR 混淆字（丙酣酸/膜岛素/剌激…）

用法：
  python3 qa/lint_cards.py              # 全库体检，写 qa/report.json + qa/report.md
  python3 qa/lint_cards.py --similar ID # 用户报了某张卡，先跑同类扫描
"""
import json, re, sys, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cards = json.load(open(os.path.join(BASE, 'cards.json')))
pages = json.load(open(os.path.join(BASE, 'pages.json')))
SUB2KEY = {'学校体育学': '校体', '运动生理学': '生理', '运动训练学': '训练'}
def txt(a): return a if isinstance(a, str) else '\n'.join(map(str, a))
def norm(s): return re.sub(r'[\s\u3000]', '', s or '')
ALLPG = {k: norm(''.join(v)) for k, v in pages.items()}
HEAD = re.compile(r'^[（(]?(\d+)[）).、]\s*')
SEC = re.compile(r'^(第[一二三四五六七八九十]+[节章]|[一二三四五六七八九十]+[．.]\d|[一二三四五六七八九十]+[．.])')
BAN = {'名词解释', '优点', '缺点', '共同点', '区别之处', '内容', '意义', '概念', '特点', '作用', '方法', '步骤', '任务'}
OCR = {'丙酣酸': '丙酮酸', '膜岛素': '胰岛素', '剌激': '刺激'}


def r1(c):
    a = txt(c['answer']).strip()
    if len(a) < 50: return None
    lines = a.split('\n'); last = lines[-1].strip()
    if len(last) > 18 or re.search(r'[。；，、：:）)】]$', last) or not HEAD.match(last): return None
    core = HEAD.sub('', last)
    if '，' in core: return None
    m = HEAD.match(last); prev = lines[-2].strip() if len(lines) > 1 else ''
    mp = HEAD.match(prev)
    if m and mp and int(mp.group(1)) == int(m.group(1)) - 1: return None
    key = SUB2KEY.get(c['subject'])
    if not key: return None
    L = norm(core); P = ALLPG.get(key, ''); i = P.find(L)
    if i < 0: return None
    after = P[i+len(L):i+len(L)+60]
    if SEC.match(after) or len(after) < 25: return None
    return {'id': c['id'], 'q': c['question'], 'tail': last, 'next': after[:36]}


def r2(c, idx):
    a = norm(txt(c['answer']))
    if not (4 < len(a) <= 50): return None
    own = [i for i in idx.get(a, []) if i != c['id']]
    return {'id': c['id'], 'q': c['question'], 'ans': a[:36], 'parent': own[:3]} if own else None


def build_index():
    idx = {}
    for c in cards:
        for ln in txt(c['answer']).split('\n'):
            n = norm(ln)
            if 6 <= len(n) <= 45: idx.setdefault(n, []).append(c['id'])
    return idx


def run():
    idx = build_index()
    rep = {'R1_末尾挂标题': [], 'R2_分点碎片': [], 'R3_题名万能词': [], 'R4_同题重复': [], 'R5_OCR错字': []}
    for c in cards:
        for name, fn in (('R1_末尾挂标题', r1), ('R2_分点碎片', lambda x: r2(x, idx))):
            hit = fn(c)
            if hit: rep[name].append(hit)
        q = (c['question'] or '').strip()
        if q in BAN: rep['R3_题名万能词'].append({'id': c['id'], 'q': q})
        for bad, good in OCR.items():
            if bad in txt(c['answer']) or bad in q:
                rep['R5_OCR错字'].append({'id': c['id'], 'q': q, 'bad': bad, 'should': good})
    byq = {}
    for c in cards: byq.setdefault((c['subject'], norm(c['question'])), []).append(c)
    for k, v in byq.items():
        if len(v) > 1:
            rep['R4_同题重复'].append({'ids': [x['id'] for x in v], 'q': k[1], 'same_answer': len({norm(txt(x['answer'])) for x in v}) == 1})
    json.dump(rep, open(os.path.join(BASE, 'qa', 'report.json'), 'w'), ensure_ascii=False, indent=1)
    lines = ['# 题库体检报告', '', f'卡片总数：{len(cards)}', '']
    for k, v in rep.items():
        lines.append(f'## {k} —— {len(v)} 条')
        for x in v[:20]:
            lines.append('- `' + str(x.get('id') or x.get('ids')) + '` ' + x.get('q', '')[:26] + ' :: ' + str(x.get('tail') or x.get('ans') or x.get('parent') or x.get('bad') or x.get('same_answer')))
        lines.append('')
    open(os.path.join(BASE, 'qa', 'report.md'), 'w').write('\n'.join(lines))
    print('\n'.join(f'{k:12s}{len(v)}' for k, v in rep.items()))


def similar(cid):
    idx = build_index()
    c = next((x for x in cards if x['id'] == cid), None)
    if not c: print('no such card'); return
    print('目标卡：', cid, c['question'])
    print('\n--- 同科目里答案尾行是标题的 ---')
    for x in cards:
        if x['subject'] == c['subject'] and x['id'] != cid:
            h = r1(x)
            if h: print(' ', h['id'], h['q'][:24], '|', h['tail'])
    print('\n--- 同科目里答案是该卡某个分点的（碎片） ---')
    a = txt(c['answer'])
    for x in cards:
        if x['subject'] == c['subject'] and x['id'] != cid and norm(txt(x['answer'])) in norm(a):
            print(' ', x['id'], x['q'][:24])


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--similar': similar(sys.argv[2])
    else: run()
