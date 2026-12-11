import json, sys
sys.stdout.reconfigure(encoding="utf-8")
p = r"C:\Users\FABLAB\.claude\projects\D--FLUJOS-OPPS\d737e975-ab2e-4ace-bc7a-4e12c43083d6.jsonl"
pat = sys.argv[1]
maxn = int(sys.argv[2]) if len(sys.argv) > 2 else 20
n = 0
with open(p, encoding="utf-8") as f:
    for line in f:
        if pat not in line: continue
        try: o = json.loads(line)
        except: continue
        msg = o.get("message", {})
        cont = msg.get("content")
        if isinstance(cont, list):
            for c in cont:
                if c.get("type") == "tool_result":
                    t = c.get("content")
                    if isinstance(t, list): t = "\n".join(x.get("text", "") for x in t if isinstance(x, dict))
                    if t and pat in t:
                        print("=====", o.get("timestamp"))
                        print(t[:6000]); n += 1
        if n >= maxn: break
