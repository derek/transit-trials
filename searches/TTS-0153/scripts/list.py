import urllib.request, re, sys
pre=sys.argv[1]; keys=[]; tok=None
while True:
    u=f"https://gaia-dr4.eu-1.cdn77-storage.com/?list-type=2&prefix={pre}"+(f"&continuation-token={urllib.parse.quote(tok)}" if tok else "")
    x=urllib.request.urlopen(u,timeout=60).read().decode()
    ks=re.findall(r"<Key>([^<]+)</Key><LastModified>[^<]*</LastModified><ETag>[^<]*</ETag><Size>(\d+)",x) or [(k,'0') for k in re.findall(r"<Key>([^<]+)</Key>",x)]
    keys+=ks
    m=re.search(r"<NextContinuationToken>([^<]+)<",x)
    if not m: break
    tok=m.group(1)
for k,s in keys: print(k+"\t"+s)
