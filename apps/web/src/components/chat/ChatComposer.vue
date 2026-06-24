<script setup lang="ts">
import { NButton } from 'naive-ui'

defineProps<{
  modelValue: string
  disabled: boolean
  canSend: boolean
  streamingMessageId: string | null
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
  submit: []
}>()
</script>

<template>
  <form class="chat-composer" @submit.prevent="emit('submit')">
    <label class="visually-hidden" for="chat-question">输入问题</label>
    <textarea
      id="chat-question"
      :value="modelValue"
      rows="3"
      placeholder="基于当前知识库提问"
      :disabled="disabled"
      @input="emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
    ></textarea>
    <div class="composer-actions">
      <span>{{ streamingMessageId ? '正在接收流式回答' : 'SSE /api' }}</span>
      <NButton class="primary-action" type="primary" round attr-type="submit" :disabled="!canSend">
        发送问题
      </NButton>
    </div>
  </form>
</template>
