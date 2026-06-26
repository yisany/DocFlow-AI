<script setup lang="ts">
import { NButton, NCard } from 'naive-ui'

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
  <NCard class="overview-panel" :bordered="false">
    <div class="card-hd">
      <div>
        <h2>待办引导</h2>
        <p>总览页承担统一入口与异常定位。</p>
      </div>
    </div>

    <div v-if="items.length === 0" class="panel-empty">当前没有待处理事项。</div>
    <div v-else class="action-list">
      <article v-for="item in items" :key="item.key" class="action-row">
        <div>
          <StatusBadge :label="item.title" :tone="item.tone" strong />
          <p>{{ item.detail }}</p>
        </div>
        <NButton type="primary" tertiary @click="emit('navigate', item.actionView)">
          {{ item.actionLabel }}
        </NButton>
      </article>
    </div>
    <div class="notice">
      顶部导航保持四个核心工作台稳定可达，上传 DOCX 作为全局主操作常驻右上角。
    </div>
  </NCard>
</template>

<style scoped>
.overview-panel {
  min-width: 0;
}

.card-hd {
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

.action-list {
  display: grid;
  gap: 12px;
}

.action-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
  padding: 13px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 14px;
}

.action-row p {
  margin: 8px 0 0;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.5;
}

.notice {
  margin-top: 12px;
  padding: 12px 14px;
  color: #8a5800;
  background: #fff8ea;
  border: 1px solid #ffe2a8;
  border-radius: 14px;
  font-size: 13px;
  line-height: 1.6;
}

@media (max-width: 760px) {
  .action-row {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
