import json,random,re,subprocess,time,collections,sys,xml.etree.ElementTree as ET
M="/tmp/claude-0/s/191095525325/scratchpad/ht100/"; B="https://data.epo.org/publication-server/rest/v1.2"
def get(u,f):
    r=subprocess.run(["curl","-sS","-m","60","-o",f,"-w","%{http_code}",u],capture_output=True,text=True); return r.stdout
dates=sorted(set(re.findall(r"(2020[01]\d[0-3]\d)",open(M+"dates.html").read())))
pool=[]
rng=random.Random(20261230)
for d in rng.sample(dates,6):
    get(f"{B}/publication-dates/{d}/patents",M+f"dl/list{d}.html"); pool+=sorted(set(re.findall(r"EP\d+NWA1",open(M+f"dl/list{d}.html").read())))
rng.shuffle(pool); print("후보",len(pool))
def field(ipc):
    s=ipc.replace(" ","")
    if re.match(r"A61|A01N|A01H|A23|C12|C07K|C07H|C07D",s): return "bio"
    if re.match(r"C|B01J|B01D|B32B|H01M",s): return "chem"
    if s[:1] in "GH": return "elec_sw_ai"
    return "mech"
quota={"elec_sw_ai":13,"mech":12,"chem":13,"bio":12}; got=collections.Counter(); out=[]; n=0
txt=lambda e:re.sub(r"\s+"," ","".join(e.itertext())).strip()
for p in pool:
    if len(out)>=50 or n>=260: break
    n+=1; f=M+f"dl/{p}.xml"
    if get(f"{B}/patents/{p}/document.xml",f)!="200": continue
    time.sleep(0.3)
    try: root=ET.parse(f).getroot()
    except Exception: continue
    if root.get("lang")!="en": continue
    desc=root.find("description"); claims=[c for c in root.findall("claims") if c.get("lang")=="en"]; ab=root.find("abstract")
    ipcs=[txt(x) for x in root.iter() if x.tag=="classification-ipcr"]
    if desc is None or not claims or ab is None or not ipcs: continue
    fl=field(ipcs[0])
    if got[fl]>=quota[fl]: continue
    paras=[]; 
    for el in desc.iter():
        if el.tag in("heading","p"):
            t=txt(el)
            if t: paras.append(("H " if el.tag=="heading" else "")+t)
    cl=[txt(c) for c in claims[0].findall("claim")]
    total=sum(map(len,paras))
    if total<9000 or not cl: continue
    keep=[];L=0
    for t in paras:
        if L>=14000: break
        keep.append(t); L+=len(t)
    title=[txt(x) for x in root.iter("B542")]
    title=next((txt(x) for x in root.iter("B540") ),"")
    b540=next(root.iter("B540"),None); kids=list(b540) if b540 is not None else []
    for i,k in enumerate(kids):
        if k.tag=="B541" and txt(k)=="en": title=txt(kids[i+1])
    got[fl]+=1
    out.append({"id":f"E{len(out)+1:03d}","pub":p,"field":fl,"ipc":ipcs[0][:4]+" "+ipcs[0][4:].split()[0] if ipcs[0] else "","title":title,"abstract":txt(ab),"claims":cl[:15],"paras":keep,"chars":L})
json.dump(out,open(M+"src/docs.json","w"),ensure_ascii=False)
print("받음",len(out),dict(got),"내려받기",n,"설명 글자 중앙",sorted(x["chars"] for x in out)[len(out)//2],"ipc예",[x["ipc"] for x in out[:3]],out[0]["title"])
