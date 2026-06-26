<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { NDescriptions, NDescriptionsItem, NModal, NTag } from 'naive-ui'

import {
  createConversation,
  DocFlowApiError,
  getConversation,
  listConversations,
  streamChatAnswer,
} from '../api/client'
import type { ChatCitation, ChatMessage, ChatSseEvent, Conversation, ConversationDetail } from '../api/types'
import ErrorNotice from '../components/common/ErrorNotice.vue'
import ChatComposer from '../components/chat/ChatComposer.vue'
import ChatThread from '../components/chat/ChatThread.vue'
import ConversationList from '../components/chat/ConversationList.vue'
import {
  citationKey,
  citationTitle,
  messageRoleLabel,
  messageStatusLabel,
  messageStatusTone,
} from '../utils/display'

const conversations = ref<Conversation[]>([])
const selectedConversation = ref<ConversationDetail | null>(null)
const chatDraft = ref('')
const streamingMessageId = ref<string | null>(null)
const citationSourceMessageId = ref<string | null>(null)
const activeCitationKey = ref<string | null>(null)
const selectedCitation = ref<ChatCitation | null>(null)

const isLoadingConversations = ref(false)
const isLoadingMessages = ref(false)
const isCreatingConversation = ref(false)
const isSendingQuestion = ref(false)
const errorMessage = ref('')
const noticeMessage = ref('')

const canSendQuestion = computed(
  () =>
    selectedConversation.value !== null &&
    chatDraft.value.trim().length > 0 &&
    !isSendingQuestion.value,
)

onMounted(() => {
  void refreshConversations()
})

async function refreshConversations(selectId?: string) {
  isLoadingConversations.value = true
  try {
    const page = await listConversations(1, 50)
    conversations.value = page.items
    const nextId = selectId ?? selectedConversation.value?.id ?? page.items[0]?.id
    if (nextId !== undefined) {
      await selectConversation(nextId)
    } else {
      selectedConversation.value = null
      syncCitationContext(null)
    }
  } catch (error) {
    showError(error)
  } finally {
    isLoadingConversations.value = false
  }
}

async function startConversation() {
  clearMessages()
  isCreatingConversation.value = true
  try {
    const conversation = await createConversation('知识库问答')
    noticeMessage.value = '会话已创建'
    await refreshConversations(conversation.id)
  } catch (error) {
    showError(error)
  } finally {
    isCreatingConversation.value = false
  }
}

async function selectConversation(conversationId: string) {
  isLoadingMessages.value = true
  try {
    selectedConversation.value = await getConversation(conversationId)
    syncCitationContext(selectedConversation.value)
  } catch (error) {
    showError(error)
  } finally {
    isLoadingMessages.value = false
  }
}

async function sendQuestion() {
  const conversation = selectedConversation.value
  const question = chatDraft.value.trim()
  if (conversation === null || question.length === 0) {
    return
  }
  clearMessages()
  isSendingQuestion.value = true
  chatDraft.value = ''
  selectedConversation.value = {
    ...conversation,
    messages: [...conversation.messages, optimisticMessage(conversation.id, 'user', question, 'completed')],
  }
  try {
    await streamChatAnswer(conversation.id, question, handleChatEvent)
    await selectConversation(conversation.id)
  } catch (error) {
    showError(error)
  } finally {
    isSendingQuestion.value = false
    streamingMessageId.value = null
  }
}

