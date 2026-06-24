<script setup lang="ts">
import { NCard } from 'naive-ui'

import DocumentDetailPanel from '../components/document/DocumentDetailPanel.vue'
import DocumentList from '../components/document/DocumentList.vue'
import MarkdownPreview from '../components/document/MarkdownPreview.vue'
import UploadPanel from '../components/document/UploadPanel.vue'
import type { Artifact, DocumentDetail, DocumentListItem, DocumentVersion, ParseJob } from '../api/types'

defineProps<{
  documents: DocumentListItem[]
  selectedDocument: DocumentDetail | null
  selectedVersion: DocumentVersion | null
  selectedDocumentDisplayStatus?: string
  currentJob: ParseJob | null
  artifacts: Artifact[]
  markdownArtifact?: Artifact
  downloadableArtifacts: Artifact[]
  markdownPreview: string
  isLoadingDocuments: boolean
  isLoadingArtifacts: boolean
  isUploading: boolean
  uploadProgress: number | null
  canStartParse: boolean
  canRetry: boolean
  getStatusLabel: (status?: string) => string
  getStatusTone: (
    status?: string,
  ) => 'neutral' | 'info' | 'success' | 'warning' | 'error'
  getDisplayStatus: (document: DocumentListItem) => string | undefined
  getDownloadUrl: (artifactId: string) => string
  formatBytes: (bytes?: number) => string
}>()

const emit = defineEmits<{
  openPicker: []
  fileInputChange: [event: Event]
  dropFile: [file: File]
  refreshDocuments: []
  selectDocument: [documentId: string]
  startParse: []
  retryParse: []
  goPublishing: []
}>()
</script>

<template>
  <div class="document-workbench">
    <UploadPanel
      :is-uploading="isUploading"
      :upload-progress="uploadProgress"
      @open-picker="emit('openPicker')"
      @drop-file="emit('dropFile', $event)"
    >
      <template #input>
        <input
          id="doc-upload-input"
          class="visually-hidden"
          type="file"
          accept=".docx"
          @change="emit('fileInputChange', $event)"
        />
      </template>
    </UploadPanel>

    <section class="workspace-grid">
      <NCard class="document-list" aria-label="文档列表" :bordered="false">
        <DocumentList
          :documents="documents"
          :selected-document-id="selectedDocument?.id"
          :is-loading="isLoadingDocuments"
          :get-status-label="getStatusLabel"
          :get-status-tone="getStatusTone"
          :get-display-status="getDisplayStatus"
          @refresh="emit('refreshDocuments')"
          @select="emit('selectDocument', $event)"
          @upload="emit('openPicker')"
        />
      </NCard>

      <NCard class="detail-panel" aria-label="文档详情" :bordered="false">
        <DocumentDetailPanel
          :selected-document="selectedDocument"
          :selected-version="selectedVersion"
          :current-job="currentJob"
          :selected-document-display-status="selectedDocumentDisplayStatus"
          :can-start-parse="canStartParse"
          :can-retry="canRetry"
          :format-bytes="formatBytes"
          :get-status-label="getStatusLabel"
          :get-status-tone="getStatusTone"
          @start-parse="emit('startParse')"
          @retry-parse="emit('retryParse')"
          @go-publishing="emit('goPublishing')"
        />
      </NCard>
    </section>

    <NCard class="artifacts workspace-section" id="artifacts" aria-label="解析产物" :bordered="false">
      <MarkdownPreview
        :artifacts="artifacts"
        :markdown-artifact="markdownArtifact"
        :downloadable-artifacts="downloadableArtifacts"
        :markdown-preview="markdownPreview"
        :is-loading-artifacts="isLoadingArtifacts"
        :get-download-url="getDownloadUrl"
        :format-bytes="formatBytes"
      />
    </NCard>
  </div>
</template>
