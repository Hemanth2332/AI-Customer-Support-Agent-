import type { AgentLog, ChatResponse, Customer, Order } from '../types'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
    },
    ...init,
  })

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`)
  }

  return response.json() as Promise<T>
}

export const api = {
  getCustomers: () => request<Customer[]>('/customers'),
  getOrders: () => request<Order[]>('/orders'),
  getLogs: (sessionId?: string) =>
    request<AgentLog[]>(sessionId ? `/logs?session_id=${encodeURIComponent(sessionId)}` : '/logs'),
  sendChat: (sessionId: string, message: string) =>
    request<ChatResponse>('/chat', {
      method: 'POST',
      body: JSON.stringify({ session_id: sessionId, message }),
    }),
}

export function logsSocketUrl() {
  return API_URL.replace(/^http/, 'ws') + '/ws/logs'
}
