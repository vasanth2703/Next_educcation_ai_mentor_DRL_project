import React, { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

const BACKEND = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

export default function LearningCurve({ studentId, topic }: { studentId: string, topic: string }) {
  const [data, setData] = useState<any[]>([])
  useEffect(() => {
    const f = async () => {
      const r = await fetch(`${BACKEND}/api/learning_curve?student_id=${studentId}&topic=${topic}`)
      const j = await r.json()
      setData(j.points || [])
    }
    f()
    const t = setInterval(f, 3000)
    return () => clearInterval(t)
  }, [studentId, topic])

  return (
    <div style={{ border:'1px solid #e5e7eb', borderRadius:12, padding:16, marginBottom:16 }}>
      <h3>Learning Curve ({topic})</h3>
      <div style={{ width: '100%', height: 260 }}>
        <ResponsiveContainer>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="step" />
            <YAxis domain={[0,1]} />
            <Tooltip />
            <Line type="monotone" dataKey="accuracy_ma" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
