<script setup lang="ts">
    import { ref, computed, onMounted } from "vue"
    import { knockApi } from "@/api";
    import type { PublisherView } from "@/features/book/publisher/types"
    import type { AuthorView } from "@/features/book/author/types"
    import type { WorkView } from "@/features/book/work/types"
    import { generateAuthorMap, generateSearchText } from "@/features/book/author/scripts";


    const props = defineProps<{
        works: WorkView[]
    }>()

    const headers = [
        { title: 'ID', key: 'id' },
        { title: 'Title', key: 'title' },
        { title: 'Authors', key: 'authors' },
        { title: 'Publisher', key: 'publisher' },
        { title: 'Label', key: 'label' },
    ]

    const search = ref('')

    const worksForTable = computed(() =>
        props.works.map(work => {
            return {
                ...work,
                _searchText: [
                    work.title,
                    work.yomigana,
                    ...work.authors.map(a => a.name),
                    work.publisher,
                    work.label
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
        :items="worksForTable"
        :search="search"
        :custom-key-sort="customKeySort"
        :sort-by="[{ key: 'id', order: 'desc' }]"
    >
        <template #item.id="{ item }">
            <RouterLink :to="`/work/${item.id}`">
                {{ item.id }}
            </RouterLink>
        </template>

        <template #item.authors="{ item }">
            <template
                v-for="(author, index) in item.authors"
                :key="author.id"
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