const BASE = '/api'

async function post(path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`API error ${res.status}`)
  return res.json()
}

async function get(path) {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) throw new Error(`API error ${res.status}`)
  return res.json()
}

export async function executeCode(code, prelude = '') {
  return post('/execute', { code, prelude })
}

export async function validateExercise(code, test_fn, prelude = '') {
  return post('/validate', { code, test_fn, prelude })
}

export async function fetchLesson(id) {
  return get(`/lessons/${id}`)
}
