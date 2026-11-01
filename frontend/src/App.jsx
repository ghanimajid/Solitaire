import { useEffect, useRef, useState } from 'react'

const W = 100, H = 136
const SYM = { Hearts: '♥', Diamonds: '♦', Clubs: '♣', Spades: '♠' }
const src = c => (c.faceUp ? `/cards/card${c.suit}${c.label}.png` : '/cards/cardBack_red4.png')
const fmt = t => String(Math.floor(t / 60)).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0')
const HINT_FROM = 'ring-4 ring-yellow-400 animate-pulse'

async function call(path, body, method = 'POST') {
  const r = await fetch('/api/' + path, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: method === 'POST' ? JSON.stringify(body ?? {}) : undefined,
  })
  return r.json()
}

function Card({ c, style, ring = '', canDrag, onDragStart, onClick }) {
  return (
    <img src={src(c)} draggable={!!canDrag} onDragStart={onDragStart} onClick={onClick}
      style={{ width: W, height: H, ...style }}
      className={`rounded-lg drop-shadow-md select-none ${canDrag ? 'cursor-grab' : ''} ${ring}`} />
  )
}

const Slot = ({ text }) => (
  <div style={{ width: W, height: H }}
    className="absolute inset-0 rounded-lg border-2 border-white/25 flex items-center justify-center text-white/40 text-5xl">
    {text}
  </div>
)

const Btn = p => (
  <button {...p} className="px-3 py-1.5 rounded-lg bg-white/15 hover:bg-white/25 text-white text-sm font-medium disabled:opacity-40 disabled:hover:bg-white/15" />
)

function Modal({ title, children, onClose }) {
  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={onClose}>
      <div onClick={e => e.stopPropagation()}
        className="bg-slate-800 text-white rounded-2xl p-8 text-center space-y-4 shadow-2xl max-h-[90vh] overflow-y-auto">
        <h2 className="text-3xl font-bold">{title}</h2>
        {children}
        {onClose && <Btn onClick={onClose}>Close</Btn>}
      </div>
    </div>
  )
}

