import { useQuery } from '@tanstack/react-query'
import { LogsPanel } from '../components/LogsPanel'
import { api } from '../services/api'
import { useLogsSocket } from '../hooks/useLogsSocket'

export function AdminDashboardPage() {
  const { data: customers = [] } = useQuery({
    queryKey: ['customers'],
    queryFn: api.getCustomers,
  })
  const { data: orders = [] } = useQuery({
    queryKey: ['orders'],
    queryFn: api.getOrders,
  })
  const { data: initialLogs = [] } = useQuery({
    queryKey: ['logs'],
    queryFn: () => api.getLogs(),
  })
  const { liveLogs, connected } = useLogsSocket()
  const logs = liveLogs.length ? liveLogs : initialLogs

  return (
    <div className="space-y-6">
      <section className="grid gap-4 md:grid-cols-3">
        <div className="rounded-[2rem] bg-white p-5 shadow-panel">
          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-slate-500">
            Customers
          </p>
          <h2 className="m-0 text-3xl font-semibold text-ink">{customers.length}</h2>
        </div>
        <div className="rounded-[2rem] bg-white p-5 shadow-panel">
          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-slate-500">
            Orders
          </p>
          <h2 className="m-0 text-3xl font-semibold text-ink">{orders.length}</h2>
        </div>
        <div className="rounded-[2rem] bg-white p-5 shadow-panel">
          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-slate-500">
            Streaming
          </p>
          <h2 className="m-0 text-3xl font-semibold text-ink">{connected ? 'Live' : 'Idle'}</h2>
        </div>
      </section>

      <section className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
        <div className="rounded-[2rem] bg-white p-5 shadow-panel">
          <div className="mb-4">
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-sea">
              CRM Snapshot
            </p>
            <h2 className="m-0 text-2xl font-semibold text-ink">Customer Accounts</h2>
          </div>
          <div className="space-y-3">
            {customers.slice(0, 8).map(customer => (
              <article key={customer.id} className="rounded-3xl bg-mist px-4 py-3">
                <div className="flex items-center justify-between gap-4">
                  <strong className="text-sm text-ink">{customer.full_name}</strong>
                  <span className="text-xs uppercase tracking-[0.16em] text-slate-500">
                    {customer.membership_level}
                  </span>
                </div>
                <p className="mb-0 mt-2 text-sm text-slate-600">{customer.email}</p>
              </article>
            ))}
          </div>
        </div>

        <div className="space-y-6">
          <div className="rounded-[2rem] bg-white p-5 shadow-panel">
            <div className="mb-4">
              <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-coral">
                Order Feed
              </p>
              <h2 className="m-0 text-2xl font-semibold text-ink">Latest Orders</h2>
            </div>
            <div className="space-y-3">
              {orders.slice(0, 6).map(order => (
                <article key={order.id} className="rounded-3xl bg-mist px-4 py-3">
                  <div className="flex items-center justify-between gap-4">
                    <strong className="text-sm text-ink">{order.order_id}</strong>
                    <span className="text-xs uppercase tracking-[0.16em] text-slate-500">
                      {order.order_status}
                    </span>
                  </div>
                  <p className="mb-0 mt-2 text-sm text-slate-600">
                    {order.product_name} • {order.product_type} • ${order.price.toFixed(2)}
                  </p>
                </article>
              ))}
            </div>
          </div>
          <LogsPanel logs={logs} connected={connected} />
        </div>
      </section>
    </div>
  )
}
