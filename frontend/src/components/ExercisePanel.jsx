import { useState, useEffect } from 'react'
import CodeEditor from './CodeEditor'
import OutputPanel from './OutputPanel'
import { useValidate, useExecute } from '../api/hooks'

export default function ExercisePanel({ exercise, prelude, onComplete, nextLesson, onNext }) {
  const [code, setCode] = useState('')
  const { validation, loading: validating, validate, clearValidation } = useValidate()
  const { result, loading: executing, run, clearResult } = useExecute()

  useEffect(() => {
    if (validation?.passed) onComplete?.()
  }, [validation])

  async function handleSubmit() {
    if (!code.trim()) return
    // Run both in parallel: grade the answer AND produce visible output
    await Promise.all([
      validate(code, exercise.test_fn, prelude),
      run(code, prelude),
    ])
  }

  function handleCodeChange(val) {
    setCode(val)
    if (validation) clearValidation()
    if (result) clearResult()
  }

  const loading = validating || executing

  return (
    <div className="border border-[#30363d] rounded-md overflow-hidden">
      {/* Header */}
      <div className="px-4 py-3 bg-[#161b22] border-b border-[#30363d]">
        <span className="text-xs font-semibold uppercase tracking-wider text-[#f78166]">Exercise</span>
      </div>

      {/* Prompt */}
      <div className="px-4 py-3 bg-[#0d1117] text-[#c9d1d9] text-sm leading-relaxed border-b border-[#30363d]">
        {exercise.prompt}
      </div>

      {/* Editor */}
      <div className="p-3 bg-[#0d1117]">
        <CodeEditor
          value={code}
          onChange={handleCodeChange}
          onRun={handleSubmit}
        />
      </div>

      {/* Actions + pass/fail feedback */}
      <div className="px-4 py-3 bg-[#161b22] border-t border-[#30363d] flex items-center gap-3 flex-wrap">
        <button
          onClick={handleSubmit}
          disabled={loading || !code.trim()}
          className="px-4 py-1.5 bg-[#238636] hover:bg-[#2ea043] disabled:opacity-50 disabled:cursor-not-allowed text-white text-sm font-medium rounded-md transition-colors"
        >
          {loading ? 'Running…' : 'Submit'}
        </button>

        {validation && (
          <span className={`text-sm font-medium ${validation.passed ? 'text-[#3fb950]' : 'text-[#f85149]'}`}>
            {validation.passed ? '✓ ' : '✗ '}{validation.message}
          </span>
        )}

        {validation?.passed && nextLesson && (
          <button
            onClick={onNext}
            className="ml-auto px-4 py-1.5 bg-[#388bfd] hover:bg-[#58a6ff] text-white text-sm font-medium rounded-md transition-colors"
          >
            Next Lesson →
          </button>
        )}
      </div>

      {/* Output — always shown after submit so student sees what their code produced */}
      {(result || loading) && (
        <div className="border-t border-[#30363d]">
          <OutputPanel result={result} loading={loading} />
        </div>
      )}
    </div>
  )
}
