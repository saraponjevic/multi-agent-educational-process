"""
LLM SLOJ - jedno mesto preko kog SVI agenti pricaju sa jezickim modelom.

Radi u dva rezima (podesava se u fajlu .env):
  LLM_ENABLED=false -> "mock" rezim: agenti vracaju unapred zadate (hello world) podatke.
                       Ne treba internet ni API kljuc. Dobro za testiranje toka.
  LLM_ENABLED=true  -> pravi pozivi ka modelu preko OpenAI-kompatibilnog API-ja
                       (Gemini, Groq, OpenAI, lokalni Ollama... samo promenis adresu i model).

Agent koristi samo jednu funkciju:
    ask_json(system, user, fallback)  -> dict
"""
import hashlib
import json
import random
import os
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_env_file():
    """Ucitava .env fajl (KLJUC=vrednost) u os.environ, bez dodatnih biblioteka."""
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.split(" #")[0]          # ukloni komentar sa kraja reda
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file()

ENABLED = os.getenv("LLM_ENABLED", "false").lower() == "true"
BASE_URL = os.getenv("LLM_BASE_URL", "").rstrip("/")
API_KEY = os.getenv("LLM_API_KEY", "")
MODEL = os.getenv("LLM_MODEL", "")
TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "2"))
TIMEOUT = int(os.getenv("LLM_TIMEOUT", "300"))                  # sekundi cekanja na odgovor
REASONING_EFFORT = os.getenv("LLM_REASONING_EFFORT", "").strip()  # npr. "low" = manje "razmisljanja", brzi odgovor
# MANJI MODEL za sporedne poslove (prazno = svi agenti koriste glavni model). Isti servis (LLM_BASE_URL).
SMALL_MODEL = os.getenv("LLM_SMALL_MODEL", "").strip()
SMALL_REASONING_EFFORT = os.getenv("LLM_SMALL_REASONING_EFFORT", REASONING_EFFORT).strip()
# Najvise tokena u ODGOVORU (prazno = podrazumevano kod servisa). Groq besplatni nivo racuna
# velicinu zahteva kao  prompt + max_tokens  i odbija sve preko limita u minuti (npr. 8000 TPM).
MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "0") or 0) or None
# Koliko puta najvise cekamo kad servis javi da je potrosen limit tokena u minuti (429).
RATE_LIMIT_RETRIES = int(os.getenv("LLM_RATE_LIMIT_RETRIES", "8"))
# JSON rezim (response_format): servis garantuje ispravan JSON (npr. pravilno "pobegnute" navodnike u kodu).
# Ako ga servis/model ne podrzava, automatski se iskljucuje.
_json_mode = {"on": os.getenv("LLM_JSON_MODE", "true").lower() == "true"}

# Besplatni nalozi imaju ogranicenje broja zahteva u minuti,
# pa ne saljemo previse zahteva istovremeno.
_parallel_limit = threading.Semaphore(int(os.getenv("LLM_MAX_PARALLEL", "2")))


# ----------------------------------------------------------------------
#  NASTAVAK POSLE LIMITA (kes odgovora modela)
# ----------------------------------------------------------------------
#  Ukljucuje se IMENOM pokretanja:   python main.py --session praistorija
#  Svaki uspesan odgovor modela se cuva u output/llm_cache/<ime>/. Kad se pokretanje pod ISTIM imenom
#  pusti ponovo (npr. sutra, posto je juce potrosen limit), isto pitanje se ne salje modelu nego se
#  odgovor cita sa diska - agenti koji su vec zavrsili ne trose limit i rad se nastavlja gde je stao.
#  Kljuc = model + podesavanja + TACAN tekst pitanja: ako se promeni ulaz, prompt ili model,
#  pitanje je drugacije i ide modelu. Bez --session kes je iskljucen (svako pokretanje je novo).
_cache = {"dir": None, "hits": 0, "calls": 0}
_cache_lock = threading.Lock()


def use_cache(name: str | None) -> Path | None:
    """Ukljucuje kes za pokretanje sa ovim imenom (None = iskljucen). Vraca folder kesa."""
    with _cache_lock:
        _cache.update(dir=None, hits=0, calls=0)
        if not name or not str(name).strip():
            return None
        folder = ROOT / "output" / "llm_cache" / (re.sub(r"[^A-Za-z0-9_-]+", "_", str(name).strip()) or "x")
        folder.mkdir(parents=True, exist_ok=True)
        _cache["dir"] = folder
        return folder


def cache_stats() -> dict:
    """Koliko odgovora je procitano iz kesa, a koliko je stvarno poslato modelu u ovom pokretanju."""
    folder = _cache["dir"]
    return {"session": folder.name if folder else None, "from_cache": _cache["hits"],
            "new_llm_calls": _cache["calls"]}


