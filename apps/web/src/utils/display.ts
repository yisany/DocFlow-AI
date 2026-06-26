import type { ChatCitation, DocumentDetail, DocumentListItem } from '../api/types'

export type Tone = 'neutral' | 'info' | 'success' | 'warning' | 'error'

export function formatBytes(bytes?: number) {
  if (bytes === undefined) {
    return '0 KB'
  }
  if (bytes < 1024 * 1024) {
    return `${Math.max(1, Math.round(bytes / 1024))} KB`
  }
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

export function documentStatusLabel(status?: string) {
  const labels: Record<string, string> = {
    uploaded: '待解析',
    upload_fail: '上传失败',
    parsing: '解析中',
    parsed: '解析完成',
    parse_fail: '解析失败',
    processing: '入库中',
    completed: '入库完成',
    process_fail: '入库失败',
  }
  return labels[status ?? ''] ?? '待处理'
}

export function documentStatusTone(status?: string): Tone {
  const toneMap: Record<string, Tone> = {
    uploaded: 'neutral',
    upload_fail: 'error',
    parsing: 'info',
    parsed: 'success',
    parse_fail: 'error',
    processing: 'info',
    completed: 'success',
    process_fail: 'error',
  }
  return toneMap[status ?? ''] ?? 'warning'
}

export function documentDisplayStatus(
  document?: DocumentListItem | DocumentDetail | null,
  indexed = false,
) {
  if (document === undefined || document === null) {
    return undefined
  }
  return indexed ? 'completed' : document.status
}

export function indexingStatusLabel(status?: string) {
  const labels: Record<string, string> = {
    unstart: '待入库',
    running: '入库中',
    cancel: '已取消',
    done: '入库完成',
    fail: '入库失败',
  }
  return labels[status ?? ''] ?? '未入库'
}

export function indexingStatusTone(status?: string): Tone {
  const toneMap: Record<string, Tone> = {
    unstart: 'neutral',
    running: 'info',
    cancel: 'warning',
    done: 'success',
    fail: 'error',
  }
  return toneMap[status ?? ''] ?? 'warning'
}

export function messageRoleLabel(role: string) {
  const labels: Record<string, string> = {
    user: '用户',
    assistant: '助手',
    system: '系统',
  }
  return labels[role] ?? role
}

export function messageStatusLabel(status?: string) {
  const labels: Record<string, string> = {
    pending: '等待中',
    streaming: '回答中',
    completed: '已回答',
    failed: '回答失败',
    cancelled: '已取消',
  }
  return labels[status ?? ''] ?? '未知'
}

export function messageStatusTone(status?: string): Tone {
  const toneMap: Record<string, Tone> = {
    pending: 'neutral',
    streaming: 'info',
    completed: 'success',
    failed: 'error',
    cancelled: 'warning',
  }
  return toneMap[status ?? ''] ?? 'warning'
}

export function citationTitle(citation: ChatCitation) {
  return citation.document_title ?? citation.section_title ?? citation.chunk_id ?? '未命名来源'
}

export function citationKey(messageId: string, citation: ChatCitation) {
  return `${messageId}:${citation.id ?? citation.rank}:${citation.chunk_id ?? citation.document_id ?? 'none'}`
}

export function isIndexingActive(status?: string) {
  return status === 'unstart' || status === 'running'
}
