<script setup lang="ts">
import { computed } from 'vue'
import { NTag } from 'naive-ui'

const props = withDefaults(
  defineProps<{
    label: string
    tone?: 'neutral' | 'info' | 'success' | 'warning' | 'error'
    strong?: boolean
  }>(),
  {
    tone: 'neutral',
    strong: false,
  },
)

const tagType = computed(() => {
  const typeMap = {
    neutral: 'default',
    info: 'info',
    success: 'success',
    warning: 'warning',
    error: 'error',
  } as const
  return typeMap[props.tone]
})
</script>

<template>
  <NTag :bordered="false" :type="tagType" :strong="strong" size="small" class="status-badge">
    {{ label }}
  </NTag>
</template>

<style scoped>
.status-badge {
  --n-border-radius: 6px !important;
  --n-padding: 0 9px !important;
  letter-spacing: 0.01em;
  white-space: nowrap;
}
</style>
