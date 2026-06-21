import clsx from 'clsx'
import type { DecisionPayload } from '../types'

type Props = {
  decision?: DecisionPayload | null
}

export function DecisionCard({ decision }: Props) {
  if (!decision) {
    return (
      <section className="rounded-[2rem] border border-dashed border-slate-300 bg-white/70 p-5 text-sm text-slate-500">
        No decision yet. Once the refund validator completes, the result will appear here.
      </section>
    )
  }

  return (
    <section className="rounded-[2rem] bg-white p-5 shadow-panel">
      <div className="flex items-center justify-between gap-4">
        <h3 className="m-0 text-lg font-semibold text-ink">Decision</h3>
        <span
          className={clsx(
            'rounded-full px-3 py-1 text-xs font-semibold',
            decision.status === 'APPROVED'
              ? 'bg-sea/15 text-sea'
              : 'bg-coral/15 text-coral',
          )}
        >
          {decision.status}
        </span>
      </div>
      <p className="mt-3 text-sm leading-6 text-slate-600">{decision.reason}</p>
      <div className="mt-4 space-y-2">
        {decision.policy_rules.map(rule => (
          <div key={rule} className="rounded-2xl bg-mist px-3 py-2 text-sm text-ink">
            {rule}
          </div>
        ))}
      </div>
      {decision.refund_id ? (
        <p className="mt-4 text-xs font-medium uppercase tracking-[0.2em] text-slate-500">
          Refund ID: {decision.refund_id}
        </p>
      ) : null}
    </section>
  )
}
