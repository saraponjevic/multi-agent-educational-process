import { useState } from 'react'
import { studentLabel } from '../simulation/labels.js'

// STANJE ZNANJA UCENIKA nad GRAFOM PREDUSLOVA (struktura znanja).
//   cvor  = nastavni ishod, strelica A -> B = A je preduslov za B
//   boja  = stanje izabranog ucenika:  zeleno savladano · narandzasto sledece za ucenje (spoljna ivica) · sivo ostalo
//   broj  = procena 0-100% (predznanje, posle casa = predznanje + cas, ili posle testa)
// Podaci stizu iz agenata knowledge_state (faza 3) i objective_achievement (faza 4).

const NODE_W = 132
const NODE_H = 50
const COL_GAP = 70
const ROW_GAP = 18
const PAD = 12

function layout(nodes) {
  const cols = {}
  for (const n of nodes) (cols[n.level ?? 0] ||= []).push(n)
  const levels = Object.keys(cols).map(Number).sort((a, b) => a - b)
  const rows = Math.max(1, ...levels.map((l) => cols[l].length))
  const height = PAD * 2 + rows * NODE_H + (rows - 1) * ROW_GAP
  const pos = {}
  levels.forEach((l, ci) => {
    const col = cols[l]
    const colH = col.length * NODE_H + (col.length - 1) * ROW_GAP
    col.forEach((n, ri) => {
      pos[n.id] = { x: PAD + ci * (NODE_W + COL_GAP), y: (height - colH) / 2 + ri * (NODE_H + ROW_GAP) }
    })
  })
  const width = PAD * 2 + levels.length * NODE_W + Math.max(0, levels.length - 1) * COL_GAP
  return { pos, width: Math.max(width, 200), height }
}

function stateOf(st, id) {
  if (!st) return 'none'
  if (st.mastered?.includes(id)) return 'mastered'
  if (st.fringe?.includes(id)) return 'fringe'
  return st.values?.[id] == null ? 'none' : 'missing'
}

const pct = (v) => (v == null ? '–' : `${Math.round(v * 100)}%`)

export function KnowledgeMap({ system, knowledge }) {
  const [student, setStudent] = useState(null)
  const [source, setSource] = useState(null)

  if (!knowledge?.structure) {
    return (
      <section className="panel">
        <h2>Stanje znanja učenika (graf preduslova)</h2>
        <span className="empty">Pojaviće se posle časa (faza 3), a dopuniće se posle testa (faza 4).</span>
      </section>
    )
  }

  const SOURCE_NAMES = { prior: 'predznanje', class: 'posle časa', test: 'posle testa' }
  const sources = ['prior', 'class', 'test'].filter((k) => knowledge[k])
  const src = sources.includes(source) ? source : sources.at(-1)
  const byStudent = knowledge[src] || {}
  const ids = Object.keys(byStudent)
  const sid = ids.includes(student) ? student : ids[0]
  const st = byStudent[sid]
  const { nodes, edges } = knowledge.structure
  const { pos, width, height } = layout(nodes)
  const text = Object.fromEntries(nodes.map((n) => [n.id, n.text]))
  const list = (xs) => (xs?.length ? xs.join(', ') : '—')
  const priorMastered = knowledge.prior?.[sid]?.mastered || []
  const newlyLearned = src === 'prior' ? null : (st?.mastered || []).filter((o) => !priorMastered.includes(o))

  return (
    <section className="panel">
      <h2>Stanje znanja učenika (graf preduslova)</h2>
      <div className="km-controls">
        <div className="seg" role="group" aria-label="Učenik">
          {ids.map((id) => (
            <button key={id} className={id === sid ? '' : 'ghost'} onClick={() => setStudent(id)}>
              {studentLabel(system, id)}
            </button>
          ))}
        </div>
        <div className="seg" role="group" aria-label="Izvor procene">
          {sources.map((k) => (
            <button key={k} className={k === src ? '' : 'ghost'} onClick={() => setSource(k)}>
              {SOURCE_NAMES[k]}
            </button>
          ))}
        </div>
      </div>

      <div className="km-scroll">
        <svg className="km" viewBox={`0 0 ${width} ${height}`} style={{ width: '100%', minWidth: Math.min(width, 520) }}
             role="img" aria-label="Graf preduslova među ishodima, obojen po stanju znanja učenika">
          <defs>
            <marker id="km-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
              <path d="M0,0 L10,5 L0,10 z" className="km-arrowhead" />
            </marker>
          </defs>
          {edges.map((e) => {
            const a = pos[e.from], b = pos[e.to]
            if (!a || !b) return null
            const x1 = a.x + NODE_W, y1 = a.y + NODE_H / 2, x2 = b.x - 2, y2 = b.y + NODE_H / 2
            const mx = (x1 + x2) / 2
            return <path key={`${e.from}-${e.to}`} d={`M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`}
                         className="km-edge" markerEnd="url(#km-arrow)" />
          })}
          {nodes.map((n) => {
            const p = pos[n.id]
            const kind = stateOf(st, n.id)
            const v = st?.values?.[n.id]
            return (
              <g key={n.id} className={`km-node ${kind}`} transform={`translate(${p.x},${p.y})`}>
                <title>{`${n.id}: ${n.text}\nprocena: ${pct(v)}${st?.class && st?.test ? `\nčas ${pct(st.class[n.id])} → test ${pct(st.test[n.id])}` : ''}`}</title>
                <rect width={NODE_W} height={NODE_H} rx={10} />
                <text x={10} y={20} className="km-id">{n.id}</text>
                <text x={NODE_W - 10} y={20} textAnchor="end" className="km-val">{pct(v)}</text>
                <rect x={10} y={32} width={NODE_W - 20} height={6} rx={3} className="km-track" />
                <rect x={10} y={32} width={(NODE_W - 20) * Math.min(1, v || 0)} height={6} rx={3} className="km-fill" />
              </g>
            )
          })}
        </svg>
      </div>

      <div className="legend">
        <span><i className="dot" style={{ background: 'var(--absorb)' }} />savladano (≥ 50%)</span>
        <span><i className="dot" style={{ background: 'var(--p3)' }} />sledeće za učenje (svi preduslovi savladani)</span>
        <span><i className="dot" style={{ background: 'var(--miss)' }} />nedostaju preduslovi</span>
        <span>A → B: A je preduslov za B</span>
      </div>

      {st && (
        <dl className="km-facts">
          <dt>Stanje znanja</dt><dd>{`{ ${st.mastered?.join(', ') || ''} }`}</dd>
          {newlyLearned && (
            <>
              <dt>Novo naučio</dt><dd>{list(newlyLearned)} <span className="muted">(predznanje: {list(priorMastered)})</span></dd>
            </>
          )}
          <dt>Sledeće za učenje</dt>
          <dd>{st.fringe?.length ? st.fringe.map((o) => `${o} – ${text[o] || ''}`).join(' · ') : 'sve je savladano'}</dd>
          {st.inconsistent?.length > 0 && (
            <>
              <dt>Proveriti</dt>
              <dd>{st.inconsistent.map((x) => `${x.outcome} savladan bez ${list(x.missing)}`).join(' · ')} (moguće pogađanje)</dd>
            </>
          )}
        </dl>
      )}
    </section>
  )
}
