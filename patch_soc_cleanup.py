# -*- coding: utf-8 -*-
import json, re
p='index.html'
s=open(p,encoding='utf-8').read()

# 1) SOC_CARDS 데이터 정리
key='var SOC_CARDS = '
i=s.find(key)+len(key)
depth=0
for k in range(i,len(s)):
    if s[k]=='[': depth+=1
    elif s[k]==']':
        depth-=1
        if depth==0:
            j=k+1; break
data=json.loads(s[i:j])

strip_re=re.compile(r'^\s*\d+\s*단계\s*·\s*')
for c in data:
    if isinstance(c.get('s'),str):
        c['s']=strip_re.sub('',c['s'])
    for b in c.get('b',[]):
        if b.get('v')=='socgrid':
            for x in b.get('a',[]):
                if len(x)>2 and isinstance(x[2],str):
                    x[2]=strip_re.sub('',x[2])
        if b.get('v')=='steps':
            if b.get('n','').startswith('마지막 단계는 OPTIONAL'):
                b.pop('n',None)
            for row in b.get('a',[]):
                if len(row)>3 and 'OPTIONAL' in row[3]:
                    row[3]=''
        if b.get('v')=='tx' and isinstance(b.get('t'),str) and 'OPTIONAL' in b['t']:
            t=b['t']
            t=t.replace('마지막 단계에는 OPTIONAL(강화하기·선택) 표시가 있습니다. 사우나·목욕·따뜻한 찜질 등으로 열과 수분을 더해 마무리할 수 있고, 이 단계에서는 캐리어 오일을 덧바르지 않는 것이 권장됩니다.',
                        '마지막 단계는 사우나·목욕·따뜻한 찜질 등으로 열과 수분을 더해 마무리하면 좋고, 이 단계에서는 캐리어 오일을 덧바르지 않아요.')
            b['t']=t
        if b.get('v')=='bl' and c['id']=='soc-symbols':
            b['a']=[x for x in b.get('a',[]) if not (len(x)>1 and '선택' in x[1])]

new=json.dumps(data,ensure_ascii=False,separators=(',',':'))
s=s[:i]+new+s[j:]

# 2) CSS: 두 자리 단계 숫자(10, 11) 세로 줄바꿈 방지
old_sn=".sstep .sn{flex:0 0 auto;width:19px;height:19px;margin-top:1px;border-radius:50%;background:#E3F0E8;color:#3C7155;font-size:11px;font-weight:800;display:flex;align-items:center;justify-content:center;font-variant-numeric:tabular-nums}"
new_sn=".sstep .sn{flex:0 0 auto;min-width:19px;height:19px;padding:0 4px;box-sizing:border-box;margin-top:1px;border-radius:999px;background:#E3F0E8;color:#3C7155;font-size:11px;font-weight:800;display:flex;align-items:center;justify-content:center;font-variant-numeric:tabular-nums;white-space:nowrap;word-break:keep-all;line-height:1}"
assert old_sn in s
s=s.replace(old_sn,new_sn,1)
old_b=".ssteps.big .sn{width:24px;height:24px;font-size:13px;background:#CFE6D8;color:#234F3B}"
new_b=".ssteps.big .sn{min-width:24px;height:24px;padding:0 5px;font-size:13px;background:#CFE6D8;color:#234F3B}"
assert old_b in s
s=s.replace(old_b,new_b,1)

# 3) 심포니 응용법을 열 때 '심포니 오브 셀즈' 목록 카드는 남겨 두고, 닫으면 목록으로 돌아가게
old_close="""  function closeOpenCards(){
    if (!log || !log.children) return;
    var rows = [];
    for (var i = 0; i < log.children.length; i++){
      var r = log.children[i];
      if (r && r.getAttribute && r.getAttribute('data-cardrow')) rows.push(r);
    }"""
new_close="""  function closeOpenCards(keepId){
    if (!log || !log.children) return;
    var rows = [];
    for (var i = 0; i < log.children.length; i++){
      var r = log.children[i];
      if (keepId && r && r.getAttribute && r.getAttribute('data-cardid') === keepId) continue;
      if (r && r.getAttribute && r.getAttribute('data-cardrow')) rows.push(r);
    }"""
assert old_close in s
s=s.replace(old_close,new_close,1)

old_card="""      if (follow.length) html += chipsHTML(follow);
      closeOpenCards();
      var row = addRow('bot', html);
      if (row && row.setAttribute) row.setAttribute('data-cardrow', '1');"""
new_card="""      if (follow.length) html += chipsHTML(follow);
      var isSocProto = (result.type !== 'oil' && e && typeof e.id === 'string' && e.id.indexOf('soc-') === 0 && e.id !== 'soc-index');
      closeOpenCards(isSocProto ? 'soc-index' : null);
      var row = addRow('bot', html);
      if (row && row.setAttribute){
        row.setAttribute('data-cardrow', '1');
        if (result.type !== 'oil' && e && e.id) row.setAttribute('data-cardid', e.id);
      }"""
assert old_card in s
s=s.replace(old_card,new_card,1)

open(p,'w',encoding='utf-8').write(s)
print('patched ok, len', len(s))
