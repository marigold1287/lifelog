export const formatMoney = (value: number | string | null | undefined) => {
    const n = typeof value === "string" ? Number(value) : value
    if (n == null || Number.isNaN(n)) return "-"
    return new Intl.NumberFormat("ja-JP", {
        style: "currency",
        currency: "JPY",
        maximumFractionDigits: 0,
    }).format(n)
}