export const API_BASE = ''   // 同源（前端页面与 API 由同一个 FastAPI 提供）

async function j(url, opts) {
  const r = await fetch(API_BASE + url, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  })
  if (!r.ok) {
    let t = ''
    try {
      t = await r.text()
    } catch (e) {}
    throw new Error(r.status + ' ' + t.slice(0, 120))
  }
  return r.json()
}

export function listRequests(status) {
  if (!status) return j('/api/requests')
  const q = new URLSearchParams({ status })
  return j('/api/requests?' + q.toString())
}

export function createRequest(body) {
  return j('/api/requests', { method: 'POST', body: JSON.stringify(body) })
}

export function updateStatus(id, status) {
  return j('/api/requests/' + id, { method: 'PATCH', body: JSON.stringify({ status }) })
}
