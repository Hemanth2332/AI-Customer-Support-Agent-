export type ChatMessage = {
  role: 'user' | 'assistant'
  message: string
  timestamp: string
}

export type DecisionPayload = {
  status: string
  reason: string
  policy_rules: string[]
  refund_id?: string | null
  order_id?: string | null
  customer_email?: string | null
}

export type ChatResponse = {
  session_id: string
  reply: string
  decision?: DecisionPayload | null
  current_step: string
  messages: ChatMessage[]
}

export type AgentLog = {
  id: number
  session_id: string
  step: string
  tool_name?: string | null
  status: string
  details: string
  timestamp: string
}

export type Customer = {
  id: number
  customer_id: string
  full_name: string
  email: string
  phone: string
  membership_level: string
  created_at: string
}

export type Order = {
  id: number
  order_id: string
  customer_id: number
  product_name: string
  product_type: string
  quantity: number
  price: number
  purchase_date: string
  delivery_date?: string | null
  order_status: string
  damaged: boolean
  refunded: boolean
}
