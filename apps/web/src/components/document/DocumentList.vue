<script setup lang="ts">
import EmptyState from '../common/EmptyState.vue'
import LoadingBlock from '../common/LoadingBlock.vue'
import StatusBadge from '../common/StatusBadge.vue'
import type { DocumentListItem } from '../../api/types'

defineProps<{
  documents: DocumentListItem[]
  selectedDocumentId?: string
  isLoading: boolean
  getStatusLabel: (status?: string) => string
  getStatusTone: (
    status?: string,
  ) => 'neutral' | 'info' | 'success' | 'warning' | 'error'
  getDisplayStatus: (document: DocumentListItem) => string | undefined
}>()

const emit = defineEmits<{
  refresh: []
  select: [documentId: string]
  upload: []
}>()
</script>

<template>
  <div class="document-list-content">
    <div class="section-heading compact">
      <div>
        <p class="eyebrow">DOCUMENTS</p>
        <h2>文档列表</h2>
      </div>
      <button class="text-action" type="button" @click="emit('refresh')" :disabled="isLoading">
        刷新
      </button>
    </div>

    <LoadingBlock v-if="isLoading" title="正在加载文档" :lines="4" compact />
    <EmptyState
      v-else-if="documents.length === 0"
      title="暂无文档"
      description="先上传一个 DOCX，开始解析与知识库流程。"
      action-label="上传文档"
      @action="emit('upload')"
    />
    <button
      v-for="document in documents"
      v-else
      :key="document.id"
      class="document-row"
      :class="{ selected: document.id === selectedDocumentId }"
      type="button"
      @click="emit('select', document.id)"
    >
      <span>
        <strong>{{ document.title }}</strong>
        <small>{{ document.latest_version?.original_filename ?? '无版本' }}</small>
      </span>
      <StatusBadge
        :label="getStatusLabel(getDisplayStatus(document))"
        :tone="getStatusTone(getDisplayStatus(document))"
        strong
      />
    </button>
  </div>
</template>

<style scoped>
.document-list-content {
  display: grid;
  gap: 10px;
}
</style>
