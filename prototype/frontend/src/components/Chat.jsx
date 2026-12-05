import { useEffect, useRef, useState } from 'react'

// **podebljano** u porukama (bez HTML-a)
function Rich({ text }) {
  return String(text).split(/(\*\*[^*]+\*\*)/g).map((part, i) =>
    part.startsWith('**') ? <b key={i}>{part.slice(2, -2)}</b> : <span key={i}>{part}</span>)
}

// ULAZ SA POLJIMA: obavezna je samo tema. Popunjeno polje agenti NE menjaju (pravilo),
// prazno polje popunjava agent za analizu potreba (u izvestaju: "predlog sistema").
const EMPTY = { topic: '', target_group: '', subject: '', num_units: '', include: '', exclude: '',
                requirements: '', curriculum_source: '', session: '' }
const lines = (text) => text.split(/\n|,/).map((x) => x.trim()).filter(Boolean)

// Levo: razgovor. Korisnik zada kurs (tema + opciona polja), sistem pise sta se desava.
export function Chat({ messages, busy, onStart, onOpenArtifact }) {
  const [form, setForm] = useState(EMPTY)
  const [details, setDetails] = useState(false)
  const box = useRef(null)
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  useEffect(() => {
    if (box.current) box.current.scrollTop = box.current.scrollHeight
  }, [messages])

  function submit(e) {
    e.preventDefault()
    const topic = form.topic.trim()
    if (!topic) return
    onStart({
      topic,
      target_group: form.target_group.trim(),
      subject: form.subject.trim(),
      num_units: parseInt(form.num_units, 10) > 0 ? parseInt(form.num_units, 10) : null,
      include: lines(form.include),
      exclude: lines(form.exclude),
      requirements: form.requirements.trim(),
      curriculum_source: form.curriculum_source.trim(),
      session: form.session.trim(),
    })
    setForm({ ...EMPTY, session: '' })
    setDetails(false)
  }

  return (
    <section className="panel chat">
      <h2>Razgovor</h2>
      <div className="messages" ref={box}>
        {messages.map((m) => (
          <div key={m.id} className={`msg ${m.kind}`}>
            {m.kind === 'artifact' ? (
              <>📄 <b>{m.agent}</b> je napravio:{' '}
                <a href="#" onClick={(e) => { e.preventDefault(); onOpenArtifact(m.artKey) }}>{m.title}</a></>
            ) : (
              <Rich text={m.text} />
            )}
            {m.note && <div className="note">{m.note}</div>}
          </div>
        ))}
      </div>
      <form className="ask-form" onSubmit={submit}>
        <div className="ask">
          <input value={form.topic} onChange={set('topic')} placeholder="Tema / nastavna jedinica, npr. Praistorija"
                 autoComplete="off" />
          <button type="submit" disabled={busy}>Pokreni</button>
        </div>
        <button type="button" className="ghost details-toggle" onClick={() => setDetails(!details)}>
          {details ? '▾' : '▸'} Detalji kursa (opciono)
        </button>
        {details && (
          <div className="fields">
            <p className="hint">Popunjeno polje agenti poštuju i ne menjaju. Prazno polje predlaže sistem.</p>
            <label>Kome je namenjen
              <input value={form.target_group} onChange={set('target_group')} placeholder="učenici 5. razreda osnovne škole" />
            </label>
            <div className="row">
              <label>Predmet / oblast
                <input value={form.subject} onChange={set('subject')} placeholder="Istorija" />
              </label>
              <label className="narrow">Broj časova
                <input type="number" min="1" max="10" value={form.num_units} onChange={set('num_units')} placeholder="1" />
              </label>
            </div>
            <label>Šta obavezno ulazi <span className="muted">(svaka stavka u novom redu)</span>
              <textarea rows="2" value={form.include} onChange={set('include')}
                        placeholder={'kameno doba\nnačin života ljudi'} />
            </label>
            <label>Šta ne ulazi <span className="muted">(granica obuhvata)</span>
              <textarea rows="2" value={form.exclude} onChange={set('exclude')} placeholder="metalno doba" />
            </label>
            <label>Dodatni zahtevi
              <input value={form.requirements} onChange={set('requirements')} placeholder="više primera iz Srbije" />
            </label>
            <label>Izvod iz nastavnog programa <span className="muted">(ishodi i sadržaji teme; bez njega agent radi iz znanja modela)</span>
              <textarea rows="3" value={form.curriculum_source} onChange={set('curriculum_source')}
                        placeholder="nalepi deo zvaničnog programa za ovu temu" />
            </label>
            <label>Ime pokretanja <span className="muted">(za nastavak posle limita; isto ime = nastavi)</span>
              <input value={form.session} onChange={set('session')} placeholder="praistorija" />
            </label>
          </div>
        )}
      </form>
    </section>
  )
}
