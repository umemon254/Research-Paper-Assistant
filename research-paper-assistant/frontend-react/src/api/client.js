const API_BASE = 'http://localhost:8000'

async function handleResponse(resp) {
  if (!resp.ok) {
    let message = `Request failed (HTTP ${resp.status})`
    try {
      const data = await resp.json()
      if (data.error) message = data.error
    } catch {
      // response wasn't JSON, keep the generic message
    }
    throw new Error(message)
  }
  return resp.json()
}

export async function uploadFile(file) {
  const formData = new FormData()
  formData.append('file', file)
  const resp = await fetch(`${API_BASE}/upload/`, { method: 'POST', body: formData })
  return handleResponse(resp)
}

export async function uploadLink(url) {
  const resp = await fetch(`${API_BASE}/upload/link`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url }),
  })
  return handleResponse(resp)
}

export async function listPapers() {
  const resp = await fetch(`${API_BASE}/papers/`)
  return handleResponse(resp)
}

export async function getPaperDetail(paperId) {
  const resp = await fetch(`${API_BASE}/papers/${paperId}`)
  return handleResponse(resp)
}

export async function comparePapers(paperIds) {
  const resp = await fetch(`${API_BASE}/compare/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ paper_ids: paperIds }),
  })
  return handleResponse(resp)
}

export async function getClusters(paperIds) {
  const resp = await fetch(`${API_BASE}/clusters/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ paper_ids: paperIds }),
  })
  return handleResponse(resp)
}

export async function findGaps(paperIds) {
  const resp = await fetch(`${API_BASE}/gaps/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ paper_ids: paperIds }),
  })
  return handleResponse(resp)
}

export async function askQuestion(paperIds, question) {
  const resp = await fetch(`${API_BASE}/chat/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ paper_ids: paperIds, question }),
  })
  return handleResponse(resp)
}

export async function exportWord(paperIds) {
  const resp = await fetch(`${API_BASE}/export/word`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ paper_ids: paperIds }),
  })
  if (!resp.ok) return handleResponse(resp)
  return resp.blob()
}

export async function exportExcel(paperIds) {
  const resp = await fetch(`${API_BASE}/export/excel`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ paper_ids: paperIds }),
  })
  if (!resp.ok) return handleResponse(resp)
  return resp.blob()
}

export function downloadBlob(blob, filename) {
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(url)
}
