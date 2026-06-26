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
  <article class="status-card" :class="`status-${tone}`">
    <div class="status-label">{{ label }}</div>
    <strong>{{ value }}</strong>
    <p>{{ detail }}</p>
    <StatusBadge :label="label" :tone="tone" />
  </article>
</template>

<style scoped>
.status-card {
  display: grid;
  gap: 8px;
  padding: 18px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}

.status-info {
  background: linear-gradient(180deg, #fff, #f2f7ff);
}

.status-success {
  background: linear-gradient(180deg, #fff, #f0fff7);
}

.status-warning {
  background: linear-gradient(180deg, #fff, #fff8ed);
}

.status-error {
  background: linear-gradient(180deg, #fff, #fff4f5);
}

.status-label {
  color: var(--muted);
  font-size: 13px;
}

.status-card strong {
  font-size: 32px;
  font-weight: 850;
  line-height: 1;
}

.status-card p {
  margin: 0;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.55;
}
</style>
