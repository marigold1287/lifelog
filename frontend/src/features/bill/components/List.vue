<script setup lang="ts">
    import { onMounted, ref } from "vue"
    import type { BillView, BillApi } from "../types"
    import { billTypeLabels } from "../types"
    import { formatMoney } from "@/utils/utils.ts"
    import Chart from "./BarChart.vue"

    const bills = ref<BillView[]>([])

    const props = defineProps<{
        api: BillApi
        baseUrl: string
    }>()

    const search = ref('')
    const headers = [
    { title: 'ID', key: 'id' },
    { title: '開始日', key: 'start_date' },
    { title: '終了日', key: 'end_date' },
    { title: '使用量', key: 'usage' },
    { title: '金額', key: 'total' },
    { title: '1日あたりの金額', key: 'daily_cost' },
    { title: '単位量あたりの金額', key: 'unit_price' },
    { title: '支払先', key: 'provider'},
    ]

    onMounted(async () => {
        bills.value = await props.api.getList()
    })

</script>

<template>
    <v-card
        :title="billTypeLabels[api.type]"
        flat
    >

        <RouterLink :to="`${props.baseUrl}/add`">
        <v-btn>Add New</v-btn>
        </RouterLink>
        <template v-slot:text>
            <v-text-field
                v-model="search"
                label="Search"
                prepend-inner-icon="mdi-magnify"
                variant="outlined"
                hide-details
                single-line
            ></v-text-field>
        </template>

        <v-data-table
        :items="bills"
        :search="search"
        :headers="headers"
        >
            <template #item.id="{ item }">
                <RouterLink :to="`${props.baseUrl}/${item.id}`">
                    {{ item.id }}
                </RouterLink>
            </template>
            <template #item.total="{ value }">{{ formatMoney(value) }}</template>
            <template #item.daily_cost="{ value }">{{ formatMoney(value) }}</template>
            <template #item.unit_price="{ value }">{{ formatMoney(value) }}</template>
        </v-data-table>

        <Chart
            :bills="bills"
            type="usage"
        />

        <Chart
            :bills="bills"
            type="total"
        />

    </v-card>
</template>