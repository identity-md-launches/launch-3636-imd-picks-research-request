import json,math,datetime as dt,collections
# Stage 3 model. Usage: python3 -I model.py DIR (ESPN y_<league>_<year>.json and m_<eventId>.json/.t); writes DIR/../ev.json
import sys,os
os.chdir(sys.argv[1])
NOW=dt.datetime(2026,12,4,21,0)
def load(l):
    out={}
    for y in(2025,2026):
        for e in json.load(open(f'y_{l}_{y}.json'))['events']:
            st=e['status']['type']
            if not st['completed']: continue
            c=e['competitions'][0]['competitors']
            h=[x for x in c if x['homeAway']=='home'][0];a=[x for x in c if x['homeAway']=='away'][0]
            d=dt.datetime.strptime(e['date'],'%Y-%m-%dT%H:%MZ')
            out[e['id']]=(d,h['team']['id'],a['team']['id'],int(h['score']),int(a['score']),h['team']['displayName'],a['team']['displayName'])
    return sorted(out.values())
res={}
for country,ls in (('eng',('eng.1','eng.2')),('esp',('esp.1','esp.2'))):
    M=[(l,)+m for l in ls for m in load(l)]
    top=set();[top.update((m[2],m[3])) for m in M if m[0].endswith('.1') and m[1]>dt.datetime(2026,7,1)]
    teams=sorted({t for m in M for t in (m[2],m[3])})
    prior={t:(0.0 if t in top else -0.25) for t in teams}
    att=dict(prior);de=dict(prior);mu={l:0.2 for l in ls};ha={l:0.25 for l in ls}
    W=[0.5**((NOW-m[1]).days/240) for m in M]
    for it in range(700):
        ga=collections.defaultdict(float);gd=collections.defaultdict(float);gm=collections.defaultdict(float);gh=collections.defaultdict(float)
        na=collections.defaultdict(float);nd=collections.defaultdict(float);nm=collections.defaultdict(float);nh=collections.defaultdict(float)
        for m,w in zip(M,W):
            l,_,i,j,x,y,_,_=m
            lh=math.exp(mu[l]+ha[l]+att[i]-de[j]);la=math.exp(mu[l]+att[j]-de[i])
            ga[i]+=w*(x-lh);na[i]+=w*lh;gd[j]-=w*(x-lh);nd[j]+=w*lh
            ga[j]+=w*(y-la);na[j]+=w*la;gd[i]-=w*(y-la);nd[i]+=w*la
            gm[l]+=w*(x-lh+y-la);nm[l]+=w*(lh+la);gh[l]+=w*(x-lh);nh[l]+=w*lh
        K=6.0
        for t in teams:
            att[t]+=0.5*(ga[t]-K*(att[t]-prior[t]))/(na[t]+K)
            de[t]+=0.5*(gd[t]-K*(de[t]-prior[t]))/(nd[t]+K)
        for l in ls:
            mu[l]+=0.3*gm[l]/nm[l];ha[l]+=0.3*(gh[l]/nh[l]-gm[l]/nm[l])
    res[country]=(att,de,mu,ha,M)

def grid(lh,la,rho=-0.06):
    P={}
    for x in range(12):
        for y in range(12):
            p=math.exp(-lh-la)*lh**x*la**y/math.factorial(x)/math.factorial(y)
            if x==0 and y==0:p*=1-lh*la*rho
            elif x==0 and y==1:p*=1+lh*rho
            elif x==1 and y==0:p*=1+la*rho
            elif x==1 and y==1:p*=1-rho
            P[x,y]=p
    s=sum(P.values());return {k:v/s for k,v in P.items()}
S=lambda G,f:sum(v for (x,y),v in G.items() if f(x,y))
def dec(a):
    a=float(a);return 1+(a/100 if a>0 else 100/-a)
