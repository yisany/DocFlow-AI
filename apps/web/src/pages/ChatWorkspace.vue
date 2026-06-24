<script setup lang="ts">
import ConversationList from '../components/chat/ConversationList.vue'
import ChatComposer from '../components/chat/ChatComposer.vue'
import ChatThread from '../components/chat/ChatThread.vue'
import CitationPanel from '../components/chat/CitationPanel.vue'
import type { ChatCitation, Conversation, ConversationDetail } from '../api/types'

interface CitationEntry {
  key: string
  title: string
  citation: ChatCitation
}

defineProps<{
  conversations: Conversation[]
  selectedConversation: ConversationDetail | null
  chatDraft: string
  isLoadingConversations: boolean
  isLoadingMessages: boolean
  isSendingQuestion: boolean
  canSendQuestion: boolean
  streamingMessageId: string | null
  activeCitationKey: string | null
  citations: CitationEntry[]
  getRoleLabel: (role: string) => string
  getStatusLabel: (status?: string) => string
  getStatusTone: (
    status?: string,
  ) => 'neutral' | 'info' | 'success' | 'warning' | 'error'
  getCitationTitle: (citation: ChatCitation) => string
  getCitationKey: (messageId: string, citation: ChatCitation) => string
}>()

const emit = defineEmits<{
  refreshConversations: []
  selectConversation: [conversationId: string]
  updateDraft: [value: string]
  sendQuestion: []
  selectCitation: [messageId: string, citation: ChatCitation]
  selectCitationKey: [key: string]
}>()

function forwardCitationSelection(messageId: string, citation: ChatCitation) {
  emit('selectCitation', messageId, citation)
}
</script>

<template>
  <section class="chat-workspace-grid" id="chat" aria-label="知识库问答">
    <ConversationList
      :conversations="conversations"
      :selected-conversation-id="selectedConversation?.id"
      :is-loading="isLoadingConversations"
      @refresh="emit('refreshConversations')"
      @select="emit('selectConversation', $event)"
    />

    <div class="chat-panel">
      <ChatThread
        :selected-conversation="selectedConversation"
        :is-loading-messages="isLoadingMessages"
        :active-citation-key="activeCitationKey"
        :get-role-label="getRoleLabel"
        :get-status-label="getStatusLabel"
        :get-status-tone="getStatusTone"
        :get-citation-title="getCitationTitle"
        :get-citation-key="getCitationKey"
        @select-citation="forwardCitationSelection"
      />

      <ChatComposer
        :model-value="chatDraft"
        :disabled="selectedConversation === null || isSendingQuestion"
        :can-send="canSendQuestion"
        :streaming-message-id="streamingMessageId"
        @update:model-value="emit('updateDraft', $event)"
        @submit="emit('sendQuestion')"
      />
    </div>

    <CitationPanel
      :citations="citations"
      :active-citation-key="activeCitationKey"
      @select-citation="emit('selectCitationKey', $event)"
    />
  </section>
</template>

<style scoped>
.chat-workspace-grid {
  display: grid;
  grid-template-columns: minmax(220px, 0.28fr) minmax(0, 0.46fr) minmax(280px, 0.26fr);
  gap: 24px;
}

.chat-panel {
  min-width: 0;
  padding: 22px;
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-soft);
}

@media (max-width: 1180px) {
  .chat-workspace-grid {
    grid-template-columns: 1fr;
  }
}
</style>
