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
    <div class="upload-icon" aria-hidden="true">↑</div>
    <div class="upload-copy">
      <div>
        <h2>上传 DOCX 文档</h2>
        <p>拖拽文件到此处，或点击选择文件。上传后可创建解析任务并查看 Markdown 产物。</p>
      </div>
    </div>
    <div class="upload-actions">
      <span v-if="uploadProgress !== null" class="upload-progress">{{ uploadProgress }}%</span>
      <NButton type="primary" @click="emit('openPicker')" :disabled="isUploading">选择 DOCX</NButton>
    </div>
  </section>
</template>

<style scoped>
.upload-zone {
  display: grid;
  place-items: center;
  gap: 10px;
  min-height: 190px;
  padding: 22px;
  text-align: center;
  background: #f6f9ff;
  border: 1.5px dashed #bdd2f7;
  border-radius: var(--radius);
  box-shadow: none;
}

.upload-zone.dragging,
.upload-zone:hover {
  border-color: var(--brand-2);
  background: #f0f6ff;
}

.upload-icon {
  display: grid;
  width: 42px;
  height: 42px;
  place-items: center;
  color: var(--brand-2);
  background: #fff;
  border: 1px solid #d5e5ff;
  border-radius: 50%;
  font-size: 28px;
  font-weight: 800;
}

.upload-copy h2 {
  margin: 0 0 5px;
  font-size: 16px;
}

.upload-copy p {
  max-width: 320px;
  margin: 0;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.55;
}

.upload-actions {
  display: flex;
  gap: 10px;
  align-items: center;
  justify-content: center;
  margin-top: 4px;
}
</style>
