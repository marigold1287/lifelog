<script setup lang="ts">
    import { onMounted, ref, watch, computed } from "vue"
    import { useRoute, useRouter } from "vue-router"
    import { get, update, remove } from "../api.ts"
    import { BASE_URL } from "../router.ts"
    import type { Input } from "../types.ts"
    import { viewToInput } from "../types.ts"
    import { CustomApiError, getErrorMessage } from "@/api"
    import Form from "./Form.vue"

    const account = ref<Input | null>(null)
    const isDeletable = ref<boolean>(true)
    const route = useRoute()
    const router = useRouter()
    const errorMessage = ref("")

    async function onSubmitUpdate() {
        if (!account.value) return;

        try {
            await update(account.value, `${route.params.id}`);
            alert("更新しました")
        } catch (error) {
            errorMessage.value = getErrorMessage(error);
        }
    }

    async function onSubmitDelete() {
        if (!account.value) return;
        if (!confirm("削除しますか?")) return;

        try {
            await remove(`${route.params.id}`)
            alert("削除しました");
            
            await router.push(BASE_URL);
        } catch (error) {
            if (error instanceof CustomApiError) {
                errorMessage.value = error.message;
            }
        }
    }

    onMounted(async () => {
        const accountView = await get(`${route.params.id}`);
        isDeletable.value = accountView.is_deletable;
        account.value = viewToInput(accountView);
    })
</script>

<template>
    <div v-if="account">
        <Form 
            v-model="account"
            :id="`${route.params.id}`"
            :error-message="errorMessage"
            @submit="onSubmitUpdate"
        />
        <v-btn v-if="isDeletable"
            class="mt-6"
            color="error"
            prepend-icon="mdi-delete"
            variant="flat"
            type="button"
            @click="onSubmitDelete"
        >
        Delete
        </v-btn>
        <div class="mt-2" v-else>
            この勘定は税金計算に関係するため削除できません。
        </div>
    </div>

</template>