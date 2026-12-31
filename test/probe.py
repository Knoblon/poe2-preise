import json, time, urllib.request, collections, re, os
UA="poe2-preise/1.0 (contact: https://github.com/Knoblon/poe2-preise)"
def g(u):
    t=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=40); b=r.read()
        print(u,r.status,len(b),round(time.time()-t,1),{k:v for k,v in r.headers.items() if re.search('rate|retry|cache|age|etag',k,re.I)}); return json.loads(b)
    except Exception as e: print(u,repr(e)[:200])
h=int(time.time())//3600*3600
base=g("https://repoe-fork.github.io/poe2/base_items.min.json") or g("https://repoe-fork.github.io/poe2/base_items.json") or {}
print("base",len(base),str(list(base.items())[:1])[:300])
ninja={}
for t in "Currency Fragments Abyss UncutGems LineageSupportGems Essences SoulCores Idols Runes Ritual Expedition Delirium Breach Verisium Forgemarks".split():
    d=json.loads(urllib.request.urlopen("https://raw.githubusercontent.com/Knoblon/poe2-preise/preise/preis-ConquerorsofWraeclast-%s.json"%t).read())
    for i in d["items"]: ninja[i["name"]]=i
bild={i["image"].split("/")[-1].split(".")[0]:n for n,i in ninja.items() if i.get("image")}
for a in (0,1,2,25,24*7,24*30):
    d=g("https://web.poecdn.com/api/currency-exchange/poe2/%d"%(h-a*3600)); time.sleep(3)
    if not d: continue
    m=d["markets"]; print(a,"next",d["next_change_id"]-h,len(m),collections.Counter(x["league"] for x in m).most_common(6))
    if a==2:
        m=[x for x in m if x["league"]=="Conquerors of Wraeclast"]
        for x in m[:3]: print(json.dumps(x))
        for x in m:
            if "CurrencyModValues" in x["market_id"] and "CurrencyAddModToRare" in x["market_id"]: print(json.dumps(x))
        ids={i for x in m for i in x["market_pair"]}
        un=[i for i in ids if base.get(i,{}).get("name") not in ninja]
        ub=[i for i in ids if i.split("/")[-1].lower() not in bild]
        print("ids",len(ids),"ohne base->ninja",len(un),"ohne bild",len(ub)); print([(i,base.get(i,{}).get("name")) for i in un][:40]); print(ub[:15])
        print("maerkte mit div/ex/chaos",sum(any(c in x["market_id"].split("|")[0]+"|"+x["market_id"] for c in ("CurrencyModValues","CurrencyAddModToRare","CurrencyRerollRare")) for x in m),len(m))
