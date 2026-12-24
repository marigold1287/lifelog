<script setup lang="ts">
    import { ref, computed, onMounted } from "vue"
    import type { BookView } from "@/features/book/book/types";
    import type { AuthorView } from "@/features/book/author/types";

    const props = defineProps<{
        books: BookView[]
    }>()

    const headers = [
        { title: 'Title', key: 'title' },
        { title: 'Authors', key: 'authors' },
        { title: 'Publisher', key: 'publisher' },
        { title: 'Label', key: 'label' },
        { title: 'Subtitle', key: 'subtitle' },
        { title: 'Volume', key: 'volume' },
        { title: 'Registration date', key: 'registration_date' },
        { title: 'Read date', key: 'read_date' },
    ]

    const search = ref('')
    const booksForTable = computed(() =>
        props.books.map(book => {
            return {
                ...book,
                _searchText: [
                    book.title,
                    book.yomigana,
                    book.label,
                    book.registration_date,
                    book.read_date,
                    ...book.authors.map(a => a.name),
                    book.publisher.name,
                ]
                .filter(value => value != null)
                .join(" ")
                .toLowerCase(),
            }
        })
    )

    const customFilter = (
        value: unknown,
        query: string,
        item?: any,
    ) => {
        if (!item) return false

        return item.raw._searchText.includes(query.toLowerCase())
    }

    const customKeySort = {
        authors: (a: AuthorView[], b: AuthorView[]) => {
            const aNames = [...a]
                .sort((x, y) => x.name.localeCompare(y.name, "ja"))
                .map(author => author.name)
                .join(", ")

            const bNames = [...b]
                .sort((x, y) => x.name.localeCompare(y.name, "ja"))
                .map(author => author.name)
                .join(", ")

            return aNames.localeCompare(bNames, "ja")
        },
    }

</script>

<template>
    <v-text-field
        v-model="search"
        label="Search"
        prepend-inner-icon="mdi-magnify"
        variant="outlined"
        hide-details
        single-line
    />

    <v-data-table
        :headers="headers"
        :custom-filter="customFilter"
        :items="booksForTable"
        :custom-key-sort="customKeySort"
        :search="search"
        :sort-by="[{ key: 'registration_date', order: 'desc' }]"
    >
        <template #item.title="{ item }">
            <RouterLink :to="`/work/${item.work_id}`">
                {{ item.title }}
            </RouterLink>
        </template>

        <template #item.authors="{ item }">
            <template
                v-for="(author, index) in item.authors"
                :key="author.name"
            >
                <RouterLink :to="`/author/${author.id}`">
                    {{ author.name }}
                </RouterLink>{{ index < item.authors.length - 1 ? ', ' : '' }}
            </template>
        </template>

        <template #item.publisher="{ item }">
            <RouterLink :to="`/publisher/${item.publisher.id}`">
                {{ item.publisher.name }}
            </RouterLink>
        </template>
    </v-data-table>
</template>