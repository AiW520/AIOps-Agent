const API_BASE = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '')

export function analyzeLogSSE(content, onEvent, onError, onDone) {
  const controller = new AbortController()

  fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content }),
    signal: controller.signal,
  })
    .then(async (response) => {
      if (!response.ok) {
        onError(new Error(`HTTP ${response.status}`))
        return
      }
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              onEvent(data)
            } catch (e) {
              // skip malformed lines
            }
          }
        }
      }
    })
    .catch((err) => {
      if (err.name !== 'AbortError') onError(err)
    })
    .finally(() => onDone())

  return controller
}

export function uploadLogFileSSE(file, onEvent, onError, onDone) {
  const controller = new AbortController()
  const formData = new FormData()
  formData.append('file', file)

  fetch(`${API_BASE}/analyze/upload`, {
    method: 'POST',
    body: formData,
    signal: controller.signal,
  })
    .then(async (response) => {
      if (!response.ok) {
        onError(new Error(`HTTP ${response.status}`))
        return
      }
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              onEvent(data)
            } catch (e) {
              // skip malformed lines
            }
          }
        }
      }
    })
    .catch((err) => {
      if (err.name !== 'AbortError') onError(err)
    })
    .finally(() => onDone())

  return controller
}

export async function executeCommand(sessionId, command, target = 'shell') {
  const res = await fetch(`${API_BASE}/execute`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, command, target }),
  })
  return res.json()
}

export async function getMonitorData() {
  const res = await fetch(`${API_BASE}/monitor`)
  return res.json()
}

export async function getHistory() {
  const res = await fetch(`${API_BASE}/history`)
  return res.json()
}

export async function getHistoryDetail(sessionId) {
  const res = await fetch(`${API_BASE}/history/${sessionId}`)
  return res.json()
}

export async function getDockerContainers() {
  const res = await fetch(`${API_BASE}/docker/containers`)
  return res.json()
}

export async function getDockerLogs(containerName, tail = 100) {
  const res = await fetch(`${API_BASE}/docker/logs/${encodeURIComponent(containerName)}?tail=${tail}`)
  return res.json()
}

export async function restartDockerContainer(containerName) {
  const res = await fetch(`${API_BASE}/docker/restart/${encodeURIComponent(containerName)}`, {
    method: 'POST',
  })
  return res.json()
}
