
"""Core of ARA 1566 Image Rights Checker (educational checklist, not legal advice)."""
SOURCES={"own","stock","web","client"}
LICENSES={"owned","cc0","cc-by","cc-by-sa","editorial","unknown","all-rights-reserved"}
class Erro(ValueError):
    pass
def _bool(o,name,default=False):
    v=o.get(name,default)
    if not isinstance(v,bool): raise Erro(f"{name} must be a boolean")
    return v
def validate(raw,index=0):
    if not isinstance(raw,dict): raise Erro(f"image {index} must be an object")
    title=raw.get("title")
    if not isinstance(title,str) or not title.strip(): raise Erro("title must be a non-empty string")
    source=raw.get("source","own"); lic=raw.get("license","unknown")
    if source not in SOURCES: raise Erro("source must be own|stock|web|client")
    if lic not in LICENSES: raise Erro("license must be owned|cc0|cc-by|cc-by-sa|editorial|unknown|all-rights-reserved")
    return {"id":str(raw.get("id") or f"I{index+1}"),"title":title.strip(),"source":source,"license":lic,
      "commercial":_bool(raw,"commercial"),"people":_bool(raw,"people"),
      "modelRelease":_bool(raw,"modelRelease"),"property":_bool(raw,"property"),
      "propertyRelease":_bool(raw,"propertyRelease"),"attributionGiven":_bool(raw,"attributionGiven"),
      "modified":_bool(raw,"modified"),"territoryRestricted":_bool(raw,"territoryRestricted")}
def check_one(img):
    risk=0; flags=[]; hard=False
    lic=img["license"]
    if lic=="unknown": risk+=35; flags.append("unknown_license")
    if lic=="all-rights-reserved" and img["source"]!="own":
        risk+=45; flags.append("all_rights_reserved"); hard=True
    if lic=="editorial" and img["commercial"]:
        risk+=40; flags.append("editorial_commercial"); hard=True
    if lic in ("cc-by","cc-by-sa") and not img["attributionGiven"]:
        risk+=20; flags.append("missing_attribution")
    if lic=="cc-by-sa": risk+=15; flags.append("share_alike")
    if img["people"] and not img["modelRelease"]:
        risk+=25+(10 if img["commercial"] else 0); flags.append("missing_model_release")
    if img["property"] and not img["propertyRelease"]:
        risk+=15; flags.append("missing_property_release")
    if img["source"]=="web": risk+=15; flags.append("web_source")
    if img["territoryRestricted"]: risk+=10; flags.append("territory_restricted")
    if img["modified"] and lic in ("editorial","all-rights-reserved","unknown"): risk+=5
    score=max(0,min(100,100-risk))
    status="blocked" if hard or score<60 else "review" if score<90 else "clear"
    return {"id":img["id"],"name":img["title"],"score":score,"status":status,"flags":flags,
      "metrics":{"source":img["source"],"license":lic,"commercial":img["commercial"],"risk":risk}}
def check(data):
    images=data.get("images") if isinstance(data,dict) else data
    if not isinstance(images,list) or not images:
        raise Erro('expected {"images":[...]} with at least one image')
    items=[check_one(validate(raw,i)) for i,raw in enumerate(images)]
    items.sort(key=lambda x:(x["score"],x["id"]))
    recs=[]
    def add(r):
        if r not in recs: recs.append(r)
    for it in items:
        for f in it["flags"]:
            if f in ("unknown_license","all_rights_reserved","web_source"): add("find_license")
            if f in ("missing_model_release","missing_property_release"): add("get_release")
            if f=="missing_attribution": add("add_attribution")
            if f=="share_alike": add("respect_share_alike")
    add("keep_records"); add("seek_counsel")
    best=max(items,key=lambda x:x["score"])
    return {"items":items,"summary":{"count":len(items),
      "averageScore":round(sum(i["score"] for i in items)/len(items),2),
      "flagged":sum(1 for i in items if i["status"]!="clear"),
      "top":best["name"],"recommendations":recs}}
DEMO_IMAGES=[
 {"id":"I1","title":"Studio product shot (fictional)","source":"own","license":"owned","commercial":True,"people":False,"attributionGiven":True},
 {"id":"I2","title":"CC-BY mountain photo (fictional)","source":"stock","license":"cc-by","commercial":True,"people":False,"attributionGiven":True},
 {"id":"I3","title":"Web portrait, campaign (fictional)","source":"web","license":"unknown","commercial":True,"people":True,"modelRelease":False,"attributionGiven":False},
 {"id":"I4","title":"Editorial press photo in ad (fictional)","source":"stock","license":"editorial","commercial":True,"people":True,"modelRelease":True,"attributionGiven":True},
 {"id":"I5","title":"CC0 texture (fictional)","source":"stock","license":"cc0","commercial":True,"people":False},
 {"id":"I6","title":"Client venue photo (fictional)","source":"client","license":"owned","commercial":True,"people":False,"property":True,"propertyRelease":False},
 {"id":"I7","title":"CC-BY-SA illustration, no credit yet (fictional)","source":"stock","license":"cc-by-sa","commercial":False,"people":False,"attributionGiven":False,"modified":True},
]
def demo():
    return check({"images":DEMO_IMAGES})
def chart_svg():
    data=demo(); items=data["items"]
    h=90+len(items)*52; rows=[]
    for i,it in enumerate(items):
        y=76+i*52; bw=round(520*it["score"]/100)
        name=it["name"][:34].replace("&","&amp;").replace("<","&lt;")
        rows.append(f'<text x="36" y="{y+20}" fill="#e6edf5" font-size="16">{name}</text>'
          f'<rect x="330" y="{y}" width="520" height="24" rx="12" fill="#232b3a"/>'
          f'<rect x="330" y="{y}" width="{bw}" height="24" rx="12" fill="#f9a8d4"/>'
          f'<text x="862" y="{y+19}" fill="#f9a8d4" font-size="16" font-weight="bold">{it["score"]}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 %d" role="img" aria-label="ARA 1566 demo scores">'
      '<rect width="920" height="%d" rx="24" fill="#0b0f17"/>'
      '<text x="36" y="44" fill="#f2f5f9" font-size="26" font-weight="bold">ARA 1566 · Image Rights Checker — demo scores</text>'
      '%s</svg>\n')%(h,h,"".join(rows))
