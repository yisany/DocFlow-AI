<script setup lang="ts">
import { NButton } from 'naive-ui'

import EmptyState from '../common/EmptyState.vue'
import StatusBadge from '../common/StatusBadge.vue'
import ParseJobTimeline from './ParseJobTimeline.vue'
import type { DocumentDetail, DocumentVersion, ParseJob } from '../../api/types'

// 这个面板把“当前文档的静态信息”和“下一步操作入口”放在一起，减少视线跳转。
defineProps<{
  selectedDocument: DocumentDetail | null
  selectedVersion: DocumentVersion | null
  currentJob: ParseJob | null
  selectedDocumentDisplayStatus?: string
  canStartParse: boolean
  canRetry: boolean
  formatBytes: (bytes?: number) => string
  getStatusLabel: (status?: string) => string
  getStatusTone: (
    status?: string,
  ) => 'neutral' | 'info' | 'success' | 'warning' | 'error'
}>()

const emit = defineEmits<{
  startParse: []
  retryParse: []
  goPublishing: []
}>()
</script>

<template>
  <div class="detail-panel-content">
    <div class="section-heading compact">
      <div>
        <p class="eyebrow">SELECTED DOCUMENT</p>
        <h2>{{ selectedDocument?.title ?? '未选择文档' }}</h2>
      </div>
      <StatusBadge
        v-if="selectedDocumentDisplayStatus"
        :label="getStatusLabel(selectedDocumentDisplayStatus)"
        :tone="getStatusTone(selectedDocumentDisplayStatus)"
        strong
      />
    </div>

    <div v-if="selectedDocument" class="detail-body">
      <!-- 元信息保持精简，只展示解析和入库决策最需要的三个字段。 -->
      <dl class="metadata">
        <div>
          <dt>文件名</dt>
          <dd>{{ selectedVersion?.original_filename }}</dd>
        </div>
        <div>
          <dt>大小</dt>
          <dd>{{ formatBytes(selectedVersion?.file_size_bytes) }}</dd>
        </div>
        <div>
          <dt>版本</dt>
          <dd>v{{ selectedVersion?.version_number }}</dd>
        </div>
        <div>
          <dt>解析任务</dt>
          <dd>{{ currentJob?.id ?? '未创建' }}</dd>
        </div>
      </dl>

      <!-- 解析任务本身拆到子组件里，详情面板只负责把当前上下文传进去。 -->
      <ParseJobTimeline
        :current-job="currentJob"
        :can-start-parse="canStartParse"
        :can-retry="canRetry"
        :get-status-label="getStatusLabel"
        :get-status-tone="getStatusTone"
        @start-parse="emit('startParse')"
        @retry-parse="emit('retryParse')"
      />

      <!-- 这里是页面级引导，不重复展示入库细节，只告诉用户下一站去哪。 -->
      <div class="next-step-panel">
        <div>
          <p class="eyebrow">NEXT STEP</p>
          <strong>解析完成后进入知识库发布中心</strong>
          <p>文档产物确认无误后，再在发布中心提交 RAGFlow 入库。</p>
        </div>
        <NButton type="primary" tertiary @click="emit('goPublishing')" :disabled="selectedDocumentDisplayStatus !== 'parsed'">
          前往发布中心
        </NButton>
      </div>
    </div>

    <!-- 未选中文档时直接返回空态，避免展示无意义占位字段。 -->
    <EmptyState v-else title="未选择文档" description="从左侧列表选择一个文档查看详情。" />
  </div>
</template>

<style scoped>
.next-step-panel {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  align-items: center;
  padding: 14px;
  background: #fbfcff;
  border: 1px solid var(--line);
  border-radius: 14px;
}

.next-step-panel p:last-child {
  margin: 8px 0 0;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.7;
}

@media (max-width: 760px) {
  .next-step-panel {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
