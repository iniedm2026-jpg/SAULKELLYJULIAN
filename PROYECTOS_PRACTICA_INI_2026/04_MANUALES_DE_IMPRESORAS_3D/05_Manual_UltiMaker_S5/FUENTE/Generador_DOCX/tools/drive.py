import sys, os, time
D = sys.argv[1]
code = sys.stdin.read()
wait = float(sys.argv[2]) if len(sys.argv) > 2 else 0
r = os.path.join(D, "result.txt")
if os.path.exists(r): os.remove(r)
with open(os.path.join(D, "cmd.tmp"), "w", encoding="utf-8") as f: f.write(code)
os.replace(os.path.join(D, "cmd.tmp"), os.path.join(D, "cmd.py"))
t0 = time.time()
while not os.path.exists(r):
    time.sleep(0.1)
    if time.time() - t0 > 120: print("TIMEOUT"); sys.exit(1)
print(open(r, encoding="utf-8").read())
if wait: time.sleep(wait)
