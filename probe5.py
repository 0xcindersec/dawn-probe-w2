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
P('### DAWN PROBE8 START', time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
addrs={'vault_4rX':'4rXteUmbxiXvgLqP14eQwtqkLyVNXVCBHnXyLQ9vZkSh','vault_EZ8':'EZ8sq2FNnmqQo254irAMGNp7c6B7DPuKh22SyXAwuXSn','mint_dawn':'dawn7ZUF7h7anFuEsDdAU1Y3HYwikwqNMAENZsQJdNL','addr_4X9':'4X9oEExyxYVzWzXWame931CCAF7XbgCbp9ZKg4ECW4Hi','addr_Am4':'Am4facCvkQkHjwSArPX8Jqxs1ss14XMoC8JkTV3BDG95','loopscale_prog':'1oopBoJG58DgkUVKkEzKgyG9dvRmpgeEm1AVjoHkF78'}
rpc_res={}
for nm,ad in addrs.items():
    body=json.dumps({'jsonrpc':'2.0','id':1,'method':'getAccountInfo','params':[ad,{'encoding':'base64','commitment':'confirmed'}]}).encode()
    code,hs,bb,note=fetch('POST',APP+'/api/rpc/solana/mainnet',dict(ORIG,**{'Content-Type':'application/json'}),body)
    P('A %-14s -> %s len=%d' % (nm, code, len(bb)))
    rpc_res[nm]={'addr':ad,'status':code,'body':bb.decode('utf-8','replace')}
    open(FILES+'/rpc-proxy-%s.json'%nm,'w').write(bb.decode('utf-8','replace'))
json.dump(rpc_res, open(FILES+'/rpc-proxy-all.json','w'))
P('### B. rate limit + XFF spoof test (getVersion loop)')
for i in range(12):
    code,hs,bb,note=fetch('POST',APP+'/api/rpc/solana/mainnet',dict(ORIG,**{'Content-Type':'application/json'}),b'{"jsonrpc":"2.0","id":1,"method":"getVersion","params":[]}')
    P('B %02d -> %s %s' % (i, code, bb[:80].decode('utf-8','replace').replace('\n',' ')))
    if code==429: break
for nm,h in [('xff1',{'X-Forwarded-For':'8.8.8.1'}),('xff2',{'X-Forwarded-For':'8.8.8.2'}),('cfip',{'CF-Connecting-IP':'8.8.8.3'}),('xreal',{'X-Real-IP':'8.8.8.4'}),('none',{})]:
    hh=dict(ORIG); hh.update(h); hh['Content-Type']='application/json'
    code,hs,bb,note=fetch('POST',APP+'/api/rpc/solana/mainnet',hh,b'{"jsonrpc":"2.0","id":1,"method":"getVersion","params":[]}')
    P('B %-6s -> %s %s' % (nm, code, bb[:100].decode('utf-8','replace').replace('\n',' ')))
P('### C. origin gate presence-only on other app api routes')
for nm,u,h in [('orders_evil_origin','/api/orders/status?sender=4rXteUmbxiXvgLqP14eQwtqkLyVNXVCBHnXyLQ9vZkSh',{'Origin':'https://evil.example'}),('orders_x_origin','/api/orders/status?sender=4rXteUmbxiXvgLqP14eQwtqkLyVNXVCBHnXyLQ9vZkSh',{'Origin':'x'}),('positions_evil','/api/loopscale/positions',{'Origin':'https://evil.example'})]:
    code,hs,bb,note=fetch('POST' if 'positions' in u else 'GET',APP+u,dict(h,**{'Content-Type':'application/json'}),b'{"wallet":"4rXteUmbxiXvgLqP14eQwtqkLyVNXVCBHnXyLQ9vZkSh"}' if 'positions' in u else None)
    P('C %-20s -> %s %s' % (nm, code, bb[:150].decode('utf-8','replace').replace('\n',' ')))
P('### DAWN PROBE8 DONE')
LOG.close()
