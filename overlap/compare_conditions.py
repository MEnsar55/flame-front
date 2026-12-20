"""Compare official PSI condition CSV with Strässle 2024 supplementary Table I."""
import csv
from decimal import Decimal
from pathlib import Path
import sys
D=Decimal
# H2 volume percent, pressure bar, equivalence ratio, preheat Celsius, bulk velocity m/s.
T={"FL138":("60","2.5",".5","350","40"),
   "FL139":("70","2.49",".5","350","40"),
   "FL144":("80","5",".5","350","40"),
   "FL146":("60","7.5",".5","350","40"),
   "FL174":("90","2.5",".5","250","40"),
   "FL218":("100","1",".5","300","40")}
cols=("h2_pct","p_bar","phi","preheat_c","vel_mps")
exact=0
with Path(sys.argv[1]).open(encoding="utf-8",errors="replace",newline="") as src, Path(sys.argv[2]).open("w",newline="") as out:
    rd=csv.reader(src,delimiter=";"); next(rd)
    wr=csv.writer(out)
    wr.writerow(("fl","exp",*(c+"_fl" for c in cols),*(c+"_exp" for c in cols),"mismatches","exact_conditions"))
    for row in rd:
        if not row or not row[0].strip(): continue
        obs=tuple(D(row[i].replace(",",".")) for i in (6,2,5,3,4))
        for fl,source in T.items():
            ref=tuple(map(D,source));diff=tuple(c for c,a,b in zip(cols,ref,obs) if a!=b)
            exact+=not diff
            wr.writerow((fl,row[0],*ref,*obs," ".join(diff),not diff))
print(f"Exact condition matches: {exact}; image identity not established.")
