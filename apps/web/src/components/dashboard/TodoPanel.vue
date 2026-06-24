<script setup lang="ts">
import { NButton } from 'naive-ui'

import StatusBadge from '../common/StatusBadge.vue'

interface TodoItem {
  key: string
  title: string
  detail: string
  actionLabel: string
  actionView: string
  tone: 'neutral' | 'info' | 'success' | 'warning' | 'error'
}

defineProps<{
  items: TodoItem[]
}>()

const emit = defineEmits<{
  navigate: [view: string]
}>()
</script>

<template>
  <section class="overview-panel">
    <div class="overview-panel-head">
      <div>
        <p class="eyebrow">NEXT ACTIONS</p>
        <h2>待办与异常</h2>
      </div>
    </div>

    <div v-if="items.length === 0" class="panel-empty">当前没有待处理事项。</div>
    <div v-else class="todo-stack">
      <article v-for="item in items" :key="item.key" class="todo-row">
        <div class="todo-copy">
          <StatusBadge :label="item.title" :tone="item.tone" />
          <p>{{ item.detail }}</p>
        </div>
        <NButton tertiary type="primary" @click="emit('navigate', item.actionView)">
          {{ item.actionLabel }}
        </NButton>
      </article>
    </div>
  </section>
</template>

<style scoped>
.overview-panel {
  padding: 24px;
  background: rgba(255, 255, 255, 0.8);
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-soft);
}

.overview-panel-head {
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line-soft);
}

.panel-empty {
  padding-top: 18px;
  color: var(--ink-muted);
}

.todo-stack {
  display: grid;
}

.todo-row {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
  padding: 18px 0;
  border-bottom: 1px solid var(--line-soft);
}

.todo-row:last-child {
  padding-bottom: 0;
  border-bottom: 0;
}

.todo-copy {
  display: grid;
  gap: 10px;
}

.todo-copy p {
  margin: 0;
  color: var(--ink-body);
  line-height: 1.6;
}

@media (max-width: 760px) {
  .todo-row {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
