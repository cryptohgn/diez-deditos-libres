import json,re,glob,sys,collections
M={"61203611977":"21","72115061065":"23","72115093833":"22","72115126601":"26","72115159369":"25","72115192137":"28","72115224905":"27","72115257673":"29","72115290441":"30","72115323209":"31","72115355977":"24","72781594953":"34","72781627721":"33","72781660489":"32","84417904969":"40","84417937737":"41","84417970505":"42","84418003273":"43","84418036041":"44","84418068809":"45","89793167689":"35","89793200457":"36","89793233225":"37","89793265993":"38","89793298761":"39","121764020553":"46","214063382857":"20","348688646473":"19"}
prods=[]
for f in sys.argv[1:]:
    raw=json.load(open(f))
    t=raw[1]["text"]
    t=t[t.index("{"):t.rindex("}")+1]
    prods+=json.loads(t)["data"]["products"]["nodes"]
SIZE=re.compile(r'^(1[6-9]|[2-4]\d)$')
rows=[];stats=collections.Counter()
for p in prods:
    meta=set(M.get(g.split("/")[-1],"?") for g in json.loads(p["s"]["value"])) if p["s"] else set()
    sizes={};nonnum=set()
    for v in p["variants"]["nodes"]:
        parts=[x.strip() for x in v["title"].split("/")]
        num=[x for x in parts if SIZE.match(x)]
        if num:
            s=num[0]; sizes[s]=sizes.get(s,False) or v["availableForSale"]
        else:
            nonnum.add(v["title"])
    if not sizes:
        stats["sin_talla_numerica"]+=1; continue
    stats["con_talla"]+=1
    real=set(sizes); stock={s for s,a in sizes.items() if a}
    falta=real-meta; sobra=meta-real
    if not meta: stats["sin_metacampo"]+=1
    elif falta or sobra: stats["metacampo_distinto"]+=1
    else: stats["ok"]+=1
    rows.append(dict(h=p["handle"],meta=sorted(meta),real=sorted(real),stock=sorted(stock),falta=sorted(falta),sobra=sorted(sobra),nonnum=sorted(nonnum)))
print(len(prods),"productos activos publicados");print(dict(stats))
json.dump(rows,open("/home/claude/analisis/tallas.json","w"),ensure_ascii=False,indent=0)
# perdidos en stock: tallas en stock que el filtro no encuentra
lost=sum(len(set(r["stock"])-set(r["meta"])) for r in rows)
print("combinaciones producto-talla EN STOCK invisibles al filtro:",lost)
prods_lost=[r for r in rows if set(r["stock"])-set(r["meta"])]
print("productos con alguna talla en stock invisible:",len(prods_lost))
ghost=[r for r in rows if r["sobra"]]
print("productos con tallas en el metacampo que no existen:",len(ghost))
for r in ghost[:15]: print("  ",r["h"],"meta sobra",r["sobra"],"real",r["real"])
print("--- talla 36 ---")
for r in rows:
    if "36" in r["meta"] or "36" in r["real"]:
        print(f'{r["h"][:60]:60} meta36={"36" in r["meta"]} real36={"36" in r["real"]} stock36={"36" in r["stock"]}')
