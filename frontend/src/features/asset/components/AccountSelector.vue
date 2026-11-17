<script setup lang="ts">
    import { onMounted, ref } from "vue"
    import type { View as accountView } from "@/features/asset/account/types";
    import  { getList } from "@/features/asset/account/api"

    const accountId = defineModel<number | null>({ required: true });

    const props = withDefaults(defineProps<{
        accountList?: accountView[]
    }>(), {
        accountList: () => []
    })
    const accountList = ref<accountView[]>(props.accountList)

    

    function onAccountInput(value: accountView | string | null) {
        const selected = props.accountList.find(a => a.label == value)
        if (typeof selected !== "undefined") {
            accountId.value = selected.id;
        }
    }

    onMounted(async () => {
        if (accountList.value.length == 0) {
            accountList.value = await getList()
        }
    })

</script>

<template>
    <v-autocomplete
        v-model="accountId"
        :items="accountList"
        autocomplete="off"
        item-title="label"
        item-value="id"
        label="勘定項目"
        density="compact"
        @update:search="(query) => onAccountInput(query)"
    />
</template>