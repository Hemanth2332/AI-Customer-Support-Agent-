import type { AgentLog } from '../types'

type Props = {
  logs: AgentLog[]
  connected: boolean
}

export function LogsPanel({ logs, connected }: Props) {
  return (
    <section className="rounded-[2rem] bg-white p-5 shadow-panel">
      <div className="mb-4 flex items-center justify-between gap-4">
        <h3 className="m-0 text-lg font-semibold text-ink">Live Agent Logs</h3>
        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold ${
            connected ? 'bg-sea/15 text-sea' : 'bg-slate-200 text-slate-600'
          }`}
        >
          {connected ? 'Connected' : 'Disconnected'}
        </span>
      </div>
      <div className="space-y-3">
        {logs.map(log => (
          <article key={log.id} className="rounded-3xl bg-mist px-4 py-3">
            <div className="flex items-center justify-between gap-4">
              <strong className="text-sm text-ink">{log.step}</strong>
              <span className="text-xs uppercase tracking-[0.16em] text-slate-500">
                {log.status}
              </span>
            </div>
            <p className="mb-0 mt-2 whitespace-pre-wrap break-words text-sm leading-6 text-slate-600">
              {log.details}
            </p>
          </article>
        ))}
      </div>
    </section>
  )
}
