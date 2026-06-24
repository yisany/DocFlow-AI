<script setup lang="ts">
import StatusBadge from '../common/StatusBadge.vue'

defineProps<{
  label: string
  value: string
  detail: string
  tone: 'neutral' | 'info' | 'success' | 'warning' | 'error'
}>()
</script>

<template>
  <article class="status-card">
    <StatusBadge :label="label" :tone="tone" />
    <strong>{{ value }}</strong>
    <p>{{ detail }}</p>
  </article>
</template>

<style scoped>
.status-card {
  display: grid;
  gap: 12px;
  padding: 22px;
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-soft);
}

.status-card strong {
  font-size: 34px;
  line-height: 1;
}

.status-card p {
  margin: 0;
  color: var(--ink-body);
  line-height: 1.6;
}
</style>
