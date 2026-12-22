#!/usr/bin/env python3
import os, json, time, urllib.request, urllib.error
OUT='/tmp/out5'; FILES=OUT+'/files'; os.makedirs(FILES, exist_ok=True)
LOG=open(OUT+'/out.txt','w')
def P(*a):
    s=' '.join(str(x) for x in a); print(s); LOG.write(s+'\n'); LOG.flush()
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
def fetch(method, url, headers=None, data=None, timeout=25):
    h={'User-Agent':UA,'Accept':'*/*'}
    if headers: h.update(headers)
    req=urllib.request.Request(url, method=method, headers=h, data=data)
    try:
        r=urllib.request.urlopen(req, timeout=timeout); body=r.read(); code=r.status; hd=r.headers
    except urllib.error.HTTPError as e:
        body=e.read(); code=e.code; hd=e.headers
    except Exception as e:
        return None, {}, b'', 'ERR '+repr(e)[:200]
    hs={}
    for k,v in hd.items(): hs.setdefault(k.lower(),[]).append(v)
    return code, hs, body, 'ok'
APP='https://app.infrastructure.finance'
ORIG={'Origin':APP}
W='4rXteUmbxiXvgLqP14eQwtqkLyVNXVCBHnXyLQ9vZkSh'
P('### DAWN PROBE7 START', time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
P('### A. /api/orders/status region gate + header bypass attempts')
base='/api/orders/status?sender='+W
hdrs=[('plain',{}),('origin',ORIG),('xff_us',{'X-Forwarded-For':'8.8.8.8'}),('xff_eu',{'X-Forwarded-For':'1.1.1.1'}),('xff_private',{'X-Forwarded-For':'127.0.0.1'}),('cfcountry_us',{'CF-IPCountry':'US'}),('cfcountry_de',{'CF-IPCountry':'DE'}),('vercel_us',{'X-Vercel-IP-Country':'US'}),('trueclient',{'True-Client-IP':'8.8.8.8'}),('xreal',{'X-Real-IP':'8.8.8.8'}),('alldiff',{'X-Forwarded-For':'8.8.8.8','CF-IPCountry':'US','X-Vercel-IP-Country':'US','True-Client-IP':'8.8.8.8','X-Real-IP':'8.8.8.8','Origin':APP}),('far_away',{'X-Forwarded-For':'203.0.113.9','CF-IPCountry':'SG','Origin':APP})]
for nm,h in hdrs:
    code,hs,bb,note=fetch('GET',APP+base,h)
    P('A %-12s -> %s %s' % (nm, code, bb[:200].decode('utf-8','replace').replace('\n',' ')))
P('### B. POST /api/quote')
bodies=[('empty',b'{}'),('mint',json.dumps({'mint':'dawn7ZUF7h7anFuEsDdAU1Y3HYwikwqNMAENZsQJdNL','amount':'1000000','direction':'deposit'}).encode()),('url',json.dumps({'url':'http://169.254.169.254/','amount':'1000000'}).encode()),('full',json.dumps({'wallet':W,'mint':'dawn7ZUF7h7anFuEsDdAU1Y3HYwikwqNMAENZsQJdNL','amount':1000000,'side':'buy','chain':'solana'}).encode())]
for nm,b in bodies:
    code,hs,bb,note=fetch('POST',APP+'/api/quote',dict(ORIG,**{'Content-Type':'application/json'}),b)
    P('B %-8s -> %s %s' % (nm, code, bb[:250].decode('utf-8','replace').replace('\n',' ')))
    if code==200: open(FILES+'/quote_%s.json'%nm,'w').write(bb.decode('utf-8','replace'))
P('### C. POST /api/loopscale/positions')
for nm,b in [('empty',b'{}'),('wallet',json.dumps({'wallet':W}).encode())]:
    code,hs,bb,note=fetch('POST',APP+'/api/loopscale/positions',dict(ORIG,**{'Content-Type':'application/json'}),b)
    P('C %-8s -> %s %s' % (nm, code, bb[:250].decode('utf-8','replace').replace('\n',' ')))
P('### D. RPC proxy origin edge cases (1 call each, rate-limit aware)')
body=b'{"jsonrpc":"2.0","id":1,"method":"getVersion","params":[]}'
for nm,h in [('empty_origin',{'Origin':''}),('x_origin',{'Origin':'x'}),('evil_no_acao',{'Origin':'https://evil.example'}),('only_referer_evil',{'Referer':'https://evil.example/x'}),('origin_ws',{'Origin':'https://app.infrastructure.finance '})]:
    hh=dict(h); hh['Content-Type']='application/json'
    code,hs,bb,note=fetch('POST',APP+'/api/rpc/solana/mainnet',hh,body)
    P('D %-18s -> %s acao=%s %s' % (nm, code, hs.get('access-control-allow-origin'), bb[:120].decode('utf-8','replace').replace('\n',' ')))
for nm,h in [('base_no_origin',{}),('base_origin',ORIG)]:
    hh=dict(h); hh['Content-Type']='application/json'
    code,hs,bb,note=fetch('POST',APP+'/api/rpc/base',hh,b'{"jsonrpc":"2.0","id":1,"method":"eth_chainId","params":[]}')
    P('D %-18s -> %s %s' % (nm, code, bb[:120].decode('utf-8','replace').replace('\n',' ')))
P('### E. misc app/api routes double-check')
for p in ['/api/orders/status?sender='+W,'/api/orders/status?sender=4rXteUmbxiXvgLqP14eQwtqkLyVNXVCBHnXyLQ9vZkSh&all=1','/api/indexer','/api/indexer/','/api/quote']:
    code,hs,bb,note=fetch('GET',APP+p,{'Origin':APP,'X-Forwarded-For':'8.8.8.8','CF-IPCountry':'US'})
    P('E %-70s -> %s %s' % (p[:70], code, bb[:150].decode('utf-8','replace').replace('\n',' ')))
P('### DAWN PROBE7 DONE')
LOG.close()
