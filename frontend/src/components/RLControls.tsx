import React, { useState } from 'react'

const BACKEND = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

export default function RLControls() {
  const [theta, setTheta] = useState(0.0)
  const [difficulty, setDifficulty] = useState(3)
  const [p, setP] = useState(0.5)
  const [next, setNext] = useState<number | null>(null)

  async function decide() {
    const r = await fetch(`${BACKEND}/api/rl_action`, {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({
        student_id: 'demo',
        topic: 'calculus',
        context: { theta: parseFloat(String(theta)), difficulty, p_correct: parseFloat(String(p)) }
      })
    })
    const j = await r.json()
    setNext(j.difficulty)
  }

  return (
    <div style={{ border:'1px solid #e5e7eb', borderRadius:12, padding:16, marginBottom:16 }}>
      <h3>RL Difficulty Adaptation (Bandit)</h3>
      <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:8 }}>
        <label>θ (ability)<input type="number" step="0.1" value={theta} onChange={e=>setTheta(parseFloat(e.target.value||'0'))} /></label>
        <label>Current difficulty<input type="number" min={1} max={5} value={difficulty} onChange={e=>setDifficulty(parseInt(e.target.value||'3'))} /></label>
        <label>P(correct)<input type="number" step="0.05" value={p} onChange={e=>setP(parseFloat(e.target.value||'0.5'))} /></label>
      </div>
      <button onClick={decide} style={{ marginTop:8 }}>Select Next Difficulty</button>
      {next && <div style={{ marginTop:8 }}>Next difficulty: <b>{next}</b></div>}
    </div>
  )
}