def _cache_file(model: str, effort: str, system: str, user: str) -> Path | None:
    if _cache["dir"] is None:
        return None
    key = json.dumps([model, effort, TEMPERATURE, system, user], ensure_ascii=False)
    return _cache["dir"] / f"{hashlib.sha256(key.encode('utf-8')).hexdigest()[:32]}.json"


def _cache_read(path: Path | None) -> dict | None:
    if path is None or not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None                       # ostecen fajl -> pitamo model ponovo


def _cache_write(path: Path | None, answer: dict):
    if path is None:
        return
    tmp = path.with_suffix(f".{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(answer, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)                 # upis "odjednom" - prekid ne ostavlja pola fajla


def describe() -> str:
    if not ENABLED:
        return "LLM: ISKLJUCEN (mock rezim - agenti vracaju hello world podatke)"
    small = f"  manji model (sporedni poslovi)={SMALL_MODEL}" if SMALL_MODEL and SMALL_MODEL != MODEL else ""
    return f"LLM: UKLJUCEN  model={MODEL}{small}  adresa={BASE_URL}"


def _extract_json(text: str) -> dict:
    """Model ponekad doda ```json ... ``` ili tekst oko JSON-a - ovo to cisti."""
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"Model nije vratio JSON. Odgovor: {text[:200]}")
    return json.loads(text[start:end + 1])


def _fit_max_tokens(details: str, messages: list, current: int | None) -> int | None:
    """
    Greska 413 "Request too large ... Limit 8000, Requested 8919": zahtev (prompt + max_tokens) je veci
    od limita servisa. Vraca manji max_tokens tako da zahtev stane, ili None ako ni to ne pomaze.
    """
    m = re.search(r"Limit\s+(\d+),\s*Requested\s+(\d+)", details)
    if not m:
        return None
    limit, requested = int(m.group(1)), int(m.group(2))
    if current:                                   # znamo koliko je bilo -> smanji za visak
        new = current - (requested - limit) - 300
    else:                                         # servis je uzeo svoj podrazumevani -> procena prompta
        prompt_tokens = sum(len(x["content"]) for x in messages) // 3
        new = limit - prompt_tokens - 300
    return new if new >= 1000 else None


def _chat(messages: list, json_mode: bool = False, model: str | None = None,
          effort: str | None = None) -> tuple[str, str]:
    """Vraca (tekst odgovora, finish_reason). finish_reason == "length" -> odgovor je ODSECEN."""
    max_tokens = MAX_TOKENS
    rate_waits = 0                     # cekanja zbog limita tokena u minuti (429) se broje posebno
    attempt = -1
    while True:
        attempt += 1
        payload = {"model": model or MODEL, "messages": messages, "temperature": TEMPERATURE}
        effort_now = REASONING_EFFORT if effort is None else effort
        if effort_now:
            payload["reasoning_effort"] = effort_now
        if max_tokens:
            payload["max_tokens"] = max_tokens
        if json_mode and _json_mode["on"]:
            payload["response_format"] = {"type": "json_object"}
        req = urllib.request.Request(
            f"{BASE_URL}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {API_KEY}",
                "User-Agent": "sotis-multiagent/1.0",
            },
            method="POST",
        )
        try:
            with _parallel_limit, urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            choice = data["choices"][0]
            return choice["message"]["content"] or "", choice.get("finish_reason") or ""
        except urllib.error.HTTPError as e:
            details = e.read().decode("utf-8", errors="ignore")[:300]
            if e.code == 400 and "response_format" in details and _json_mode["on"]:
                print("      (LLM: servis ne podrzava JSON rezim - nastavljam bez njega)", flush=True)
                _json_mode["on"] = False
                continue
            if e.code == 400 and "json_validate_failed" in details and attempt < MAX_RETRIES:
                print("      (LLM: model je napravio neispravan JSON - pokusavam ponovo)", flush=True)
                continue
            if "quota" in details.lower() and "perday" in details.lower().replace(" ", "").replace("_", ""):
                raise RuntimeError("LLM: potrosena DNEVNA kvota besplatnog naloga - probaj sutra ili promeni servis/model")
            if e.code == 413 and attempt < MAX_RETRIES:
                smaller = _fit_max_tokens(details, messages, max_tokens)
                if smaller:
                    print(f"      (LLM: zahtev prevelik za limit servisa, smanjujem duzinu odgovora na "
                          f"{smaller} tokena i pokusavam ponovo)", flush=True)
                    max_tokens = smaller
                    continue
            if e.code == 429 and rate_waits < RATE_LIMIT_RETRIES:
                # limit tokena u minuti: cekamo TACNO koliko servis kaze ("try again in 21.765s"),
                # + malo nasumicno da paralelni ucenici ne krenu opet u istoj sekundi
                m = re.search(r"try again in ([\d.]+)s", details)
                header = e.headers.get("retry-after") if e.headers else None
                wait = float(m.group(1)) if m else float(header) if header else 15.0 * (rate_waits + 1)
                wait = round(wait + 1 + random.uniform(0, 3), 1)
                rate_waits += 1
                print(f"      (LLM: limit tokena u minuti, cekam {wait}s pa pokusavam ponovo "
                      f"[{rate_waits}/{RATE_LIMIT_RETRIES}])", flush=True)
                time.sleep(wait)
                continue
            if e.code in (500, 502, 503) and attempt < MAX_RETRIES:
                wait = 10 * (attempt + 1)      # 10s, 20s, 30s...
                print(f"      (LLM: greska {e.code}, cekam {wait}s pa pokusavam ponovo)", flush=True)
                time.sleep(wait)
                continue
            raise RuntimeError(f"LLM HTTP greska {e.code}: {details}")


