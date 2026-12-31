import json, urllib.request, urllib.parse, collections, statistics as st
def g(u,ua=None):
    r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":ua or "poe2-preise-test/1.0"}),timeout=60); b=r.read()
    if ua is None or "scout" in u: print(u,r.status,len(b),{k:v for k,v in r.headers.items() if 'rate' in k.lower() or 'cache' in k.lower()})
    return json.loads(b)
L="Conquerors of Wraeclast"; A="https://api.poe2scout.com"; P="https://raw.githubusercontent.com/Knoblon/poe2-preise/preise/preis-ConquerorsofWraeclast-%s.json"
ls=g(A+"/poe2/Leagues"); l=[x for x in ls if x["Value"]==L]; print([x["Value"] for x in ls]); print(l)
d=g(A+"/poe2/Leagues/"+urllib.parse.quote(L)+"/Items")
print(len(d),collections.Counter(x["CategoryApiId"] for x in d)); print(d[0],d[-1])
u={}; c={}
for x in d:
    if not x["CurrentPrice"]: continue
    if x["Name"]: u.setdefault((x["Name"],x["Type"]),[]).append(x["CurrentPrice"])
    else: c[x["Text"]]=x["CurrentPrice"]
print("ohne Preis",sum(not x["CurrentPrice"] for x in d)); div=c.get("Divine Orb"); print("div",div,"ex",c.get("Exalted Orb"),"chaos",c.get("Chaos Orb"))
div=div or 1
def rep(n,q):
    q.sort(); k=len(q); print(n,k,[round(q[int(k*p)][0],2) for p in(.05,.1,.25,.5,.75,.9,.95)],"<x2:",sum(.5<=a[0]<=2 for a in q),"<x3:",sum(1/3<=a[0]<=3 for a in q)); print(q[:4],q[-4:])
U="UniqueWeapons UniqueArmours UniqueAccessories UniqueFlasks UniqueCharms UniqueJewels UniqueSanctumRelics UniqueTablets".split()
q=[];q1=[];fehlt=0
for t in U:
    for z in g(P%t,"x")["lines"]:
        s=u.get((z["name"],z.get("baseType")))
        if not s: fehlt+=1; continue
        a=(min(s)/div/z["primaryValue"],z["name"],z["primaryValue"],z["listingCount"]); q.append(a)
        if z["primaryValue"]>=.1: q1.append(a)
print("Uniques fehlen bei Scout",fehlt); rep("uniq",q); rep("uniq ab 0.1 div",q1)
q=[];fehlt=0
for t in "Currency Fragments Abyss UncutGems LineageSupportGems Essences SoulCores Idols Runes Ritual Expedition Delirium Breach Verisium Forgemarks".split():
    j=g(P%t,"x"); n={i["id"]:i["name"] for i in j["items"]}
    for z in j["lines"]:
        s=c.get(n.get(z["id"]))
        if not s: fehlt+=1; continue
        q.append((s/div/z["primaryValue"],n[z["id"]],z["primaryValue"]))
print("Stapel fehlen",fehlt); rep("stapel",q)
