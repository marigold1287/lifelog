export type AccountType =
  | "cash"
  | "bank"
  | "taxable"
  | "nisa"
  | "card"
  | "pension"
  | "expense"
  | "income"
  | "payment"
  | "deduction"
  | "equity"

export interface Input {
  name: string
  type: AccountType
  currency: string
  parent_id: number | null
  sort_order: number
}


export interface View {
  id: number
  name: string
  type: AccountType
  currency: string
  label: string
  sort_order: number
  parent_id: number
  is_deletable: boolean
}

export function viewToInput(view: View): Input {
  return {
    name: view.name,
    type: view.type,
    currency: view.currency,
    parent_id: view.parent_id,
    sort_order: view.sort_order,
  };
}