<script setup lang="ts">
import { NButton } from 'naive-ui'

import EmptyState from '../common/EmptyState.vue'
import LoadingBlock from '../common/LoadingBlock.vue'
import type { Conversation } from '../../api/types'

defineProps<{
  conversations: Conversation[]
  selectedConversationId?: string
  isLoading: boolean
}>()

const emit = defineEmits<{
  refresh: []
  select: [conversationId: string]
}>()
</script>

<template>
  <aside class="conversation-list" aria-label="会话列表">
    <div class="chat-subheading">
      <strong>会话</strong>
      <NButton text type="primary" @click="emit('refresh')" :disabled="isLoading">刷新</NButton>
    </div>
    <LoadingBlock v-if="isLoading" title="正在加载会话" :lines="3" compact />
    <EmptyState
      v-else-if="conversations.length === 0"
      title="暂无会话"
      description="先创建一个会话，再基于当前知识库提问。"
    />
    <button
      v-for="conversation in conversations"
      v-else
      :key="conversation.id"
      class="conversation-row"
      :class="{ selected: conversation.id === selectedConversationId }"
      type="button"
      @click="emit('select', conversation.id)"
    >
      <span>{{ conversation.title ?? '知识库问答' }}</span>
      <small>{{ conversation.ragflow_dataset_id }}</small>
    </button>
  </aside>
</template>
