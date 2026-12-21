import { PHASE_COLORS, phaseShortName } from '../simulation/labels.js'

const FINISHED = new Set(['done', 'error', 'skipped'])

// Cetiri faze kao "koraci": koja radi, koliko je zavrseno, klik bira fazu za prikaz toka.
// Poruka posle evaluacije: ocena, i da li je dorada potrebna (cak i kad je automatska dorada iskljucena)
function finalMessage(feedback, decision) {
  const score = decision?.score
  const scoreText = score != null ? `ocena kvaliteta ${score}` : null
  if (decision?.needs_rework) {
    return <>Evaluacija završena: <b>{decision.reason || scoreText}</b> → potrebna je dorada (automatska dorada je isključena u podešavanjima).</>
  }
  if (feedback.reason && feedback.reason !== 'sve u redu' && !decision) return <>Evaluacija završena: {feedback.reason}</>
  return <>Evaluacija završena: {scoreText ? <b>{scoreText}</b> : 'ocena je iznad praga'}, dorada nije potrebna.</>
}

export function Phases({ system, current, selected, phaseDone, status, feedback, decision, onSelect }) {
  return (
    <section className="panel">
      <h2>Faze</h2>
      <div className="phases">
        {system.phases.map((p, i) => {
          const nodes = p.steps.flat()
          const finished = nodes.filter((n) => FINISHED.has(status[n.id])).length
          const cls = ['phase', current === p.id && 'active', phaseDone[p.id] && 'done', selected === p.id && 'selected']
            .filter(Boolean).join(' ')
          return (
            <button key={p.id} className={cls} style={{ '--pc': PHASE_COLORS[i % 4] }} onClick={() => onSelect(p.id)}>
              <div className="n">Faza {i + 1}</div>
              <div className="name">{phaseShortName(p.name)}</div>
              <div className="bar"><i style={{ width: `${nodes.length ? (100 * finished) / nodes.length : 0}%` }} /></div>
            </button>
          )
        })}
      </div>
      <div className="feedback">
        {feedback && (feedback.rework
          ? <>↺ <b>Povratna sprega:</b> vraćam se na fazu <b>{feedback.return_to}</b> (dorada {feedback.iteration})</>
          : finalMessage(feedback, decision))}
      </div>
    </section>
  )
}
