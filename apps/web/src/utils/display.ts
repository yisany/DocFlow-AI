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
    parsing: '解析中',
    parsed: '解析完成',
    indexed: '入库完成',
    failed: '解析失败',
  }
  return labels[status ?? ''] ?? '待处理'
}

export function documentStatusTone(status?: string): Tone {
  const toneMap: Record<string, Tone> = {
    uploaded: 'neutral',
    parsing: 'info',
    parsed: 'success',
    indexed: 'success',
    failed: 'error',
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
  return indexed ? 'indexed' : document.status
}

export function indexingStatusLabel(status?: string) {
  const labels: Record<string, string> = {
    pending: '待提交',
    submitting: '提交中',
    parsing: '解析中',
    indexing: '入库中',
    ready: '入库完成',
    failed: '入库失败',
    superseded: '已替换',
  }
  return labels[status ?? ''] ?? '未入库'
}

export function indexingStatusTone(status?: string): Tone {
  const toneMap: Record<string, Tone> = {
    pending: 'neutral',
    submitting: 'info',
    parsing: 'info',
    indexing: 'info',
    ready: 'success',
    failed: 'error',
    superseded: 'warning',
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
  return status === 'pending' || status === 'submitting' || status === 'parsing' || status === 'indexing'
}
