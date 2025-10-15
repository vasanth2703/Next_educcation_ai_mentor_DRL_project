import React, { useState } from 'react'

const BACKEND = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

export default function SimulatorPanel({ studentId, topic }: { studentId: string, topic: string }) {
  const [difficulty, setDifficulty] = useState(3)
  const [running, setRunning] = useState(false)

  async function stepOnce() {
    const gen = await fetch(`${BACKEND}/api/generate_question`, {
      method: 'POST',
      headers: { 'Content-Type':'application/json' },
      body: JSON.stringify({ topic, difficulty, num_options: 4 })
    })
    const q = await gen.json()
    const pick = Math.floor(Math.random()*4)
    await fetch(`${BACKEND}/api/submit_answer`, {
      method: 'POST',
      headers: { 'Content-Type':'application/json' },
      body: JSON.stringify({ student_id: studentId, question_id: q.id, selected_index: pick })
    }).then(r=>r.json()).then(j => setDifficulty(j.next_difficulty))
  }

  async function loop() {
    setRunning(true)
    for (let i=0;i<5;i++){
      await stepOnce()
      await new Promise(res=>setTimeout(res, 800))
    }
    setRunning(false)
  }

  return (
    <div style={{ border:'1px solid #e5e7eb', borderRadius:12, padding:16 }}>
      <h3>Student Simulator</h3>
      <p>Difficulty (auto-adapts): <b>{difficulty}</b></p>
      <button onClick={stepOnce}>Step</button>
      <button onClick={loop} disabled={running} style={{ marginLeft:8 }}>Run 5 steps</button>
    </div>
  )
}
