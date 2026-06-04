import { useState, useEffect, useRef } from 'react'
import { marked } from 'marked'
import { fetchLesson } from '../api/client'
import { useExecute } from '../api/hooks'
import { getNextLesson } from '../data/lessonManifest'
import CodeEditor from './CodeEditor'
import OutputPanel from './OutputPanel'
import ExercisePanel from './ExercisePanel'

export default function LessonView({ lessonId, onComplete, onNavigate }) {
  const [lesson, setLesson] = useState(null)
  const [fetchError, setFetchError] = useState(null)
  const [code, setCode] = useState('')
  const [hintIndex, setHintIndex] = useState(-1)
  const [showSolution, setShowSolution] = useState(false)
  const [exerciseDone, setExerciseDone] = useState(false)
  const { result, loading, run, clearResult } = useExecute()
  const contentRef = useRef(null)

  useEffect(() => {
    if (!lessonId) return
    setLesson(null)
    setFetchError(null)
    setCode('')
    setHintIndex(-1)
    setShowSolution(false)
    setExerciseDone(false)
    clearResult()

    fetchLesson(lessonId)
      .then(data => {
        setLesson(data)
        setCode(data.starter_code)
      })
      .catch(err => setFetchError(err.message))
  }, [lessonId])

  useEffect(() => {
    contentRef.current?.scrollTo(0, 0)
  }, [lessonId])

  if (!lessonId) return (
    <div className="flex-1 flex items-center justify-center text-[#6e7681]">
      Select a lesson from the sidebar to get started.
    </div>
  )

  if (fetchError) return (
    <div className="flex-1 flex items-center justify-center text-[#f85149]">
      Failed to load lesson: {fetchError}
    </div>
  )

  if (!lesson) return (
    <div className="flex-1 flex items-center justify-center">
      <span className="w-5 h-5 border-2 border-[#388bfd] border-t-transparent rounded-full animate-spin" />
    </div>
  )

  const nextLesson = getNextLesson(lessonId)
  const trackColors = { foundations: '#3fb950', intermediate: '#f78166', advanced: '#d2a8ff' }
  const trackColor = trackColors[lesson.track] || '#8b949e'

  function handleRun() {
    run(code, lesson.prelude)
  }

  function handleHint() {
    if (!lesson.hints?.length) return
    setHintIndex(prev => Math.min(prev + 1, lesson.hints.length - 1))
  }

  function handleShowSolution() {
    setCode(lesson.solution_code)
    setShowSolution(true)
    clearResult()
  }

  function handleExerciseComplete() {
    setExerciseDone(true)
    onComplete?.(lessonId)
  }

  function handleNext() {
    if (nextLesson) onNavigate?.(nextLesson.id)
  }

  return (
    <div ref={contentRef} className="flex-1 overflow-y-auto p-6 space-y-5 max-w-4xl mx-auto w-full">
      {/* Title bar */}
      <div className="flex items-center gap-3">
        <span
          className="text-xs font-semibold uppercase tracking-wider px-2 py-0.5 rounded"
          style={{ color: trackColor, background: `${trackColor}20` }}
        >
          {lesson.track}
        </span>
        <h1 className="text-xl font-semibold text-[#e6edf3]">{lesson.title}</h1>
      </div>

      {/* Explanation */}
      <div
        className="lesson-md"
        dangerouslySetInnerHTML={{ __html: marked.parse(lesson.explanation) }}
      />

      {/* Editor */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-[#8b949e] font-mono">Try it</span>
          <span className="text-[#6e7681] text-xs">Cmd+Enter to run</span>
        </div>
        <CodeEditor value={code} onChange={setCode} onRun={handleRun} />
      </div>

      {/* Actions */}
      <div className="flex items-center gap-2 flex-wrap">
        <button
          onClick={handleRun}
          disabled={loading}
          className="flex items-center gap-1.5 px-4 py-1.5 bg-[#238636] hover:bg-[#2ea043] disabled:opacity-50 text-white text-sm font-medium rounded-md transition-colors"
        >
          {loading
            ? <><span className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" /> Running…</>
            : '▶ Run Code'
          }
        </button>

        {lesson.hints?.length > 0 && (
          <button
            onClick={handleHint}
            disabled={hintIndex >= lesson.hints.length - 1}
            className="px-3 py-1.5 border border-[#30363d] text-[#8b949e] hover:text-[#c9d1d9] hover:border-[#8b949e] disabled:opacity-40 text-sm rounded-md transition-colors"
          >
            Hint {hintIndex >= 0 ? `${hintIndex + 1}/${lesson.hints.length}` : ''}
          </button>
        )}

        <button
          onClick={handleShowSolution}
          className="px-3 py-1.5 border border-[#30363d] text-[#8b949e] hover:text-[#c9d1d9] hover:border-[#8b949e] text-sm rounded-md transition-colors"
        >
          Show Solution
        </button>

        {showSolution && (
          <span className="text-[#f78166] text-xs">Solution loaded into editor</span>
        )}
      </div>

      {/* Hint text */}
      {hintIndex >= 0 && lesson.hints[hintIndex] && (
        <div className="flex items-start gap-2 bg-[#161b22] border border-[#388bfd33] rounded-md px-4 py-3 text-sm text-[#79c0ff]">
          <span className="shrink-0">💡</span>
          <span>{lesson.hints[hintIndex]}</span>
        </div>
      )}

      {/* Output */}
      <OutputPanel result={result} loading={loading} />

      {/* Exercise */}
      {lesson.exercise && (
        <ExercisePanel
          exercise={lesson.exercise}
          prelude={lesson.prelude}
          onComplete={handleExerciseComplete}
          nextLesson={nextLesson}
          onNext={handleNext}
        />
      )}

      {/* Bottom spacer */}
      <div className="h-6" />
    </div>
  )
}
