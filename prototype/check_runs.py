"""
PROVERA POKRETANJA - da li je pokretanje kompletno i pod kojim uslovima je nastalo.

    python check_runs.py                          -> poslednjih 10 pokretanja iz output/
    python check_runs.py --last 30                -> poslednjih 30
    python check_runs.py output/run_A.json output/run_B.json output/run_C.json
                                                  -> samo ova (npr. tri studije slucaja koje poredis)

Za svako pokretanje ispisuje: temu, ulaz (sta je zadao korisnik), model, sesiju i kes,
broj agenata ok / greska / preskoceno, i da li je KOMPLETNO:
    - nijedan agent nije pukao ni preskocen (npr. zbog potrosenog limita),
    - nije mock rezim (agenti su stvarno pitali model),
    - postoji zavrsni izvestaj.
Na kraju upozorava ako izabrana pokretanja NISU UPOREDIVA (razlicit model ili razliciti ucenici).
Hello world agenti (jos nisu implementirani) ne smetaju kompletnosti - samo se prebroje.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "output"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def model_of(run: dict) -> str:
    """Model iz zapisa pokretanja; stari zapisi (pre polja "llm") - iz _source nekog LLM agenta."""
    if run.get("llm", {}).get("model"):
        return run["llm"]["model"]
    sources = {str(r.get("_source")) for r in (run.get("results") or {}).values()
               if isinstance(r, dict) and r.get("_source")}
    llm = sorted(s.removeprefix("llm:") for s in sources if s.startswith("llm:"))
    return llm[0] if llm else ("mock" if "mock" in sources else "?")


def hello_world_agents() -> set:
    """Agenti ciji kod jos nosi oznaku 'STATUS: hello world' (nisu implementirani). Cita config/agents.yaml."""
    import yaml
    config = yaml.safe_load((ROOT / "config" / "agents.yaml").read_text(encoding="utf-8"))
    out = set()
    for agent in config.get("agents") or []:
        module = str(agent.get("function") or "")
        source = ROOT / (module.replace(".", "/") + ".py")
        if module and source.exists() and "STATUS: hello world" in source.read_text(encoding="utf-8"):
            out.add(agent["id"])
    return out


HELLO = hello_world_agents()


def check(path: Path) -> dict:
    run = json.loads(path.read_text(encoding="utf-8"))
    course, results, log = run.get("course") or {}, run.get("results") or {}, run.get("log") or {}
    status = {"ok": 0, "error": 0, "skipped": 0}
    errors = []
    for entry in log.values():
        st = entry.get("status")
        status[st] = status.get(st, 0) + 1
        if st == "error":
            errors.append(f"{entry.get('agent')}: {str(entry.get('error'))[:160]}")
    hello = sorted(k for k in results if k in HELLO)
    model = model_of(run)
    problems = []
    if status["error"]:
        problems.append(f"{status['error']} gresaka")
    if status["skipped"]:
        problems.append(f"{status['skipped']} preskoceno")
    if model == "mock":
        problems.append("mock rezim")
    if not (results.get("final_report") or {}).get("summary"):
        problems.append("nema zavrsnog izvestaja")
    student_model = run.get("student_model") or "SimpleStudent"
    students = sorted(s.get("id", "?") + ":" + str(s.get("level", "?"))
                      for s in (results.get("student_generator") or {}).get("students", []))
    return {
        "file": path.name, "topic": course.get("topic", "?"), "model": model,
        "seed": course.get("random_seed"), "units": course.get("num_units"),
        "given": course.get("user_given"), "proposed": course.get("proposed_by_system"),
        "session": run.get("llm", {}).get("session"),
        "cache": (run.get("llm", {}).get("from_cache"), run.get("llm", {}).get("new_llm_calls")),
        "status": status, "errors": errors, "hello": hello, "problems": problems,
        "students": students, "student_model": student_model, "complete": not problems,
    }


def main():
    parser = argparse.ArgumentParser(description="Provera kompletnosti pokretanja (output/run_*.json)")
    parser.add_argument("files", nargs="*", help="run_*.json fajlovi (inace poslednji iz output/)")
    parser.add_argument("--last", type=int, default=10, help="koliko poslednjih pokretanja (podrazumevano 10)")
    args = parser.parse_args()

    files = [Path(f) for f in args.files] or sorted(OUT.glob("run_*.json"))[-args.last:]
    if not files:
        print("Nema pokretanja u output/ (pokreni: python main.py ...)")
        return
    rows = [check(f) for f in files]

    print(f"{'pokretanje':<26} {'kompletno':<10} {'ok/greska/presk.':<17} {'model':<24} tema")
    print("-" * 110)
    for r in rows:
        s = r["status"]
        mark = "DA" if r["complete"] else "NE"
        print(f"{r['file']:<26} {mark:<10} {s['ok']:>3} / {s['error']:>2} / {s['skipped']:>2}      "
              f"{r['model'][:23]:<24} {r['topic']}")

    for r in rows:
        print(f"\n== {r['file']}  ({r['topic']})")
        print(f"   kompletno: {'DA' if r['complete'] else 'NE - ' + ', '.join(r['problems'])}")
        print(f"   ulaz - zadao korisnik: {', '.join(r['given']) if r['given'] else '(stari zapis ili samo tema)'}"
              f"{'   | predlog sistema: ' + ', '.join(r['proposed']) if r['proposed'] else ''}")
        print(f"   model: {r['model']}   seed: {r['seed']}   casova: {r['units']}   model ucenika: {r['student_model']}")
        if r["session"]:
            print(f"   sesija: {r['session']}   iz kesa: {r['cache'][0]}   novih poziva modela: {r['cache'][1]}")
        for e in r["errors"]:
            print(f"   ! {e}")
        if r["hello"]:
            print(f"   hello world agenti ({len(r['hello'])}, po trenutnom kodu jos nisu implementirani): "
                  f"{', '.join(r['hello'])}")
        if not r["complete"] and r["session"]:
            print(f"   -> nastavi isto pokretanje istom komandom sa --session {r['session']}")

    # uporedivost (bitno za poredjenje studija slucaja)
    if len(rows) > 1:
        print("\n== Uporedivost")
        models = {r["model"] for r in rows}
        seeds = {r["seed"] for r in rows}
        mixes = {tuple(sorted(x.split(":")[1] for x in r["students"])) for r in rows if r["students"]}
        ok = True
        if len(models) > 1:
            ok = False
            print(f"   ! razliciti modeli: {', '.join(sorted(models))} - poredjenje nije fer")
        if len(seeds) > 1:
            ok = False
            print(f"   ! razlicit random_seed: {sorted(map(str, seeds))}")
        if len(mixes) > 1:
            ok = False
            print(f"   ! razlicit sastav ucenika po nivoima: {sorted(mixes)}")
        incomplete = [r["file"] for r in rows if not r["complete"]]
        if incomplete:
            ok = False
            print(f"   ! nekompletna pokretanja: {', '.join(incomplete)}")
        if ok:
            print("   OK - isti model, seed i sastav ucenika; sva pokretanja kompletna")


if __name__ == "__main__":
    main()
