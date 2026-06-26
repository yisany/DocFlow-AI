<script setup lang="ts">
import StatusBadge from '../common/StatusBadge.vue'
import type { ChatCitation, ChatMessage } from '../../api/types'

// 单条消息组件同时承担“正文展示”和“引用入口”两个职责，但不管理引用面板状态。
defineProps<{
  message: ChatMessage
  activeCitationKey: string | null
  getRoleLabel: (role: string) => string
  getStatusLabel: (status?: string) => string
  getStatusTone: (
    status?: string,
  ) => 'neutral' | 'info' | 'success' | 'warning' | 'error'
  getCitationTitle: (citation: ChatCitation) => string
  getCitationKey: (messageId: string, citation: ChatCitation) => string
}>()

const emit = defineEmits<{
  selectCitation: [messageId: string, citation: ChatCitation]
}>()
</script>

<template>
  <article class="chat-message" :class="message.role">
    <header class="message-meta">
      <strong>{{ getRoleLabel(message.role) }}</strong>
      <StatusBadge :label="getStatusLabel(message.status)" :tone="getStatusTone(message.status)" />
    </header>
    <p class="message-content">
      {{ message.content || (message.status === 'streaming' ? '正在生成...' : '暂无内容') }}
    </p>
    <p v-if="message.error_message" class="chat-error">{{ message.error_message }}</p>
    <div v-if="message.citations.length > 0" class="refs">
      <button
        v-for="citation in message.citations"
        :key="getCitationKey(message.id, citation)"
        class="ref"
        :class="{ active: getCitationKey(message.id, citation) === activeCitationKey }"
        type="button"
        @click="emit('selectCitation', message.id, citation)"
      >
        <strong>{{ getCitationTitle(citation) }}</strong>
      </button>
    </div>
  </article>
</template>

<style scoped>
.refs {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 7px;
  margin-top: 4px;
}

.ref {
  display: block;
  min-width: 0;
  padding: 8px 10px;
  color: #4e5969;
  text-align: left;
  background: #f5f9ff;
  border: 1px solid #cfe5ff;
  border-radius: 9px;
  font-size: 11.5px;
  line-height: 1.45;
}

.ref strong {
  display: block;
  overflow: hidden;
  color: #1f2937;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ref.active {
  color: var(--brand-2);
  border-color: var(--brand-2);
  box-shadow: 0 0 0 2px #ecf4ff;
}

@media (max-width: 640px) {
  .refs {
    grid-template-columns: 1fr;
  }
}
</style>
