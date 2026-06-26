import type {
  Artifact,
  DocumentDetail,
  DocumentListItem,
  IndexingRecord,
  ParseJob,
} from '../../api/types'

export type DrawerType = 'versions' | 'parse' | 'indexing'
export type ParseDisplayStatus = 'uploaded' | 'parsing' | 'done' | 'fail'
export type DocumentLifecycleStatus = 'active' | 'deleted' | 'disabled' | 'error'

export interface DocumentManagementRow {
  id: string
  title: string
  createdAt: string
  documentStatus: DocumentLifecycleStatus
  parseStatus: ParseDisplayStatus
  indexingStatus: string
  document: DocumentListItem
  detail: DocumentDetail | null
  parseJobs: ParseJob[]
  artifacts: Artifact[]
  indexingRecords: IndexingRecord[]
}
