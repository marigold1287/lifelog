export interface AccountNode {
  id: number
  name: string
  type: string
  total_quantity: number
  children: AccountNode[]
}

export interface AccountSummary {
    expense: AccountNode[]
    income: AccountNode[]
    payment: AccountNode[]
    deduction: AccountNode[]
    expense_total: number
    income_total: number
    total: number
}


export interface EntryResponse {
    transaction_id: number
    transaction_type: string
    trade_date: string
    shop: string | null
    note: string | null
    account: string
    account_type: string
    holding: string
    holding_type: string
    item_name: string | null
    quantity: number
    unit_price: number | null
    memo: string | null
}

export interface KakeiboSearchQuery {
    start_date: Date | null
    end_date: Date | null
    account_id: number | null
    shop: string | null
    item_or_memo: string | null
}


export interface KakeiboSearchParams {
    start_date: string | null
    end_date: string | null
    account_id: number | null
    shop: string | null
    item_or_memo: string | null
}