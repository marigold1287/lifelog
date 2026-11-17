<script setup lang="ts">
    import { computed, onMounted, ref, watch } from "vue"
    import type { EntryResponse, KakeiboSearchQuery } from "../types.ts"
    import { get, getEntries, kakeiboSearch } from "../api.ts"
    import { getFirstTradeDate } from "../../transaction/api.ts"
    import { formatMoney } from "@/utils/utils.ts"
    import AccountSelector from "@/features/asset/components/AccountSelector.vue"

    const initialQuery: KakeiboSearchQuery = {
        start_date: null,
        end_date: null,
        account_id: null,
        shop: null,
        item_or_memo: null,
    }

    const query = ref<KakeiboSearchQuery>({ ...initialQuery })

    const kakeiboEntries = ref<EntryResponse[]>([])
    const form = ref()
    const search = ref('')

    const header = [
        { title: '取引日', key: 'trade_date' },
        { title: '店', key: 'shop' },
        { title: 'ノート', key: 'note' },
        { title: '勘定', key: 'account' },
        { title: '銘柄', key: 'holding' },
        { title: '品名', key: 'item_name' },
        { title: '価格', key: 'quantity' },
        { title: 'メモ', key: 'memo' },
    ]

    async function onSubmit() {
        const { valid } = await form.value.validate()

        console.log(query.value)

        kakeiboEntries.value = await kakeiboSearch(query.value)

    }

    onMounted(async () => {
        query.value.start_date = await getFirstTradeDate()
        query.value.end_date = new Date()
    })



</script>

<template>
  <main class="page">
    <header class="page-header">
        <h1>家計簿検索</h1>
    </header>
    <v-form @submit.prevent="onSubmit" ref="form">
        <div class="d-flex align-center mb-2">

            <v-date-input
                v-model="query.start_date"
                density="compact"
                label="From"
                :clearable="true"
                autocomplete="off"
            />
            <p>から</p>
            <v-date-input
                v-model="query.end_date"
                :clearable="true"
                density="compact"
                label="To"
                autocomplete="off"
            />
            <p>まで</p>
        </div>
        <v-text-field
            v-model="query.shop"
            label="店名"
            density="compact"
        />
        <v-text-field
            v-model="query.item_or_memo"
            label="品名およびメモ欄"
            density="compact"
        />
        <AccountSelector
            v-model="query.account_id"
        />


        <v-btn
        class="mt-4"
        prepend-icon="mdi-send"
        variant="outlined"
        type="submit"
        >
        Submit
        </v-btn>

    </v-form>

            


    <v-card title="検索結果" flat class="mb-2 mt-2">
        <template #text>
            <v-text-field
            v-model="search"
            label="Search"
            prepend-inner-icon="mdi-magnify"
            variant="outlined"
            hide-details
            single-line
            />
        </template>

        <v-data-table
            :items="kakeiboEntries"
            :search="search"
            :headers="header"
        >
            <template #item.trade_date="{ item }">
            <RouterLink :to="`/transaction/${item.transaction_id}`">
                {{ item.trade_date }}
            </RouterLink>
            </template>

            <template #item.quantity="{ value }">{{ formatMoney(value) }}</template>
        </v-data-table>
    </v-card>

  </main>
</template>
