import type { AccountSummary, EntryResponse, KakeiboSearchQuery, KakeiboSearchParams } from "./types"
import { formatDate, knockApi } from "@/api"

const baseUrl = "/api/asset/kakeibo"

export async function get(year: number | string, month: number | string | null): Promise<AccountSummary> {
    const params = new URLSearchParams()
    params.set("year", String(year))

    if (month !== null) {
        params.set("month", String(month))
    }

    return await knockApi<AccountSummary>(
        `${baseUrl}?${params.toString()}`
    )
}

export async function kakeiboSearch(query: KakeiboSearchQuery): Promise<EntryResponse[]> {
    const searchParams: KakeiboSearchParams = {
        ...query,
        start_date: query.start_date == null ? null : formatDate(query.start_date),
        end_date: query.end_date == null ? null : formatDate(query.end_date)
    }
    const params = new URLSearchParams(
        Object.entries(searchParams)
            .filter(([_, value]) => value !== null && value !== undefined)
            .map(([key, value]) => [key, String(value)])
    )

    return await knockApi<EntryResponse[]>(
        `${baseUrl}/search?${params.toString()}`
    )
}

export async function getEntries(year: number | string | null, month: number | string | null): Promise<EntryResponse[]> {
    const params = new URLSearchParams()
    params.set("year", String(year))

    if (year !== null) {
        params.set("year", String(year))
    }

    if (month !== null) {
        params.set("month", String(month))
    }

    return await knockApi<EntryResponse[]>(
        `${baseUrl}/entry?${params.toString()}`
    )
}

