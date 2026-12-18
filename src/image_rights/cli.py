
import json, sys
from .core import Erro, chart_svg, check, demo
from .server import serve
TITLES={"en":"ARA 1566 — Image Rights Checker (demo, 2026-12-18)",
 "pt":"ARA 1566 — Verificador de Direitos de Imagem (demo, 2026-12-18)",
 "es":"ARA 1566 — Verificador de Derechos de Imagen (demo, 2026-12-18)"}
def report(data,lang="en"):
    lines=[TITLES.get(lang,TITLES["en"])]
    for it in data["items"]:
        lines.append(f"- {it['name']}  score {it['score']}  {it['status']}"
                     + (f"  [{', '.join(it['flags'])}]" if it["flags"] else ""))
    s=data["summary"]
    lines.append(f"{s['count']} items · average {s['averageScore']} · flagged {s['flagged']} · top {s['top']}")
    lines.append("next: "+", ".join(s["recommendations"]))
    return "\n".join(lines)
def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    lang="en"
    if "--lang" in argv:
        i=argv.index("--lang")
        if i+1<len(argv) and argv[i+1] in TITLES: lang=argv[i+1]
    as_json="--json" in argv
    args=[x for x in argv if not x.startswith("--") and x!=lang]
    cmd=args[0] if args else "demo"
    try:
        if argv and argv[0] in ("--version","version"): print("ara1566 1.0.0"); return 0
        if cmd in ("help","--help"):
            print("ARA 1566 · Image Rights Checker 1.0.0\nUsage: ./bin/ara1566 demo|check <file.json>|grafico [out.svg]|serve|--version [--lang en|pt|es] [--json]\nLocal only at http://127.0.0.1:15660/"); return 0
        if cmd=="demo":
            data=demo(); print(json.dumps(data,indent=2,ensure_ascii=False) if as_json else report(data,lang)); return 0
        if cmd=="check":
            if len(args)<2: print("usage: ara1566 check exemplo/images.json",file=sys.stderr); return 2
            with open(args[1],encoding="utf-8") as f: data=check(json.load(f))
            print(json.dumps(data,indent=2,ensure_ascii=False) if as_json else report(data,lang)); return 0
        if cmd=="grafico":
            out=args[1] if len(args)>1 else "assets/grafico.svg"
            with open(out,"w",encoding="utf-8") as f: f.write(chart_svg())
            print("wrote",out); return 0
        if cmd=="serve": serve(); return 0
        print("unknown command: "+cmd,file=sys.stderr); return 2
    except (Erro,OSError,json.JSONDecodeError) as e:
        print("error: "+str(e),file=sys.stderr); return 1