function StatsModal({ st, onClose }) {
  const dash = (v, f = x => x) => (v ? f(v) : '—')
  return (
    <Modal title="Statistics" onClose={onClose}>
      <p>
        Played <b>{st.played}</b> · Won <b>{st.won}</b> · Win rate <b>{st.winRate}%</b> ·
        Avg win time <b>{dash(st.avgWinTime, fmt)}</b>
      </p>
      <table className="mx-auto text-sm">
        <thead className="text-white/60">
          <tr><th className="px-3">Mode</th><th className="px-3">Best score</th><th className="px-3">Best time</th><th className="px-3">Fewest moves</th></tr>
        </thead>
        <tbody>
          {[['Draw 1', st.modes.draw1], ['Draw 3', st.modes.draw3]].map(([name, m]) => (
            <tr key={name}>
              <td className="px-3 py-1">{name}</td>
              <td className="px-3">{dash(m.bestScore)}</td>
              <td className="px-3">{dash(m.bestTime, fmt)}</td>
              <td className="px-3">{dash(m.fewestMoves)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <h3 className="text-xl font-semibold pt-2">Leaderboard</h3>
      {st.leaderboard.length === 0 ? (
        <p className="text-white/60 text-sm">No wins yet. Win a game to get on the board.</p>
      ) : (
        <table className="mx-auto text-sm">
          <thead className="text-white/60">
            <tr><th className="px-3">#</th><th className="px-3">Score</th><th className="px-3">Time</th><th className="px-3">Moves</th><th className="px-3">Mode</th><th className="px-3">Deal</th></tr>
          </thead>
          <tbody>
            {st.leaderboard.map((e, i) => (
              <tr key={i}>
                <td className="px-3 py-0.5">{i + 1}</td>
                <td className="px-3">{e.score}</td>
                <td className="px-3">{fmt(e.elapsed)}</td>
                <td className="px-3">{e.moves}</td>
                <td className="px-3">Draw {e.drawCount}</td>
                <td className="px-3 text-white/60">#{e.seed}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Modal>
  )
}

export default function App() {
  const [s, setS] = useState(null)
  const [msg, setMsg] = useState('')
  const [hint, setHint] = useState(null)
  const [stats, setStats] = useState(null)
  const drag = useRef(null)

  const act = async (path, body) => {
    const r = await call(path, body)
    if (r.state) setS(r.state)
    setMsg(r.message || '')
    setHint(null)
  }
  const getHint = async () => {
    const r = await call('hint', null, 'GET')
    setMsg(r.message || '')
    setHint(r.hint ?? null)
  }
  const openStats = async () => setStats(await call('stats', null, 'GET'))
  const drop = to => e => {
    e.preventDefault()
    if (drag.current) act('move', { from: drag.current, to })
    drag.current = null
  }
  const over = e => e.preventDefault()

  useEffect(() => { call('state', null, 'GET').then(r => setS(r.state)) }, [])

  useEffect(() => {                                   // one tick per second
    if (!s || s.won || s.stuck) return
    const t = setInterval(async () => {
      const r = await call('tick', { seconds: 1 })
      setS(p => p && { ...p, elapsed: r.elapsed })
    }, 1000)
    return () => clearInterval(t)
  }, [s?.won, s?.stuck])

  if (!s) return <p className="text-white p-8">Loading… (is the Flask server running?)</p>

  const hintFrom = (type, i, k) =>
    hint?.from?.type === type && (i === undefined || (hint.from.index === i && k >= hint.from.cardIndex))

  return (
    <div className="min-h-screen p-4 text-white">
      {/* header */}
      <div className="max-w-5xl mx-auto flex flex-wrap items-center gap-3 bg-black/30 rounded-xl px-4 py-2 mb-2">
        <b className="text-lg mr-auto">♠ Solitaire</b>
        <span>Score <b>{s.score}</b></span>
        <span>⏱ <b>{fmt(s.elapsed)}</b></span>
        <span>Moves <b>{s.moves}</b></span>
        <Btn onClick={getHint}>Hint</Btn>
        <Btn onClick={() => act('undo')} disabled={!s.canUndo}>Undo</Btn>
        <Btn onClick={() => act('redo')} disabled={!s.canRedo}>Redo</Btn>
        {s.canAutoComplete && <Btn onClick={() => act('auto-complete')}>Auto-complete</Btn>}
        <select value={s.drawCount} onChange={e => act('new-game', { drawCount: +e.target.value })}
          className="bg-white/15 rounded-lg px-2 py-1.5 text-sm">
          <option className="text-black" value={1}>Draw 1</option>
          <option className="text-black" value={3}>Draw 3</option>
        </select>
        <Btn onClick={openStats}>Stats</Btn>
        <Btn onClick={() => act('new-game', {})}>New game</Btn>
      </div>
      <p className="max-w-5xl mx-auto h-6 text-yellow-200 text-sm">{msg}</p>

      <div className="max-w-5xl mx-auto">
        {/* top row */}
        <div className="flex gap-4 mb-8">
          <div className="relative cursor-pointer" style={{ width: W, height: H }} onClick={() => act('draw')}>
            {s.stock.count > 0
              ? <Card c={{ faceUp: false }} ring={hintFrom('stock') ? HINT_FROM : ''} />
              : <Slot text={s.stock.canRecycle ? '↻' : ''} />}
          </div>
          <div className="relative" style={{ width: W + 44, height: H }}>
            {s.waste.visible.map((c, k, a) => {
              const top = k === a.length - 1
              return (
                <Card key={c.id} c={c} style={{ position: 'absolute', left: k * 22 }} canDrag={top}
                  ring={top && hintFrom('waste') ? HINT_FROM : ''}
                  onDragStart={() => (drag.current = { type: 'waste' })}
                  onClick={() => top && act('auto-move', { from: { type: 'waste' } })} />
              )
            })}
          </div>
          <div className="flex-1" />
          {s.foundation.map(f => (
            <div key={f.suit} onDragOver={over} onDrop={drop({ type: 'foundation', suit: f.suit })}
              className={`relative rounded-lg ${hint?.to?.type === 'foundation' && hint.to.suit === f.suit ? 'ring-4 ring-green-400' : ''}`}
              style={{ width: W, height: H }}>
              <Slot text={SYM[f.suit]} />
              {f.top && (
                <Card c={f.top} style={{ position: 'absolute', inset: 0 }} canDrag
                  onDragStart={() => (drag.current = { type: 'foundation', suit: f.suit })} />
              )}
            </div>
          ))}
        </div>

        {/* tableau */}
        <div className="flex justify-between">
          {s.tableau.map((pile, i) => {
            let y = 0
            const tops = pile.map(c => { const t = y; y += c.faceUp ? 30 : 14; return t })
            const height = pile.length ? tops[tops.length - 1] + H : H
            const target = hint?.to?.type === 'tableau' && hint.to.index === i
            return (
              <div key={i} onDragOver={over} onDrop={drop({ type: 'tableau', index: i })}
                className={`relative rounded-lg ${target ? 'ring-4 ring-green-400' : ''}`}
                style={{ width: W, height: Math.max(height, 300) }}>
                {!pile.length && <Slot />}
                {pile.map((c, k) => (
                  <Card key={c.id} c={c} style={{ position: 'absolute', top: tops[k], left: 0 }}
                    canDrag={c.faceUp}
                    ring={hintFrom('tableau', i, k) ? HINT_FROM : ''}
                    onDragStart={() => (drag.current = { type: 'tableau', index: i, cardIndex: k })}
                    onClick={() => c.faceUp && act('auto-move', { from: { type: 'tableau', index: i, cardIndex: k } })} />
                ))}
              </div>
            )
          })}
        </div>
      </div>

      {s.won && (
        <Modal title="🎉 You won!">
          <p>Score <b>{s.finalScore}</b> · Time <b>{fmt(s.elapsed)}</b> · Moves <b>{s.moves}</b></p>
          <div className="flex gap-2 justify-center">
            <Btn onClick={openStats}>Stats</Btn>
            <Btn onClick={() => act('new-game', {})}>Play again</Btn>
          </div>
        </Modal>
      )}
      {s.stuck && !s.won && (
        <Modal title="Game over">
          <p className="text-white/70">No move can make further progress. Undo to try another path, or start over.</p>
          <div className="flex gap-2 justify-center">
            <Btn onClick={() => act('undo')} disabled={!s.canUndo}>Undo</Btn>
            <Btn onClick={() => act('new-game', { restart: true })}>Retry this deal</Btn>
            <Btn onClick={() => act('new-game', {})}>New game</Btn>
          </div>
        </Modal>
      )}
      {stats && <StatsModal st={stats} onClose={() => setStats(null)} />}
    </div>
  )
}