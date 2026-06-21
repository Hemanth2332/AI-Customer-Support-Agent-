import { useEffect, useState } from 'react'
import type { AgentLog } from '../types'
import { logsSocketUrl } from '../services/api'

export function useLogsSocket(sessionId?: string) {
  const [liveLogs, setLiveLogs] = useState<AgentLog[]>([])
  const [connected, setConnected] = useState(false)

  useEffect(() => {
    const socket = new WebSocket(logsSocketUrl())

    socket.onopen = () => {
      setConnected(true)
      socket.send('subscribe')
    }

    socket.onmessage = event => {
      const parsed = JSON.parse(event.data) as AgentLog
      if (sessionId && parsed.session_id !== sessionId) {
        return
      }
      setLiveLogs(current => {
        const existingIndex = current.findIndex(item => item.id === parsed.id)
        if (existingIndex >= 0) {
          const next = [...current]
          next[existingIndex] = parsed
          return next.slice(0, 100)
        }
        const next = [parsed, ...current]
        return next.slice(0, 100)
      })
    }

    socket.onclose = () => setConnected(false)
    socket.onerror = () => setConnected(false)

    return () => socket.close()
  }, [sessionId])

  return { liveLogs, connected }
}
