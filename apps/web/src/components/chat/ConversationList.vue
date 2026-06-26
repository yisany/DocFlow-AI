<script setup lang="ts">
import { NButton } from 'naive-ui'

import EmptyState from '../common/EmptyState.vue'
import LoadingBlock from '../common/LoadingBlock.vue'
import type { Conversation } from '../../api/types'

const emit = defineEmits<{
  create: []
  refresh: []
  select: [conversationId: string]
}>()

const props = defineProps<{
  conversations: Conversation[]
  selectedConversationId?: string
  isLoading: boolean
  isCreating: boolean
}>()
</script>

<template>
  <aside class="conversation-list" aria-label="会话列表">
    <div class="chat-subheading">
      <div class="conversation-heading">
        <strong>会话列表</strong>
        <small>创建或选择会话后提问。</small>
      </div>
      <div class="conversation-actions">
        <NButton text type="primary" @click="emit('refresh')" :disabled="isLoading">刷新</NButton>
        <NButton size="small" type="primary" :loading="isCreating" @click="emit('create')">新建</NButton>
      </div>
    </div>

    <LoadingBlock v-if="isLoading" title="正在加载会话" :lines="3" compact />
    <EmptyState
      v-else-if="props.conversations.length === 0"
      title="暂无会话"
      description="无会话时展示新建会话引导。"
    />
    <button
      v-for="conversation in props.conversations"
      v-else
      :key="conversation.id"
      class="conversation-row"
      :class="{ selected: conversation.id === props.selectedConversationId }"
      type="button"
      @click="emit('select', conversation.id)"
    >
      <span>
        <strong>{{ conversation.title ?? '知识库问答' }}</strong>
      </span>
    </button>
  </aside>
</template>

<style scoped>
.conversation-list {
  min-width: 0;
  padding: 18px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}

.conversation-heading {
  display: grid;
  gap: 4px;
}

.conversation-heading small {
  color: var(--muted);
  font-size: 12px;
  font-weight: 400;
}

.conversation-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.conversation-row {
  min-height: 68px;
  margin-bottom: 8px;
}

.conversation-row:last-child {
  margin-bottom: 0;
}
</style>
