<script setup lang="ts">
import EmptyState from '../common/EmptyState.vue'
import LoadingBlock from '../common/LoadingBlock.vue'
import ChatMessageItem from './ChatMessageItem.vue'
import type { ChatCitation, ChatMessage, ConversationDetail } from '../../api/types'

// 消息线程只处理“当前会话如何展示”，不处理发送、SSE 合并或证据焦点计算。
defineProps<{
  selectedConversation: ConversationDetail | null
  isLoadingMessages: boolean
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

// 继续向上转发 citation 选择，保持消息项组件本身足够薄。
function forwardSelectCitation(messageId: string, citation: ChatCitation) {
  emit('selectCitation', messageId, citation)
}
</script>

<template>
  <div class="chat-thread" aria-live="polite">
    <!-- 这里按“加载中 / 未选会话 / 空消息 / 正常消息”四种状态分支展示。 -->
    <LoadingBlock v-if="isLoadingMessages" title="正在加载消息" :lines="4" />
    <EmptyState
      v-else-if="selectedConversation === null"
      title="选择一个会话"
      description="选择或创建会话后开始提问。"
    />
    <EmptyState
      v-else-if="selectedConversation.messages.length === 0"
      title="当前会话暂无消息"
      description="发送一个问题，系统会通过知识库流式生成回答。"
    />
    <ChatMessageItem
      v-for="message in selectedConversation?.messages ?? []"
      v-else
      :key="message.id"
      :message="message"
      :active-citation-key="activeCitationKey"
      :get-role-label="getRoleLabel"
      :get-status-label="getStatusLabel"
      :get-status-tone="getStatusTone"
      :get-citation-title="getCitationTitle"
      :get-citation-key="getCitationKey"
      @select-citation="forwardSelectCitation"
    />
  </div>
</template>
