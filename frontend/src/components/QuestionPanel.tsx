import React, { useState } from 'react'

const BACKEND = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

export default function QuestionPanel({ studentId }: { studentId: string }) {
  const [topic, setTopic] = useState('calculus')
  const [difficulty, setDifficulty] = useState(3)
  const [question, setQuestion] = useState<any | null>(null)
  const [selected, setSelected] = useState<number | null>(null)
  const [status, setStatus] = useState<string>('')

  async function gen() {
    setStatus('Generating...')
    setSelected(null)
    const r = await fetch(`${BACKEND}/api/generate_question`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic, difficulty, num_options: 4, style: 'mcq' })
    })
    const data = await r.json()
    setQuestion(data)
    setStatus('')
  }

  async function submit() {
    if (!question) return
    setStatus('Submitting...')
    const r = await fetch(`${BACKEND}/api/submit_answer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_id: studentId,
        question_id: question.id,
        selected_index: selected
      })
    })
    const data = await r.json()
    setStatus(`Correct: ${data.correct} | Next diff: ${data.next_difficulty} | θ=${data.updated_theta.toFixed(2)}`)
    setDifficulty(data.next_difficulty)
  }

  return (
    <div style={{ border:'1px solid #e5e7eb', borderRadius:12, padding:16, marginBottom:16 }}>
      <h3>LLM Question Generator</h3>
      <div style={{ display:'flex', gap:8, alignItems:'center' }}>
        <label>Topic</label>
        <input value={topic} onChange={e=>setTopic(e.target.value)} />
        <label>Difficulty</label>
        <input type="number" min={1} max={5} value={difficulty} onChange={e=>setDifficulty(parseInt(e.target.value||'3'))} />
        <button onClick={gen}>Generate</button>
      </div>

      {question && (
        <div style={{ marginTop:12 }}>
          <div style={{ fontWeight:600 }}>{question.text}</div>
          {question.options?.length ? (
            <ul>
              {question.options.map((opt: string, i: number) => (
                <li key={i}>
                  <label>
                    <input type="radio" name="opt" checked={selected===i} onChange={()=>setSelected(i)} />
                    {' '}{opt}
                  </label>
                </li>
              ))}
            </ul>
          ) : <pre style={{whiteSpace:'pre-wrap'}}>{question.answer}</pre>}
          <button onClick={submit} disabled={selected===null && question.options?.length}>Submit</button>
        </div>
      )}

      <div style={{ marginTop:8, opacity:0.7 }}>{status}</div>
    </div>
  )
}
