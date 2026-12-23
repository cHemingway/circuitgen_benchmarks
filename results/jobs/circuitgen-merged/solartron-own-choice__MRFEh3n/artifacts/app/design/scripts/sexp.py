"""Tiny s-expression reader/writer used by the schematic generator."""
import re
TOK=re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+')
class Q(str): pass            # quoted string
def parse(t):
    st=[[]]
    for m in TOK.finditer(t):
        s=m.group()
        if s=='(': st.append([])
        elif s==')': l=st.pop(); st[-1].append(l)
        elif s[0]=='"': st[-1].append(Q(s[1:-1].replace('\\"','"').replace('\\\\','\\')))
        else: st[-1].append(s)
    return st[0][0]
def dump(x,ind=0):
    if isinstance(x,Q): return '"'+x.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
    if not isinstance(x,list): return str(x)
    if not any(isinstance(i,list) for i in x): return '('+' '.join(dump(i) for i in x)+')'
    out='('+dump(x[0])
    for i in x[1:]:
        out+=('\n'+'\t'*(ind+1)+dump(i,ind+1)) if isinstance(i,list) else ' '+dump(i)
    return out+'\n'+'\t'*ind+')'
