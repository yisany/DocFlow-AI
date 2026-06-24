<script setup lang="ts">
import { NButton } from 'naive-ui'

import EmptyState from '../common/EmptyState.vue'
import LoadingBlock from '../common/LoadingBlock.vue'
import StatusBadge from '../common/StatusBadge.vue'
import type { IndexingRecord } from '../../api/types'

// 记录列表回答“已经提交出去的任务现在怎么样了”，所以主信息是状态而不是文档内容。
defineProps<{
  records: IndexingRecord[]
  isLoading: boolean
  getStatusLabel: (status?: string) => string
  getStatusTone: (
    status?: string,
  ) => 'neutral' | 'info' | 'success' | 'warning' | 'error'
}>()

const emit = defineEmits<{
  retry: [recordId: string]
  sync: []
  openDetail: [recordId: string]
  openChat: []
}>()
</script>

<template>
  <section class="publishing-panel">
    <div class="section-heading compact">
      <div>
        <p class="eyebrow">INDEXING RECORDS</p>
        <h2>入库记录</h2>
      </div>
      <NButton text type="primary" @click="emit('sync')">同步状态</NButton>
    </div>

    <LoadingBlock v-if="isLoading" title="正在加载入库记录" :lines="4" />
    <EmptyState
      v-else-if="records.length === 0"
      title="暂无入库记录"
      description="提交 Markdown 产物后，这里会显示对应的 RAGFlow 入库状态。"
    />
    <div v-else class="record-stack">
      <!-- 每条记录都分成“状态摘要”和“可执行动作”两列，便于快速扫列表。 -->
      <article v-for="record in records" :key="record.id" class="record-row">
        <div class="record-copy">
          <strong>{{ record.ragflow_dataset_id }}</strong>
          <p>
            {{ getStatusLabel(record.status) }}
            <span v-if="record.external_status">· 远端 {{ record.external_status }}</span>
          </p>
          <small v-if="record.error_message" class="error-text">{{ record.error_message }}</small>
        </div>
        <div class="record-actions">
          <StatusBadge :label="getStatusLabel(record.status)" :tone="getStatusTone(record.status)" />
          <!-- 详情始终可看；重试和进入问答只在特定终态下开放。 -->
          <div class="record-action-row">
            <NButton tertiary type="primary" @click="emit('openDetail', record.id)">详情</NButton>
            <NButton
              v-if="record.status === 'failed'"
              tertiary
              type="primary"
              @click="emit('retry', record.id)"
            >
              重试
            </NButton>
            <NButton
              v-if="record.status === 'ready'"
              tertiary
              type="primary"
              @click="emit('openChat')"
            >
              进入问答
            </NButton>
          </div>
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

.record-copy {
  display: grid;
  gap: 8px;
}

.record-copy p,
.record-copy small {
  margin: 0;
}

.record-copy p {
  color: var(--ink-muted);
}

.record-actions {
  display: grid;
  gap: 10px;
  justify-items: end;
}

.record-action-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: end;
}

@media (max-width: 760px) {
  .record-actions {
    justify-items: start;
  }

  .record-action-row {
    justify-content: start;
  }
}
</style>
