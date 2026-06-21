import clsx from 'clsx'
import type { ChatMessage } from '../types'

type Props = {
  messages: ChatMessage[]
  typing?: boolean
}

export function ConversationView({ messages, typing }: Props) {
  return (
    <div className="space-y-4 rounded-[2rem] bg-white/90 p-6 shadow-panel">
      {messages.map((message, index) => (
        <article
          key={`${message.timestamp}-${index}`}
          className={clsx(
            'max-w-[85%] rounded-3xl px-4 py-3 text-sm leading-6',
            message.role === 'user'
              ? 'ml-auto bg-ink text-white'
              : 'bg-mist text-ink',
          )}
        >
          <p className="m-0 whitespace-pre-wrap">{message.message}</p>
        </article>
      ))}
      {typing ? (
        <div className="w-fit rounded-3xl bg-mist px-4 py-3 text-sm text-slate-500">
          Agent is reviewing policy and order data...
        </div>
      ) : null}
    </div>
  )
}
