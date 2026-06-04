import { useState } from 'react'
import Sidebar from './components/Sidebar'
import LessonView from './components/LessonView'
import { useProgress } from './api/hooks'
import { ALL_LESSONS } from './data/lessonManifest'

export default function App() {
  const [currentId, setCurrentId] = useState(ALL_LESSONS[0].id)
  const { markComplete, isComplete } = useProgress()

  return (
    <div className="flex h-screen bg-[#0d1117] overflow-hidden">
      <Sidebar
        currentId={currentId}
        onSelect={setCurrentId}
        isComplete={isComplete}
      />
      <main className="flex-1 flex overflow-hidden">
        <LessonView
          lessonId={currentId}
          onComplete={markComplete}
          onNavigate={setCurrentId}
        />
      </main>
    </div>
  )
}