function handleChatEvent(event: ChatSseEvent) {
  if (selectedConversation.value === null || event.conversation_id !== selectedConversation.value.id) {
    return
  }
  const messageId = event.message_id ?? streamingMessageId.value
  if (event.event_type === 'start' && event.message_id !== null) {
    streamingMessageId.value = event.message_id
    upsertChatMessage(optimisticMessage(event.conversation_id, 'assistant', '', 'streaming', event.message_id))
  }
  if (event.event_type === 'delta') {
    appendAssistantDelta(messageId, event.delta ?? '')
  }
  if (event.event_type === 'citation' && event.citation !== null) {
    appendAssistantCitation(messageId, event.citation)
  }
  if (event.event_type === 'done' && messageId !== null) {
    upsertChatMessage(
      optimisticMessage(event.conversation_id, 'assistant', event.answer ?? '', 'completed', messageId),
    )
    noticeMessage.value = '回答完成'
  }
  if (event.event_type === 'error' && messageId !== null) {
    upsertChatMessage(
      optimisticMessage(
        event.conversation_id,
        'assistant',
        '',
        'failed',
        messageId,
        event.error_message ?? '回答失败',
      ),
    )
    errorMessage.value = event.error_message ?? '回答失败'
  }
}

function upsertChatMessage(message: ChatMessage) {
  if (selectedConversation.value === null) {
    return
  }
  const messages = [...selectedConversation.value.messages]
  const index = messages.findIndex((item) => item.id === message.id)
  if (index >= 0) {
    const previous = messages[index]
    messages.splice(index, 1, {
      ...previous,
      ...message,
      citations: message.citations.length > 0 ? message.citations : previous.citations,
    })
  } else {
    messages.push(message)
  }
  selectedConversation.value = { ...selectedConversation.value, messages }
}

function appendAssistantDelta(messageId: string | null, delta: string) {
  if (selectedConversation.value === null || messageId === null || delta.length === 0) {
    return
  }
  const messages = selectedConversation.value.messages.map((message) =>
    message.id === messageId
      ? { ...message, content: `${message.content}${delta}`, status: 'streaming' }
      : message,
  )
  selectedConversation.value = { ...selectedConversation.value, messages }
}

function appendAssistantCitation(messageId: string | null, citation: ChatCitation) {
  if (selectedConversation.value === null || messageId === null) {
    return
  }
  const messages = selectedConversation.value.messages.map((message) =>
    message.id === messageId ? { ...message, citations: [...message.citations, citation] } : message,
  )
  selectedConversation.value = { ...selectedConversation.value, messages }
  citationSourceMessageId.value = messageId
  activeCitationKey.value = citationKey(messageId, citation)
}

function optimisticMessage(
  conversationId: string,
  role: ChatMessage['role'],
  content: string,
  status: string,
  id = `local-${role}-${Date.now()}`,
  error: string | null = null,
): ChatMessage {
  const now = new Date().toISOString()
  return {
    id,
    conversation_id: conversationId,
    role,
    content,
    status,
    error_message: error,
    citations: [],
    created_at: now,
    updated_at: now,
  }
}

function syncCitationContext(conversation: ConversationDetail | null) {
  const latestCitationMessage =
    conversation === null
      ? null
      : [...conversation.messages].reverse().find((message) => message.citations.length > 0) ?? null
  citationSourceMessageId.value = latestCitationMessage?.id ?? null
  activeCitationKey.value =
    latestCitationMessage?.citations[0] !== undefined
      ? citationKey(latestCitationMessage.id, latestCitationMessage.citations[0])
      : null
}

function focusCitation(messageId: string, citation: ChatCitation) {
  citationSourceMessageId.value = messageId
  activeCitationKey.value = citationKey(messageId, citation)
  selectedCitation.value = citation
}

function closeCitationModal() {
  selectedCitation.value = null
}

function showError(error: unknown) {
  if (error instanceof DocFlowApiError) {
    errorMessage.value = error.message
    return
  }
  errorMessage.value = '操作失败，请稍后重试'
}

function clearMessages() {
  errorMessage.value = ''
  noticeMessage.value = ''
}
</script>

