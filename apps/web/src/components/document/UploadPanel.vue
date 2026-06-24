<script setup lang="ts">
import { ref } from 'vue'
import { NButton } from 'naive-ui'

defineProps<{
  isUploading: boolean
  uploadProgress: number | null
}>()

const emit = defineEmits<{
  openPicker: []
  dropFile: [file: File]
}>()

const isDragActive = ref(false)

function handleDrop(event: DragEvent) {
  isDragActive.value = false
  const file = event.dataTransfer?.files[0]
  if (file !== undefined) {
    emit('dropFile', file)
  }
}
</script>

<template>
  <section
    class="upload-zone"
    :class="{ dragging: isDragActive }"
    aria-label="上传文档"
    @dragover.prevent="isDragActive = true"
    @dragleave.prevent="isDragActive = false"
    @drop.prevent="handleDrop"
  >
    <slot name="input" />
    <div class="upload-copy">
      <span class="step-number">01</span>
      <div>
        <h2>上传 DOCX 并创建文档记录</h2>
        <p>选择或拖入 DOCX 文件，上传后可创建后台解析任务并查看产物。</p>
      </div>
    </div>
    <div class="upload-actions">
      <span v-if="uploadProgress !== null" class="upload-progress">{{ uploadProgress }}%</span>
      <NButton secondary round @click="emit('openPicker')" :disabled="isUploading">
        选择文件
      </NButton>
    </div>
  </section>
</template>
