import type { BookInput, BookResponse } from "@/features/book/book/types"

export interface Ref {
    id: number
    name: string
    aliases: string[]
}

export interface WorkView {
    id: number
    title: string
    yomigana: string | null
    publisher: Ref
    label: string
    authors: Ref[]
}

export interface AuthorInput {
    id: number | null
    name: string
    role: string | null
}

export interface WorkInput {
    title: string
    yomigana: string | null
    publisher: string
    publisher_id: number | null
    label: string
    label_id: number | null
    authors: AuthorInput[]
    books: BookInput[]
}


export interface WorkResponse {
    title: string
    yomigana: string | null
    publisher: string
    publisher_id: number | null
    label: string
    label_id: number | null
    authors: AuthorInput[]
    books: BookResponse[]
}