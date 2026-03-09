const API_BASE = ''

export async function fetchReadings({ fermentorId = null, metric = null, limit = 500 } = {}) {
  const params = new URLSearchParams()
  if (fermentorId) params.set('fermentor_id', fermentorId)
  if (metric) params.set('metric', metric)
  params.set('limit', String(limit))
  const res = await fetch(`${API_BASE}/api/readings?${params}`)
  if (!res.ok) throw new Error('Failed to fetch readings')
  return res.json()
}

export function openReadingsWebSocket(onMessage) {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = window.location.host
  const wsUrl = `${protocol}//${host}/ws`
  const ws = new WebSocket(wsUrl)
  ws.onmessage = (event) => {
    try {
      const reading = JSON.parse(event.data)
      onMessage(reading)
    } catch (_) {}
  }
  return ws
}
