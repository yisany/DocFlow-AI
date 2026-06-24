<script setup lang="ts">
import { NButton, NEmpty } from 'naive-ui'

defineProps<{
  title: string
  description?: string
  actionLabel?: string
}>()

const emit = defineEmits<{
  action: []
}>()
</script>

<template>
  <div class="empty-state-shell">
    <NEmpty :description="description ?? title" size="large">
      <template #default>
        <strong class="empty-state-title">{{ title }}</strong>
      </template>
      <template v-if="actionLabel" #extra>
        <NButton secondary @click="emit('action')">{{ actionLabel }}</NButton>
      </template>
    </NEmpty>
  </div>
</template>