<template>
  <section class="chat-workspace-grid" id="chat" aria-label="知识库问答">
    <div v-if="errorMessage || noticeMessage" class="chat-toolbar">
      <ErrorNotice
        v-if="errorMessage"
        :message="errorMessage"
        retry-label="刷新会话"
        @retry="refreshConversations()"
      />
      <p v-if="errorMessage" class="visually-hidden" role="alert">{{ errorMessage }}</p>
      <p v-if="noticeMessage" class="message success" role="status">{{ noticeMessage }}</p>
    </div>

    <ConversationList
      :conversations="conversations"
      :selected-conversation-id="selectedConversation?.id"
      :is-loading="isLoadingConversations"
      :is-creating="isCreatingConversation"
      @refresh="refreshConversations()"
      @create="startConversation"
      @select="selectConversation"
    />

    <div class="chat-panel">
      <div class="chat-panel-head">
        <div>
          <h2>问答区域</h2>
          <p>紧凑视图，缩小消息留白，方便展示更多历史对话与引用。</p>
        </div>
        <NTag type="success" :bordered="false">已连接知识库</NTag>
      </div>

      <ChatThread
        :selected-conversation="selectedConversation"
        :is-loading-messages="isLoadingMessages"
        :active-citation-key="activeCitationKey"
        :get-role-label="messageRoleLabel"
        :get-status-label="messageStatusLabel"
        :get-status-tone="messageStatusTone"
        :get-citation-title="citationTitle"
        :get-citation-key="citationKey"
        @select-citation="focusCitation"
      />

      <ChatComposer
        :model-value="chatDraft"
        :disabled="selectedConversation === null || isSendingQuestion"
        :can-send="canSendQuestion"
        :streaming-message-id="streamingMessageId"
        @update:model-value="chatDraft = $event"
        @submit="sendQuestion"
      />
    </div>

    <NModal
      :show="selectedCitation !== null"
      preset="card"
      class="citation-detail-modal"
      :title="selectedCitation ? citationTitle(selectedCitation) : '引用详情'"
      :bordered="false"
      @update:show="(value) => { if (!value) closeCitationModal() }"
    >
      <NDescriptions v-if="selectedCitation" bordered :column="1" label-placement="left">
        <NDescriptionsItem label="文档标题">
          {{ selectedCitation.document_title ?? '未命名文档' }}
        </NDescriptionsItem>
        <NDescriptionsItem label="章节">
          {{ selectedCitation.section_title ?? '-' }}
        </NDescriptionsItem>
        <NDescriptionsItem label="片段">
          <p class="citation-excerpt">{{ selectedCitation.excerpt ?? '暂无片段内容' }}</p>
        </NDescriptionsItem>
        <NDescriptionsItem label="Chunk ID">
          {{ selectedCitation.chunk_id ?? '-' }}
        </NDescriptionsItem>
        <NDescriptionsItem label="Document ID">
          {{ selectedCitation.document_id ?? '-' }}
        </NDescriptionsItem>
        <NDescriptionsItem label="Version ID">
          {{ selectedCitation.document_version_id ?? '-' }}
        </NDescriptionsItem>
        <NDescriptionsItem label="Rank">
          {{ selectedCitation.rank }}
        </NDescriptionsItem>
      </NDescriptions>
    </NModal>
  </section>
</template>

<style scoped>
.chat-workspace-grid {
  display: grid;
  grid-template-columns: 260px minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}

.chat-toolbar {
  grid-column: 1 / -1;
  display: flex;
  gap: 12px;
  align-items: center;
  justify-content: flex-end;
}

.chat-toolbar .error-notice,
.chat-toolbar .message {
  flex: 1 1 auto;
}

.chat-panel {
  display: flex;
  flex-direction: column;
  min-width: 0;
  height: 660px;
  padding: 18px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}

.chat-panel-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  padding-bottom: 14px;
}

.chat-panel-head h2 {
  margin: 0;
}

.chat-panel-head p {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.5;
}

@media (max-width: 1180px) {
  .chat-workspace-grid {
    grid-template-columns: 1fr;
  }

  .chat-toolbar {
    justify-content: flex-start;
  }

  .chat-panel {
    height: auto;
    min-height: 560px;
  }
}

@media (max-width: 640px) {
  .chat-panel-head {
    flex-direction: column;
  }
}

.citation-detail-modal {
  width: min(720px, calc(100vw - 32px));
}

.citation-excerpt {
  margin: 0;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  line-height: 1.65;
}
</style>
