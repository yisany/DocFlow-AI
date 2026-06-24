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
    <!-- citation 先以 chip 形式贴在消息下方，点击后再驱动右侧证据面板聚焦。 -->
    <div v-if="message.citations.length > 0" class="message-citation-strip">
      <button
        v-for="citation in message.citations"
        :key="getCitationKey(message.id, citation)"
        class="citation-chip"
        :class="{ active: getCitationKey(message.id, citation) === activeCitationKey }"
        type="button"
        @click="emit('selectCitation', message.id, citation)"
      >
        {{ getCitationTitle(citation) }}
      </button>
    </div>
  </article>
</template>

<style scoped>
.message-citation-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.citation-chip {
  padding: 8px 12px;
  color: var(--ink-body);
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid var(--line-soft);
  border-radius: 999px;
}

.citation-chip.active {
  color: #1d4ed8;
  border-color: rgba(59, 130, 246, 0.36);
  background: rgba(219, 234, 254, 0.86);
}
</style>
