<script setup lang="ts">
import { NAlert, NButton, NSpace } from 'naive-ui'

defineProps<{
  title?: string
  message: string
  retryLabel?: string
}>()

const emit = defineEmits<{
  retry: []
}>()
</script>

<template>
  <NAlert type="error" :title="title ?? '操作失败'" class="error-notice" role="alert">
    <NSpace justify="space-between" align="center">
      <span>{{ message }}</span>
      <NButton v-if="retryLabel" text type="primary" @click="emit('retry')">
        {{ retryLabel }}
      </NButton>
    </NSpace>
  </NAlert>
</template>
