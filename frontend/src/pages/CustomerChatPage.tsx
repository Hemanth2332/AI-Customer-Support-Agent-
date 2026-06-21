import { useEffect, useState } from 'react'
import { ChatComposer } from '../components/ChatComposer'
import { ConversationView } from '../components/ConversationView'
import { DecisionCard } from '../components/DecisionCard'
import { api } from '../services/api'
import type { ChatMessage, DecisionPayload } from '../types'

const STORAGE_KEY = 'refund-agent-chat-state'

const initialAssistantMessage: ChatMessage = {
  role: 'assistant',
  message:
    "I can help with refund requests. Tell me what happened, and I'll collect the account details I need.",
  timestamp: new Date().toISOString(),
}

type PersistedChatState = {
  sessionId: string
  messages: ChatMessage[]
  decision: DecisionPayload | null
  currentStep: string
  error: string | null
}

function buildInitialState(): PersistedChatState {
  if (typeof window !== 'undefined') {
    const raw = window.localStorage.getItem(STORAGE_KEY)
    if (raw) {
      try {
        const parsed = JSON.parse(raw) as PersistedChatState
        if (parsed.sessionId && Array.isArray(parsed.messages) && parsed.messages.length > 0) {
          return parsed
        }
      } catch {
        window.localStorage.removeItem(STORAGE_KEY)
      }
    }
  }

  return {
    sessionId: crypto.randomUUID(),
    messages: [initialAssistantMessage],
    decision: null,
    currentStep: 'Waiting for customer',
    error: null,
  }
}

export function CustomerChatPage() {
  const [persistedState, setPersistedState] = useState<PersistedChatState>(() => buildInitialState())
  const [typing, setTyping] = useState(false)

  useEffect(() => {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(persistedState))
  }, [persistedState])

  async function handleSend(message: string) {
    setPersistedState(current => ({
      ...current,
      error: null,
      messages: [
        ...current.messages,
        {
          role: 'user',
          message,
          timestamp: new Date().toISOString(),
        },
      ],
    }))
    setTyping(true)
    try {
      const response = await api.sendChat(persistedState.sessionId, message)
      setPersistedState(current => ({
        ...current,
        messages: response.messages,
        decision: response.decision ?? null,
        currentStep: response.current_step,
        error: null,
      }))
    } catch (err) {
      const nextError =
        err instanceof Error ? err.message : 'Something went wrong while sending the message.'
      setPersistedState(current => ({
        ...current,
        error: nextError,
        messages: [
          ...current.messages,
          {
            role: 'assistant',
            message:
              'I hit a problem while processing that request. Please check the backend logs and try again.',
            timestamp: new Date().toISOString(),
          },
        ],
      }))
    } finally {
      setTyping(false)
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[1.35fr_0.9fr]">
      <section className="space-y-6">
        <div className="rounded-[2rem] bg-hero-glow bg-white/75 p-8 shadow-panel">
          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.22em] text-sea">
            Customer Portal
          </p>
          <h1 className="m-0 text-4xl font-semibold tracking-tight text-ink">
            Policy-grounded refunds without hand-wavy answers.
          </h1>
          <p className="mb-0 mt-4 max-w-2xl text-sm leading-7 text-slate-600">
            The agent gathers account details, checks authoritative order data, loads the
            markdown refund policy, and explains the final decision without inventing exceptions.
          </p>
        </div>
        {persistedState.error ? (
          <div className="rounded-3xl border border-coral/30 bg-coral/10 px-4 py-3 text-sm text-coral">
            {persistedState.error}
          </div>
        ) : null}
        <ConversationView messages={persistedState.messages} typing={typing} />
        <ChatComposer disabled={typing} onSend={handleSend} />
      </section>

      <aside className="space-y-6">
        <section className="rounded-[2rem] bg-white p-5 shadow-panel">
          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.22em] text-slate-500">
            Workflow
          </p>
          <h2 className="m-0 text-2xl font-semibold text-ink">{persistedState.currentStep}</h2>
        </section>
        <DecisionCard decision={persistedState.decision} />
      </aside>
    </div>
  )
}
