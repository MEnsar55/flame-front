"""Download public Zenodo PSI PLIF archive using documented byte-range requests.
Limited parallelism, exact response ranges and published MD5 verification.
"""
import concurrent.futures, hashlib, json, os, pathlib, re, subprocess, time, threading
BASE=pathlib.Path(__file__).resolve().parent
URL=os.environ.get("PSI_PLIF_URL","https://zenodo.org/api/records/19232160/files/EXP_1_35_Plif.zip/content")
SIZE=3703067811
MD5="cc575dd110b4e8c7688504ee5c5bff03"
UA="OpenAI Dot research assistant/1.0 (+https://openai.com)"
PART=BASE/'EXP_1_35_Plif.zip.part'
FINAL=BASE/'EXP_1_35_Plif.zip'
STATE=BASE/'plif_ranges.json'
CHUNK=64*1024*1024
WORKERS=8
def digest(path):
 m=hashlib.md5()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):m.update(b)
 return m.hexdigest()
if FINAL.exists():
 if FINAL.stat().st_size==SIZE and digest(FINAL)==MD5:
  print("Already verified",flush=True);raise SystemExit(0)
 raise RuntimeError("Final file exists but verification failed")
if STATE.exists(): state=json.loads(STATE.read_text())
else:
 prefix=PART.stat().st_size if PART.exists() else 0
 if prefix>SIZE:raise ValueError("partial file too large")
 state={"prefix":prefix,"done":[]}
 STATE.write_text(json.dumps(state))
prefix=state['prefix']
ranges=[(lo,min(lo+CHUNK-1,SIZE-1)) for lo in range(prefix,SIZE,CHUNK)]
lock=threading.Lock()
fd=os.open(PART,os.O_RDWR|os.O_CREAT,0o600)
os.ftruncate(fd,SIZE)
def download(bounds):
 lo,hi=bounds
 if lo in state['done']:return
 header=BASE/f'.range_{lo}.header'
 for attempt in range(4):
  n=0
  try:
   p=subprocess.Popen(['curl','--fail','--silent','--show-error','--location','--max-time','360','-A',UA,'--range',f'{lo}-{hi}','-D',str(header),URL],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
   while True:
    b=p.stdout.read(1<<20)
    if not b:break
    if n+len(b)>hi-lo+1:
     p.kill();p.wait();raise ValueError("range server exceeded range")
    if os.pwrite(fd,b,lo+n)!=len(b):raise OSError("short write")
    n+=len(b)
   err=p.stderr.read().decode(errors='replace'); rc=p.wait()
   h=header.read_text(errors='replace')
   if rc or n!=hi-lo+1 or not re.search(r'content-range:\s*bytes\s+'+f'{lo}-{hi}/{SIZE}'+r'\s*$',h,re.I|re.M):
    raise RuntimeError(f"range {lo}-{hi} rc {rc} {n} bytes {err[:200]}")
   with lock:
    state['done'].append(lo)
    tmp=STATE.with_suffix('.tmp');tmp.write_text(json.dumps(state));tmp.replace(STATE)
    done=prefix+sum(b-a+1 for a,b in ranges if a in state['done'])
    print(f"{done}/{SIZE} bytes verified by exact range ({100*done/SIZE:.1f}%)",flush=True)
   header.unlink(missing_ok=True)
   return
  except Exception as e:
   print(f"retry range {lo}-{hi}: {e}",flush=True); time.sleep(8*(attempt+1))
 raise RuntimeError(f"Could not fetch range {lo}-{hi}")
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
  list(pool.map(download,ranges))
 os.fsync(fd)
finally: os.close(fd)
actual=digest(PART)
if actual!=MD5: raise RuntimeError(f"MD5 differs {actual}")
PART.replace(FINAL)
print("VERIFIED",SIZE,actual,flush=True)
