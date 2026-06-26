<script setup lang="ts">
import EmptyState from '../common/EmptyState.vue'
import LoadingBlock from '../common/LoadingBlock.vue'
import StatusBadge from '../common/StatusBadge.vue'
import type { Artifact } from '../../api/types'

defineProps<{
  artifacts: Artifact[]
  markdownArtifact?: Artifact
  downloadableArtifacts: Artifact[]
  markdownPreview: string
  isLoadingArtifacts: boolean
  getDownloadUrl: (artifactId: string) => string
  formatBytes: (bytes?: number) => string
}>()
</script>

<template>
  <div class="markdown-preview-shell">
    <div class="section-heading">
      <div>
        <p class="eyebrow">ARTIFACTS</p>
        <h2>预览与下载</h2>
      </div>
      <span class="job-id">{{ artifacts.length }} 项</span>
    </div>

    <LoadingBlock v-if="isLoadingArtifacts" title="正在加载产物" :lines="5" />
    <EmptyState
      v-else-if="artifacts.length === 0"
      title="暂无解析产物"
      description="文档解析完成后，这里会显示 Markdown 预览和下载文件。"
    />
    <div v-else class="artifact-layout">
      <article class="markdown-preview">
        <div class="preview-heading">
          <strong>{{ markdownArtifact?.filename ?? 'Markdown 预览' }}</strong>
          <a
            v-if="markdownArtifact"
            class="text-action"
            :href="getDownloadUrl(markdownArtifact.id)"
            target="_blank"
            rel="noreferrer"
          >
            打开
          </a>
        </div>
        <pre>{{ markdownPreview || '暂无 Markdown 内容' }}</pre>
      </article>

      <div class="download-list">
        <a
          v-for="artifact in downloadableArtifacts"
          :key="artifact.id"
          class="download-row"
          :href="getDownloadUrl(artifact.id)"
        >
          <span class="download-copy">
            <strong class="download-name">{{ artifact.filename }}</strong>
            <small class="download-meta">
              {{ artifact.artifact_kind }} · {{ formatBytes(artifact.file_size_bytes) }}
            </small>
          </span>
          <StatusBadge label="下载" tone="info" />
        </a>
      </div>
    </div>
  </div>
</template>

<style scoped>
.download-list {
  display: grid;
  align-content: start;
  max-height: 420px;
  padding-right: 8px;
  overflow: auto;
}

.download-copy {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 12px;
  align-items: baseline;
  min-width: 0;
}

.download-name {
  min-width: 0;
  flex: 1 1 220px;
}

.download-meta {
  flex: 0 1 auto;
  white-space: nowrap;
  color: var(--muted);
}

@media (max-width: 760px) {
  .download-list {
    max-height: none;
    padding-right: 0;
  }

  .download-meta {
    white-space: normal;
  }
}
</style>
