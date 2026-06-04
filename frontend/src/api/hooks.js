import { useState, useCallback, useEffect } from 'react'
import { executeCode, validateExercise } from './client'

const STORAGE_KEY = 'pandas-platform-progress'

export function useExecute() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const run = useCallback(async (code, prelude = '') => {
    setLoading(true)
    try {
      const data = await executeCode(code, prelude)
      setResult(data)
    } catch (err) {
      setResult({ stdout: '', table: null, error: err.message })
    } finally {
      setLoading(false)
    }
  }, [])

  return { result, loading, run, clearResult: () => setResult(null) }
}

export function useValidate() {
  const [validation, setValidation] = useState(null)
  const [loading, setLoading] = useState(false)

  const validate = useCallback(async (code, testFn, prelude = '') => {
    setLoading(true)
    try {
      const data = await validateExercise(code, testFn, prelude)
      setValidation(data)
    } catch (err) {
      setValidation({ passed: false, message: err.message })
    } finally {
      setLoading(false)
    }
  }, [])

  return { validation, loading, validate, clearValidation: () => setValidation(null) }
}

export function useProgress() {
  const [completed, setCompleted] = useState(() => {
    try {
      return new Set(JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]'))
    } catch {
      return new Set()
    }
  })

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify([...completed]))
  }, [completed])

  const markComplete = useCallback((lessonId) => {
    setCompleted(prev => new Set([...prev, lessonId]))
  }, [])

  const isComplete = useCallback((lessonId) => completed.has(lessonId), [completed])

  return { completed, markComplete, isComplete }
}
