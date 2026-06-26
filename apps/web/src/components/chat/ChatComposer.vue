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
      rows="1"
      placeholder="输入问题，例如：风管安装前需要准备哪些材料？"
      :disabled="disabled"
      @input="emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
    ></textarea>
    <div class="composer-actions">
      <NButton
        class="primary-action"
        type="primary"
        attr-type="submit"
        :loading="streamingMessageId !== null"
        :disabled="!canSend"
      >
        发送
      </NButton>
    </div>
  </form>
</template>

<style scoped>
.chat-composer textarea::placeholder {
  color: #94a3b8;
}
</style>
