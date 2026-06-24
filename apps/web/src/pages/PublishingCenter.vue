<script setup lang="ts">
import IndexingDetailDrawer from '../components/publishing/IndexingDetailDrawer.vue'
import IndexingRecordList from '../components/publishing/IndexingRecordList.vue'
import IndexingStatusCard from '../components/publishing/IndexingStatusCard.vue'
import PublishableDocumentList from '../components/publishing/PublishableDocumentList.vue'
import type { DocumentListItem, IndexingRecord } from '../api/types'

// 发布中心把“可提交入库的文档”和“已经提交后的记录”放在同一页，减少来回切换。
interface PublishMetric {
  label: string
  value: string
  detail: string
  tone: 'neutral' | 'info' | 'success' | 'warning' | 'error'
}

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
  metrics: PublishMetric[]
  publishableDocuments: PublishableDocument[]
  records: IndexingRecord[]
  selectedRecord: IndexingRecord | null
  isLoadingIndexing: boolean
  getStatusLabel: (status?: string) => string
  getStatusTone: (
    status?: string,
  ) => 'neutral' | 'info' | 'success' | 'warning' | 'error'
}>()

const emit = defineEmits<{
  selectDocument: [documentId: string]
  submitDocument: [documentId: string]
  openWorkbench: [documentId: string]
  retryRecord: [recordId: string]
  syncRecords: []
  openDetail: [recordId: string]
  closeDetail: []
  openChat: []
}>()
</script>

<template>
  <section class="publishing-center">
    <!-- 顶部指标用于快速判断当前发布积压、进行中和失败情况。 -->
    <div class="publishing-metrics">
      <IndexingStatusCard
        v-for="metric in metrics"
        :key="metric.label"
        :label="metric.label"
        :value="metric.value"
        :detail="metric.detail"
        :tone="metric.tone"
      />
    </div>

    <!-- 左侧负责选文档并发起入库，右侧负责跟踪已提交记录。 -->
    <div class="publishing-columns">
      <PublishableDocumentList
        :documents="publishableDocuments"
        @select="emit('selectDocument', $event)"
        @submit="emit('submitDocument', $event)"
        @open-workbench="emit('openWorkbench', $event)"
      />
      <IndexingRecordList
        :records="records"
        :is-loading="isLoadingIndexing"
        :get-status-label="getStatusLabel"
        :get-status-tone="getStatusTone"
        @retry="emit('retryRecord', $event)"
        @sync="emit('syncRecords')"
        @open-detail="emit('openDetail', $event)"
        @open-chat="emit('openChat')"
      />
    </div>

    <!-- 记录详情单独抽到 Drawer，避免主列表被大量字段挤占。 -->
    <IndexingDetailDrawer
      :visible="selectedRecord !== null"
      :record="selectedRecord"
      :get-status-label="getStatusLabel"
      @close="emit('closeDetail')"
    />
  </section>
</template>

<style scoped>
.publishing-center {
  display: grid;
  gap: 24px;
}

.publishing-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.publishing-columns {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 24px;
}

@media (max-width: 980px) {
  .publishing-metrics,
  .publishing-columns {
    grid-template-columns: 1fr;
  }
}
</style>
