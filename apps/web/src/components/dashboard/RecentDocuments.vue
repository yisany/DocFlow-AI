<script setup lang="ts">
import { NButton } from 'naive-ui'

import StatusBadge from '../common/StatusBadge.vue'

interface RecentDocument {
  id: string
  title: string
  subtitle: string
  statusLabel: string
  statusTone: 'neutral' | 'info' | 'success' | 'warning' | 'error'
}

defineProps<{
  documents: RecentDocument[]
}>()

const emit = defineEmits<{
  open: [documentId: string]
}>()
</script>

<template>
  <section class="overview-panel">
    <div class="overview-panel-head">
      <div>
        <p class="eyebrow">RECENT DOCUMENTS</p>
        <h2>最近文档</h2>
      </div>
    </div>

    <div v-if="documents.length === 0" class="panel-empty">暂无最近文档。</div>
    <div v-else class="document-stack">
      <article v-for="document in documents" :key="document.id" class="document-summary">
        <div>
          <strong>{{ document.title }}</strong>
          <p>{{ document.subtitle }}</p>
        </div>
        <div class="document-summary-meta">
          <StatusBadge :label="document.statusLabel" :tone="document.statusTone" />
          <NButton text type="primary" @click="emit('open', document.id)">查看</NButton>
        </div>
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

.document-stack {
  display: grid;
}

.document-summary {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 18px 0;
  border-bottom: 1px solid var(--line-soft);
}

.document-summary:last-child {
  padding-bottom: 0;
  border-bottom: 0;
}

.document-summary p {
  margin: 8px 0 0;
  color: var(--ink-muted);
}

.document-summary-meta {
  display: grid;
  justify-items: end;
  align-content: start;
  gap: 10px;
}
</style>
