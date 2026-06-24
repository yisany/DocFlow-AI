<script setup lang="ts">
import { NButton } from 'naive-ui'

import EmptyState from '../common/EmptyState.vue'
import StatusBadge from '../common/StatusBadge.vue'

interface PublishableDocument {
  id: string
  title: string
  subtitle: string
  statusLabel: string
  statusTone: 'neutral' | 'info' | 'success' | 'warning' | 'error'
  actionLabel: string
  canPublish: boolean
}

defineProps<{
  documents: PublishableDocument[]
}>()

const emit = defineEmits<{
  select: [documentId: string]
  submit: [documentId: string]
  openWorkbench: [documentId: string]
}>()
</script>

<template>
  <section class="publishing-panel">
    <div class="section-heading compact">
      <div>
        <p class="eyebrow">PUBLISHABLE DOCUMENTS</p>
        <h2>可发布文档</h2>
      </div>
    </div>

    <EmptyState
      v-if="documents.length === 0"
      title="暂无可发布文档"
      description="先在文档工作台完成解析，生成 Markdown 产物后再来发布。"
    />

    <div v-else class="publishing-list">
      <article v-for="document in documents" :key="document.id" class="publishing-row">
        <div>
          <strong>{{ document.title }}</strong>
          <p>{{ document.subtitle }}</p>
        </div>
        <div class="publishing-actions">
          <StatusBadge :label="document.statusLabel" :tone="document.statusTone" />
          <NButton v-if="document.canPublish" type="primary" tertiary @click="emit('submit', document.id)">
            {{ document.actionLabel }}
          </NButton>
          <NButton v-else tertiary type="primary" @click="emit('openWorkbench', document.id)">
            {{ document.actionLabel }}
          </NButton>
          <NButton text type="primary" @click="emit('select', document.id)">查看记录</NButton>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.publishing-panel {
  padding: 24px;
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-soft);
}

.publishing-list {
  display: grid;
}

.publishing-row {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  padding: 18px 0;
  border-bottom: 1px solid var(--line-soft);
}

.publishing-row:last-child {
  padding-bottom: 0;
  border-bottom: 0;
}

.publishing-row p {
  margin: 8px 0 0;
  color: var(--ink-muted);
}

.publishing-actions {
  display: grid;
  justify-items: end;
  gap: 10px;
  align-content: start;
}

@media (max-width: 760px) {
  .publishing-row {
    flex-direction: column;
  }

  .publishing-actions {
    justify-items: start;
  }
}
</style>
