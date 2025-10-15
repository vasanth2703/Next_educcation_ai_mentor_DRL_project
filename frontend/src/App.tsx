import React, { useEffect, useState } from 'react'
import QuestionPanel from './components/QuestionPanel'
import LearningCurve from './components/LearningCurve'
import RLControls from './components/RLControls'
import SimulatorPanel from './components/SimulatorPanel'

export default function App() {
  const [studentId, setStudentId] = useState<string>(() => {
    return localStorage.getItem('student_id') || crypto.randomUUID()
  })
  useEffect(() => {
    localStorage.setItem('student_id', studentId)
  }, [studentId])

  return (
    <div style={{ fontFamily: 'Inter, system-ui', maxWidth: 1100, margin: '24px auto', padding: 16 }}>
      <h1>Next-Gen Education AI Mentor</h1>
      <p style={{opacity:0.7}}>Local-first demo (Ollama + Supabase + RL)</p>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <div>
          <QuestionPanel studentId={studentId} />
          <RLControls />
        </div>
        <div>
          <LearningCurve studentId={studentId} topic="calculus" />
          <SimulatorPanel studentId={studentId} topic="calculus" />
        </div>
      </div>
    </div>
  )
}