ids=['878747','878748','879209','879210','879211','879212','879213','879214','879215','879216','882777','882779','882780','882783']
out=[]
for n,i in enumerate(ids,1):
    f=f'm_401{i}.json';d=json.load(open(f));h=d['header']['competitions'][0]
    cs={c['homeAway']:c['team'] for c in h['competitors']}
    country='eng' if n<=10 else 'esp';att,de,mu,ha,M=res[country];l=country+'.1'
    H,A=cs['home']['id'],cs['away']['id']
    mh=math.exp(mu[l]+ha[l]+att[H]-de[A]);ma=math.exp(mu[l]+att[A]-de[H])
    p=d['pickcenter'][0]
    def od(k,s,t='close'):
        x=p[k][s][t];return x.get('line'),round(dec(x['odds']),3),x['odds']
    ml={s:od('moneyline',s) for s in('home','draw','away')}
    mlo={s:od('moneyline',s,'open') for s in('home','draw','away')}
    tot={s:od('total',s) for s in('over','under')};toto={s:od('total',s,'open') for s in('over','under')}
    sp={s:od('pointSpread',s) for s in('home','away')};spo={s:od('pointSpread',s,'open') for s in('home','away')}
    q=[1/ml[s][1] for s in('home','draw','away')];q=[v/sum(q) for v in q]
    tl=float(tot['over'][0][1:]);o=1/tot['over'][1];u=1/tot['under'][1];qo=o/(o+u)
    best=None
    for a in range(30,421):
        for b in range(20,351,1) if False else []: pass
    def loss(lh,la):
        G=grid(lh,la)
        return (S(G,lambda x,y:x>y)-q[0])**2+(S(G,lambda x,y:x==y)-q[1])**2*0.5+(S(G,lambda x,y:x<y)-q[2])**2+(S(G,lambda x,y:x+y>tl)-qo)**2
    lh,la,step=1.5,1.2,0.4
    cur=loss(lh,la)
    while step>0.004:
        for dh,da in((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
            if lh+dh>0.05 and la+da>0.05:
                v=loss(lh+dh,la+da)
                if v<cur:cur,lh,la=v,lh+dh,la+da;break
        else: step/=2
    Gm=grid(lh,la);Gs=grid(mh,ma);W=0.75
    G={k:W*Gm[k]+(1-W)*Gs[k] for k in Gm}
    form={}
    for side,t in(('home',H),('away',A)):
        ms=[m for m in M if m[0]==l and t in(m[2],m[3]) and m[1]>dt.datetime(2026,8,1)]
        w=dr=lo=gf=gc=ov=bt=0;vw=[0,0,0,0]
        for m in ms:
            x,y=(m[4],m[5]) if m[2]==t else (m[5],m[4])
            gf+=x;gc+=y;w+=x>y;dr+=x==y;lo+=x<y;ov+=x+y>2;bt+=x>0 and y>0
        form[side]=dict(gp=len(ms),w=w,d=dr,l=lo,gf=gf,ga=gc,over25=ov,btts=bt)
    out.append(dict(n=n,eid='401'+i,league=l,start=h['date'],teams={s:{'id':cs[s]['id'],'name':cs[s]['displayName']} for s in cs},
      fetched=open(f[:-4]+'t').read().strip(),ml=ml,mlo=mlo,tot=tot,toto=toto,sp=sp,spo=spo,mk=[lh,la],md=[mh,ma],
      grids={k:[[g[x,y] for y in range(12)] for x in range(12)] for k,g in(('mkt',Gm),('mod',Gs),('mix',G))},form=form,q=q,qo=qo))
json.dump(out,open('../ev.json','w'))
for e in out:
    print(f"\n{e['n']} {e['teams']['home']['name']} v {e['teams']['away']['name']} mktxg {e['mk'][0]:.2f}-{e['mk'][1]:.2f} model {e['md'][0]:.2f}-{e['md'][1]:.2f}")
    g=lambda k:{(x,y):e['grids'][k][x][y] for x in range(12) for y in range(12)}
    tl=float(e['tot']['over'][0][1:]);hl=float(e['sp']['home'][0]);al=float(e['sp']['away'][0])
    items=[('H',lambda x,y:x>y,e['ml']['home'][1]),('D',lambda x,y:x==y,e['ml']['draw'][1]),('A',lambda x,y:x<y,e['ml']['away'][1]),
     (f'O{tl}',lambda x,y:x+y>tl,e['tot']['over'][1]),(f'U{tl}',lambda x,y:x+y<tl,e['tot']['under'][1]),
     (f'H{hl:+}',lambda x,y:x+hl>y,e['sp']['home'][1]),(f'A{al:+}',lambda x,y:y+al>x,e['sp']['away'][1]),
     ('BTTSy',lambda x,y:x>0 and y>0,None),('O2.5',lambda x,y:x+y>2,None)]
    for nm,f,pr in items:
        mk,md,mx=(S(g(k),f) for k in('mkt','mod','mix'))
        print(f"  {nm:6} mk {mk:.3f} md {md:.3f} mix {mx:.3f}"+(f" @{pr} EV {mx*pr-1:+.3f}" if pr else ''))
    print('  form',e['form'])