def test_connection():
    """Jedan mali probni poziv - provera kljuca, modela i brzine (python main.py --test-llm)."""
    print(describe())
    if not ENABLED:
        print("LLM je iskljucen (LLM_ENABLED=false u .env) - nema sta da se testira.")
        return
    start = time.perf_counter()
    try:
        answer, _ = _chat([{"role": "user", "content": "Odgovori samo jednom recju: zdravo"}])
        print(f"OK - model je odgovorio za {time.perf_counter() - start:.1f}s: {answer.strip()[:100]}")
    except Exception as e:
        print(f"GRESKA posle {time.perf_counter() - start:.1f}s: {e}")


def ask_json(system: str, user: str, fallback: dict, small: bool = False) -> dict:
    """
    Posalje pitanje modelu i vrati odgovor kao Python dict.
    U mock rezimu odmah vraca `fallback` (hello world podatke).

    small=True -> SPOREDAN posao (npr. ucenik pise odgovor po vec odredjenom ponasanju): koristi se
    MANJI model iz .env (LLM_SMALL_MODEL), koji trosi manje limita. Ako manji model nije podesen ili
    pogresi (los JSON, greska servisa), isti zahtev automatski ide GLAVNOM modelu - sistem ne puca.
    """
    if not ENABLED:
        return {**fallback, "_source": "mock"}
    if not (BASE_URL and API_KEY and MODEL):
        raise RuntimeError("LLM je ukljucen, ali u .env fali LLM_BASE_URL, LLM_API_KEY ili LLM_MODEL")

    if small and SMALL_MODEL and SMALL_MODEL != MODEL:
        try:
            return _ask_json(system, user, SMALL_MODEL, SMALL_REASONING_EFFORT)
        except Exception as e:
            print(f"      (LLM: manji model {SMALL_MODEL} nije uspeo ({str(e)[:120]}) - saljem glavnom modelu)",
                  flush=True)
    return _ask_json(system, user, MODEL, REASONING_EFFORT)


def _ask_json(system: str, user: str, model: str, effort: str) -> dict:
    messages = [
        {"role": "system", "content": system + "\n\nOdgovori ISKLJUCIVO validnim JSON objektom, bez dodatnog teksta."},
        {"role": "user", "content": user},
    ]
    cache_file = _cache_file(model, effort, system, user)
    cached = _cache_read(cache_file)
    if cached is not None:
        with _cache_lock:
            _cache["hits"] += 1
        return {**cached, "_source": f"llm:{model}"}

    error = None
    for _ in range(2):      # ako JSON ne valja, isto pitanje JOS JEDNOM ispocetka (ne saljemo nazad
        with _cache_lock:
            _cache["calls"] += 1
        text, finish = _chat(messages, json_mode=True, model=model, effort=effort)   # pokvaren odgovor -
        try:                                                                         # to bi udvostrucilo tokene)
            answer = _extract_json(text)
            _cache_write(cache_file, answer)
            return {**answer, "_source": f"llm:{model}"}
        except Exception as e:
            error = e
            if finish == "length":
                raise RuntimeError(
                    "LLM: odgovor je ODSECEN (dostignuta najveca duzina odgovora) pa JSON nije potpun. "
                    "Povecaj ili obrisi LLM_MAX_TOKENS u .env, ili smanji obim zadatka.")
            print(f"      (LLM: odgovor nije ispravan JSON ({e}) - pokusavam ponovo)", flush=True)
    raise RuntimeError(f"LLM: model dva puta nije vratio ispravan JSON: {error}")


def to_text(obj) -> str:
    """Pomocna: pretvara podatke u citljiv JSON tekst za ubacivanje u prompt."""
    return json.dumps(obj, ensure_ascii=False, indent=2)
