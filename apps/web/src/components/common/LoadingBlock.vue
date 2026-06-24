<script setup lang="ts">
import { NSkeleton, NSpace } from 'naive-ui'

withDefaults(
  defineProps<{
    lines?: number
    title?: string
    compact?: boolean
  }>(),
  {
    lines: 3,
    title: '正在加载',
    compact: false,
  },
)
</script>

<template>
  <div class="loading-block" :class="{ compact }" aria-busy="true">
    <p class="loading-block-title">{{ title }}</p>
    <NSpace vertical :size="compact ? 10 : 14">
      <NSkeleton text :repeat="Math.max(lines - 1, 1)" />
      <NSkeleton text style="width: 72%" />
    </NSpace>
  </div>
</template>
