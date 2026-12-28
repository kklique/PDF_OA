import json,random,collections,re
N="/tmp/claude-0/s/191095525325/scratchpad/r100n/"
P={**json.load(open(N+"pool2502.json")),**json.load(open(N+"pool2503.json"))}
OLD2="0199 0282 0470 0477 0562 0836 0840 0918 0950 0999 1148 1245 1253 1263 1366 2245 3081 3294 3410 3537 3697 3735 4026 4121 4402 4599 4720 4733 4754 5091 5094 5318 5390 5629 5677 5712 5814 5875 5991 6221 6248 6390 6402 6501 6844 6910 7042 7286 7985 8206".split()
OLD3="0093 0142 0466 0476 0573 0666 0743 0844 1171 1195 1277 1331 1372 1391 1446 2105 2156 2881 3003 3060 3332 3599 3915 4031 4276 4280 4422 4427 4721 4842 4888 5559 5599 5619 5659 5678 5765 5858 6002 6050 6264 6350 7046 7272 7372 7550 7654 8155 8376 8412".split()
used={"N2502-"+x for x in OLD2}|{"N2503-"+x for x in OLD3}; assert len(used)==100, len(used); print("앞 시험 중 모집단에 없는 것",sorted(used-set(P)))
print("모집단",collections.Counter(v[0] for v in P.values()))
random.seed(20261228); st={}
for k,n in (("enable",26),("support",20),("both",14),("clear",20),("none",20)):
    for i in random.sample(sorted(i for i,v in P.items() if v[0]==k and i not in used and v[1]<=400_000),n): st[i]=k
json.dump(st,open(N+"strata.json","w"),indent=0)
for m in("2502","2503"): json.dump(sorted(i for i in st if i[1:5]==m),open(N+f"ids{m}.json","w"))
print(len(st),not set(st)&used)
