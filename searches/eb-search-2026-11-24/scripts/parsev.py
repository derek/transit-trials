import sys,re
for f in sys.argv[1:]:
    txt=open(f).read().split('\n#RESOURCE')
    print('=====',f)
    for res in txt:
        title=re.search(r'#Title: (.*)',res); 
        for tb in res.split('\n#Table')[1:]:
            name=tb.split('\n')[0]; ttl=re.search(r'#Title: (.*)',tb)
            lines=[l for l in tb.split('\n') if l and not l.startswith('#')]
            data=[l for l in lines[3:] if not l.startswith('-')] if len(lines)>3 else []
            if data and re.search(r'var|eclips|binar|period|flare|TCE|RV|ellips|OBAF|Ten Thousand|rotation|vari_|nss|spurious|Exominer',(title.group(1) if title else '')+(ttl.group(1) if ttl else '')+name,re.I):
                print(name.strip()[:40],'|',(ttl.group(1) if ttl else '')[:90],'| rows',len(data))
                print('   hdr:',lines[0][:250]); print('   row:',data[0][:250])
