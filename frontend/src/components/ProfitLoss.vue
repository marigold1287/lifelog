<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  value: number | string | null | undefined
}>()


const colorClass = computed(() => {
  const n = Number(props.value)
  if (props.value == null || props.value === '' || Number.isNaN(n)) return ''
  if (n < 0) return 'text-red'
  if (n > 0) return 'text-green'
  return ''
})


</script>

<template>
  <span :class="colorClass"><slot /></span>
</template>