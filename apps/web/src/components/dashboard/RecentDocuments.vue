<script setup lang="ts">
import { NButton, NCard } from 'naive-ui'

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
  <NCard class="overview-panel" :bordered="false">
    <div class="card-hd">
      <div>
        <h2>最近文档</h2>
        <p>不同状态直接给出下一步动作。</p>
      </div>
    </div>

    <div v-if="documents.length === 0" class="panel-empty">暂无最近文档。</div>
    <div v-else class="document-table" role="table" aria-label="最近文档">
      <div class="table-row table-head" role="row">
        <span>文档</span>
        <span>状态</span>
        <span>下一步</span>
      </div>
      <div v-for="document in documents" :key="document.id" class="table-row" role="row">
        <span>
          <strong>{{ document.title }}</strong>
          <small>{{ document.subtitle }}</small>
        </span>
        <StatusBadge :label="document.statusLabel" :tone="document.statusTone" />
        <NButton size="small" tertiary type="primary" @click="emit('open', document.id)">
          查看
        </NButton>
      </div>
    </div>
  </NCard>
</template>

<style scoped>
.overview-panel {
  min-width: 0;
}

.card-hd {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 16px;
}

.card-hd p {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.panel-empty {
  padding: 18px 0;
  color: var(--muted);
}

.document-table {
  overflow: hidden;
  border: 1px solid var(--line-soft);
  border-radius: 10px;
}

.table-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 120px 90px;
  gap: 12px;
  align-items: center;
  padding: 11px 12px;
  border-bottom: 1px solid var(--line-soft);
  font-size: 13px;
}

.table-row:last-child {
  border-bottom: 0;
}

.table-head {
  color: var(--muted);
  font-weight: 650;
  background: #fafbfc;
}

.table-row > span:first-child {
  display: grid;
  gap: 4px;
  min-width: 0;
}

.table-row strong,
.table-row small {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.table-row small {
  color: var(--muted);
  font-size: 12px;
}

@media (max-width: 640px) {
  .table-row {
    grid-template-columns: 1fr;
  }

  .table-head {
    display: none;
  }
}
</style>
