"""
VIZUALIZACIJA GRAFA ZNANJA  - interaktivna HTML stranica iz sacuvanog grafa (output/graf_<vreme>.ttl)

    python visualize_graph.py output/graf_20261211_025621.ttl     -> output/graf_20261211_025621.html
    (pravi se i automatski posle svakog pokretanja, engine/simulation.py)

Stranica (biblioteka vis-network, ucitava se sa interneta) ima:
  - SLOJEVE koji se ukljucuju/iskljucuju: kurikulum, plan, materijali, cas, obuhvat, test
  - IZBOR UCENIKA: delovi casa i ishodi se oboje po znanju tog ucenika;
      deo casa:  zeleno = usvojio,  CRVENO = usvojio bez prethodnog dela (propust),  sivo = nije usvojio
      ishod:     tamnozeleno = zna od ranije,  zeleno = savladao (posle casa / posle testa),  sivo = ne zna
  - klik na cvor -> detalji (ceo naziv, nivo, pokazatelj, tekst...)
Cvorovi Odgovor i ProcenaZnanja se ne crtaju (ima ih mnogo) - njihov sadrzaj se vidi kroz bojenje po uceniku.
"""
import html
import json
from pathlib import Path

from rdflib import Graph

PREFIX = """PREFIX :     <http://example.org/kurikulum#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""

# klasa -> (sloj, boja, naziv za legendu)
CLASSES = {
    "Kurs":             ("kurikulum", "#f9e79f", "Kurs"),
    "Kompetencija":     ("kurikulum", "#d6eaf8", "Kompetencija"),
    "NastavniIshod":    ("kurikulum", "#85c1e9", "Nastavni ishod"),
    "NastavnaJedinica": ("plan", "#d5f5e3", "Cas (nastavna jedinica)"),
    "Tema":             ("plan", "#abebc6", "Tema"),
    "Lekcija":          ("materijali", "#fdebd0", "Lekcija"),
    "Zadatak":          ("materijali", "#fad7a0", "Zadatak"),
    "DeoCasa":          ("cas", "#e8daef", "Deo casa"),
    "Pojam":            ("obuhvat", "#d0ece7", "Pojam (obuhvat)"),
    "Test":             ("test", "#f5b7b1", "Test"),
    "Pitanje":          ("test", "#fadbd8", "Pitanje"),
}
# svojstvo -> (naziv na strelici, sloj veze)
EDGES = {
    "imaKompetenciju": ("ima kompetenciju", "kurikulum"),
    "imaIshod": ("ima ishod", "kurikulum"),
    "ishodImaPreduslov": ("preduslov", "kurikulum"),
    "imaJedinicu": ("ima cas", "plan"),
    "sadrziTemu": ("tema", "plan"),
    "pokrivaIshod": ("pokriva ishod", "plan"),
    "zaJedinicu": ("za cas", "materijali"),
    "podrzavaIshod": ("za ishod", "cas"),
    "zahtevaDeo": ("nadovezuje se na", "cas"),
    "obuhvataPojam": ("ulazi", "obuhvat"),
    "iskljucujePojam": ("NE ulazi", "obuhvat"),
    "pokrivaPojam": ("obradjuje", "obuhvat"),
    "imaPitanje": ("pitanje", "test"),
    "proveravaIshod": ("proverava", "test"),
}
LAYERS = [("kurikulum", "Kurikulum (kompetencije, ishodi, preduslovi)"), ("plan", "Plan (cas, teme)"),
          ("materijali", "Materijali (lekcija, zadaci)"), ("cas", "Cas (delovi casa, redosled)"),
          ("obuhvat", "Obuhvat (sta ulazi / ne ulazi)"), ("test", "Test (pitanja)")]
DETAIL_PROPS = ("nivo", "pokazatelj", "redniBroj", "tezina", "tipPitanja", "tacanOdgovor", "ocekivaniOdgovor",
                "tekst", "ciljnaGrupa")


def _local(uri) -> str:
    return str(uri).split("#")[-1]


def _short(text: str, n: int = 42) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1] + "…"


def collect(ttl: Path) -> dict:
    g = Graph()
    g.parse(ttl, format="turtle")
    q = lambda s: list(g.query(PREFIX + s))   # noqa: E731

    nodes = {}
    for cls, (layer, color, _) in CLASSES.items():
        for (x,) in q(f"SELECT DISTINCT ?x WHERE {{ ?x a :{cls} }}"):
            nid = _local(x)
            nodes[nid] = {"id": nid, "cls": cls, "layer": layer, "color": color, "label": nid, "details": {}}
    for x, label in q("SELECT ?x ?l WHERE { ?x rdfs:label ?l }"):
        if _local(x) in nodes:
            nodes[_local(x)]["label"] = str(label)
    for prop in DETAIL_PROPS:
        for x, v in q(f"SELECT ?x ?v WHERE {{ ?x :{prop} ?v }}"):
            if _local(x) in nodes:
                nodes[_local(x)]["details"][prop] = str(v)

    edges = []
    for prop, (name, layer) in EDGES.items():
        for a, b in q(f"SELECT ?a ?b WHERE {{ ?a :{prop} ?b }}"):
            if _local(a) in nodes and _local(b) in nodes:
                edges.append({"from": _local(a), "to": _local(b), "label": name, "layer": layer, "prop": prop})

    # --- ucenici: sta su usvojili i sta znaju ---
    students = {}
    for u, label, profil in q("SELECT ?u ?l ?p WHERE { ?u a :Ucenik . OPTIONAL { ?u rdfs:label ?l } "
                              "OPTIONAL { ?u :profil ?p } }"):
        sid = _local(u)
        students[sid] = {"name": str(label or sid), "level": str(profil or ""), "learned": [],
                         "prior": [], "class": [], "test": []}
    for u, d in q("SELECT ?u ?d WHERE { ?u :usvojioDeo ?d }"):
        if _local(u) in students:
            students[_local(u)]["learned"].append(_local(d))
    for u, o, izvor, v in q("SELECT ?u ?o ?i ?v WHERE { ?p a :ProcenaZnanja ; :zaUcenika ?u ; :zaIshod ?o ; "
                            ":izvor ?i ; :vrednost ?v }"):
        key = {"predznanje": "prior", "cas": "class"}.get(str(izvor))
        if key and _local(u) in students and float(v) >= 0.5:
            students[_local(u)][key].append(_local(o))
    for u, o in q("SELECT ?u ?o WHERE { ?u :savladaoIshod ?o }"):
        if _local(u) in students:
            students[_local(u)]["test"].append(_local(o))

    course = next((n["label"] for n in nodes.values() if n["cls"] == "Kurs"), ttl.stem)
    return {"course": course, "nodes": list(nodes.values()), "edges": edges, "students": students}


def write_html(ttl: Path, out: Path | None = None) -> Path:
    ttl = Path(ttl)
    out = Path(out) if out else ttl.with_suffix(".html")
    data = collect(ttl)
    for n in data["nodes"]:
        n["short"] = _short(n["label"])
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    legend = "".join(f'<span class="lg"><i style="background:{c}"></i>{html.escape(t)}</span>'
                     for _, c, t in CLASSES.values())
    layers = "".join(f'<label><input type="checkbox" class="layer" value="{k}" '
                     f'{"checked" if k in ("kurikulum", "cas") else ""}> {html.escape(t)}</label>'
                     for k, t in LAYERS)
    page = TEMPLATE.replace("__TITLE__", html.escape(data["course"])).replace("__STAMP__", html.escape(ttl.stem)) \
        .replace("__LEGEND__", legend).replace("__LAYERS__", layers).replace("__DATA__", payload)
    out.write_text(page, encoding="utf-8")
    return out


TEMPLATE = r"""<!DOCTYPE html>
<html lang="sr"><head><meta charset="utf-8">
<title>Graf znanja – __TITLE__</title>
<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<style>
  body { margin: 0; font: 14px/1.4 system-ui, "Segoe UI", sans-serif; color: #1d2230; display: flex; height: 100vh; }
  #side { width: 330px; padding: 14px; overflow-y: auto; border-right: 1px solid #e3e6eb; background: #f8f9fb; }
  #net { flex: 1; }
  h1 { font-size: 16px; margin: 0 0 2px; } .sub { color: #6b7280; font-size: 12px; margin-bottom: 12px; }
  h2 { font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: #6b7280; margin: 16px 0 6px; }
  label { display: block; margin: 3px 0; cursor: pointer; }
  select { width: 100%; padding: 5px; }
  .lg { display: inline-flex; align-items: center; gap: 4px; margin: 2px 8px 2px 0; font-size: 12px; }
  .lg i { width: 12px; height: 12px; border-radius: 3px; border: 1px solid #0002; display: inline-block; }
  #details { background: #fff; border: 1px solid #e3e6eb; border-radius: 8px; padding: 10px; font-size: 13px; }
  #details b { display: block; margin-bottom: 4px; } #details .k { color: #6b7280; }
  .note { font-size: 12px; color: #6b7280; }
</style></head><body>
<div id="side">
  <h1>Graf znanja</h1><div class="sub">__TITLE__ · __STAMP__</div>
  <h2>Slojevi</h2>__LAYERS__
  <h2>Znanje ucenika</h2>
  <select id="student"><option value="">– bez ucenika –</option></select>
  <label><input type="radio" name="when" value="class" checked> posle casa</label>
  <label><input type="radio" name="when" value="test"> posle testa</label>
  <div class="note">Deo casa: <span style="color:#2f9e44">zeleno</span> usvojio ·
    <span style="color:#e03131">crveno</span> usvojio bez prethodnog dela (propust) · sivo nije usvojio.<br>
    Ishod: <span style="color:#1b5e20">tamnozeleno</span> zna od ranije · <span style="color:#2f9e44">zeleno</span>
    savladao · sivo ne zna.</div>
  <div id="summary" class="note"></div>
  <h2>Raspored</h2>
  <label><input type="checkbox" id="hier" checked> hijerarhijski (sleva nadesno)</label>
  <h2>Legenda</h2>__LEGEND__
  <h2>Detalji</h2><div id="details" class="note">Klikni na cvor.</div>
</div>
<div id="net"></div>
<script>
const DATA = __DATA__;
const GREY = "#e9ecef", GREEN = "#8ce99a", DARK = "#2b8a3e", RED = "#ff8787";
const nodeIds = new Set(DATA.nodes.map(n => n.id));
const req = {};                                   // deo casa -> raniji delovi (zahtevaDeo)
DATA.edges.filter(e => e.prop === "zahtevaDeo").forEach(e => (req[e.from] ||= []).push(e.to));
const sel = document.getElementById("student");
Object.entries(DATA.students).forEach(([id, s]) => sel.add(new Option(`${s.name} (${s.level})`, id)));

const nodes = new vis.DataSet(), edges = new vis.DataSet();
let network;

function activeLayers() { return new Set([...document.querySelectorAll(".layer:checked")].map(x => x.value)); }

function colorFor(n) {
  const sid = sel.value; if (!sid) return n.color;
  const s = DATA.students[sid], when = document.querySelector("input[name=when]:checked").value;
  if (n.cls === "DeoCasa") {
    if (!s.learned.includes(n.id)) return GREY;
    const missing = (req[n.id] || []).some(p => !s.learned.includes(p));
    return missing ? RED : GREEN;
  }
  if (n.cls === "NastavniIshod") {
    if (s.prior.includes(n.id)) return DARK;
    const known = when === "test" ? s.test : s.class;
    return known.includes(n.id) ? GREEN : GREY;
  }
  return n.color;
}

function render() {
  const layers = activeLayers();
  const shown = DATA.nodes.filter(n => layers.has(n.layer));
  const ids = new Set(shown.map(n => n.id));
  nodes.clear(); edges.clear();
  nodes.add(shown.map(n => ({ id: n.id, label: n.short, title: n.label, shape: "box",
    color: { background: colorFor(n), border: "#495057" }, font: { color: n.cls === "NastavniIshod" && colorFor(n) === DARK ? "#fff" : "#1d2230" },
    level: ({Kurs:0, Kompetencija:1, NastavniIshod:2, NastavnaJedinica:3, Tema:4, Lekcija:4, Zadatak:5, DeoCasa:5, Pojam:6, Test:6, Pitanje:7})[n.cls] })));
  edges.add(DATA.edges.filter(e => ids.has(e.from) && ids.has(e.to) && layers.has(e.layer) || (ids.has(e.from) && ids.has(e.to) && e.prop === "podrzavaIshod"))
    .map((e, i) => ({ id: i, from: e.from, to: e.to, label: e.label, arrows: "to", font: { size: 10, color: "#868e96" },
      color: { color: e.prop === "ishodImaPreduslov" ? "#1c7ed6" : e.prop === "zahtevaDeo" ? "#7048e8" : e.prop === "iskljucujePojam" ? "#e03131" : "#adb5bd" },
      width: (e.prop === "ishodImaPreduslov" || e.prop === "zahtevaDeo") ? 2 : 1 })));
  const hier = document.getElementById("hier").checked;
  network.setOptions({ layout: hier ? { hierarchical: { direction: "LR", sortMethod: "directed", levelSeparation: 230, nodeSpacing: 70 } } : { hierarchical: false },
                       physics: hier ? false : { stabilization: true } });
  summary();
}

function summary() {
  const el = document.getElementById("summary"), sid = sel.value;
  if (!sid) { el.textContent = ""; return; }
  const s = DATA.students[sid];
  const propust = s.learned.filter(d => (req[d] || []).some(p => !s.learned.includes(p)));
  el.innerHTML = `<br><b>${s.name}</b>: usvojio ${s.learned.length} delova casa, propusta ${propust.length}.<br>
    Zna od ranije: ${s.prior.join(", ") || "–"} · posle casa: ${s.class.join(", ") || "–"} · posle testa: ${s.test.join(", ") || "–"}`;
}

network = new vis.Network(document.getElementById("net"), { nodes, edges },
  { interaction: { hover: true }, nodes: { margin: 8, widthConstraint: { maximum: 220 } }, edges: { smooth: { type: "cubicBezier" } } });
network.on("click", p => {
  const el = document.getElementById("details");
  if (!p.nodes.length) { el.textContent = "Klikni na cvor."; return; }
  const n = DATA.nodes.find(x => x.id === p.nodes[0]);
  const esc = t => String(t).replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
  el.innerHTML = `<b>${esc(n.label)}</b><span class="k">${n.cls} · ${n.id}</span>` +
    Object.entries(n.details).map(([k, v]) => `<div><span class="k">${k}:</span> ${esc(String(v).slice(0, 600))}</div>`).join("");
});
document.querySelectorAll(".layer, #hier, input[name=when]").forEach(x => x.addEventListener("change", render));
sel.addEventListener("change", render);
render();
</script></body></html>
"""
