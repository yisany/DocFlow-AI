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
  <article class="metric-card" :class="`metric-${tone}`">
    <div class="metric-label">{{ label }}</div>
    <strong>{{ value }}</strong>
    <p>{{ detail }}</p>
    <StatusBadge class="metric-status" :label="label" :tone="tone" />
  </article>
</template>

<style scoped>
.metric-card {
  position: relative;
  display: grid;
  gap: 8px;
  min-height: 134px;
  padding: 18px;
  overflow: hidden;
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}

.metric-card::after {
  position: absolute;
  right: -28px;
  bottom: -34px;
  width: 98px;
  height: 98px;
  content: "";
  background: rgba(32, 128, 240, 0.08);
  border-radius: 50%;
}

.metric-neutral {
  background: linear-gradient(180deg, #fff, #f8fafc);
}

.metric-info {
  background: linear-gradient(180deg, #fff, #f2f7ff);
}

.metric-success {
  background: linear-gradient(180deg, #fff, #f0fff7);
}

.metric-warning {
  background: linear-gradient(180deg, #fff, #fff8ed);
}

.metric-error {
  background: linear-gradient(180deg, #fff, #fff4f5);
}

.metric-label {
  color: var(--muted);
  font-size: 13px;
}

.metric-card strong {
  font-size: 32px;
  font-weight: 850;
  line-height: 1;
}

.metric-card p {
  margin: 0;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.55;
}

.metric-status {
  justify-self: start;
}
</style>
