import sys,runpy,io,contextlib,json,os
m=sys.argv[1]; root="/home/user/patent-aide"; f=f"{root}/eval/data/notices/notice-{m}-v1.rules.v223i.jsonl"
sys.argv=["ab.py","--set",f"notice-{m}-v1","--base",f,"--new",f]
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(root+"/eval/notice/ab.py")
o={}
for i,gs in g["grounds"].items():
    p=f"{root}/eval/data/texts/notice-{m}-v1/{i}.txt"
    if not os.path.exists(p): continue
    L={x["law"] for x in gs}; e,s,c="42-3-1" in L,"42-4-1" in L,"42-4-2" in L
    o[i]=["both" if e and s else "enable" if e else "support" if s else "clear" if c else "none",os.path.getsize(p)]
json.dump(o,open(f"/tmp/claude-0/s/191095525325/scratchpad/r100n/pool{m}.json","w"))
