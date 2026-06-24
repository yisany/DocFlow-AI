<script setup lang="ts">
import { NButton, NProgress } from 'naive-ui'

import StatusBadge from '../common/StatusBadge.vue'
import type { ParseJob } from '../../api/types'

// 这个组件只关心单个解析任务的可视化，不负责轮询和状态流转决策。
defineProps<{
  currentJob: ParseJob | null
  canStartParse: boolean
  canRetry: boolean
  getStatusLabel: (status?: string) => string
  getStatusTone: (
    status?: string,
  ) => 'neutral' | 'info' | 'success' | 'warning' | 'error'
}>()

const emit = defineEmits<{
  startParse: []
  retryParse: []
}>()

// 阶段条只表达用户能理解的粗粒度流程，不直接暴露后端全部状态枚举。
const stageLabels = ['已上传', '解析中', '已解析']
</script>

<template>
  <div class="job-panel" id="status">
    <div class="timeline-copy">
      <p class="eyebrow">PARSE JOB</p>
      <div class="timeline-head">
        <strong>{{ currentJob ? getStatusLabel(currentJob.status) : '尚未创建任务' }}</strong>
        <StatusBadge
          v-if="currentJob"
          :label="getStatusLabel(currentJob.status)"
          :tone="getStatusTone(currentJob.status)"
        />
      </div>
      <span v-if="currentJob">进度 {{ currentJob.progress_percent }}%</span>
      <NProgress
        v-if="currentJob"
        class="inline-progress"
        type="line"
        :show-indicator="false"
        :percentage="currentJob.progress_percent"
      />
      <!-- 阶段条比纯百分比更适合解释“现在任务处在哪一步”。 -->
      <div class="stage-strip">
        <span
          v-for="stage in stageLabels"
          :key="stage"
          class="stage-pill"
          :class="{
            current:
              (stage === '解析中' && currentJob?.status === 'parsing') ||
              (stage === '已解析' && currentJob?.status === 'parsed'),
          }"
        >
          {{ stage }}
        </span>
      </div>
      <!-- 错误信息紧贴任务状态展示，方便用户直接决定是否重试。 -->
      <p v-if="currentJob?.error_message" class="timeline-error">{{ currentJob.error_message }}</p>
    </div>
    <div class="job-actions">
      <NButton class="primary-action" type="primary" round @click="emit('startParse')" :disabled="!canStartParse">
        开始解析
      </NButton>
      <NButton class="secondary-action" secondary round @click="emit('retryParse')" :disabled="!canRetry">
        重试
      </NButton>
    </div>
  </div>
</template>

<style scoped>
.timeline-copy {
  display: grid;
  gap: 8px;
}

.timeline-head {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.stage-strip {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 4px;
}

.stage-pill {
  padding: 8px 12px;
  color: var(--ink-muted);
  background: rgba(255, 255, 255, 0.76);
  border: 1px solid var(--line-soft);
  border-radius: 999px;
  font-size: 12px;
}

.stage-pill.current {
  color: #1d4ed8;
  border-color: rgba(59, 130, 246, 0.36);
  background: rgba(219, 234, 254, 0.8);
}

.timeline-error {
  margin: 0;
  color: #b91c1c;
  line-height: 1.6;
}
</style>
