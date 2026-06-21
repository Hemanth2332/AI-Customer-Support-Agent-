import { FormEvent, useState } from 'react'

type Props = {
  disabled?: boolean
  onSend: (message: string) => Promise<void>
}

export function ChatComposer({ disabled, onSend }: Props) {
  const [value, setValue] = useState('')

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const next = value.trim()
    if (!next) return
    setValue('')
    await onSend(next)
  }

  return (
    <form onSubmit={handleSubmit} className="flex gap-3 rounded-3xl bg-white p-3 shadow-panel">
      <input
        value={value}
        onChange={event => setValue(event.target.value)}
        placeholder="Ask for a refund, share an email, or provide an order ID..."
        className="flex-1 rounded-2xl border border-slate-200 px-4 py-3 text-sm outline-none transition focus:border-sea"
      />
      <button
        type="submit"
        disabled={disabled}
        className="rounded-2xl bg-ink px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-50"
      >
        Send
      </button>
    </form>
  )
}
