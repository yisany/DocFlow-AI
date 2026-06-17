export interface ApiErrorBody {
  code: string
  message: string
}

export interface ApiErrorEnvelope {
  detail?: {
    error?: ApiErrorBody
  }
}

export interface PageResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

export interface DocumentVersion {
  id: string
  version_number: number
  original_filename: string
  file_size_bytes: number
  content_type: string | null
  created_at: string
}

export interface DocumentListItem {
  id: string
  title: string
  status: string
  latest_version: DocumentVersion | null
  created_at: string
  updated_at: string
}

export interface DocumentDetail extends DocumentListItem {
  versions: DocumentVersion[]
}

export interface DocumentUploadResponse {
  id: string
  title: string
  status: string
  latest_version: DocumentVersion
  created_at: string
}

export interface ParseJob {
  id: string
  document_version_id: string
  status: string
  progress_percent: number
  error_message: string | null
  created_at: string
  updated_at: string
}

export interface IndexingRecord {
  id: string
  document_version_id: string
  status: string
  ragflow_dataset_id: string
  ragflow_document_id: string | null
  external_status: string | null
  error_message: string | null
  retry_count: number
  is_current: boolean
  replaced_by_record_id: string | null
  created_at: string
  updated_at: string
}

export interface Artifact {
  id: string
  parse_job_id: string
  artifact_kind: string
  filename: string
  file_size_bytes: number
  content_type: string | null
  created_at: string
}

export interface UploadProgress {
  loaded: number
  total: number
  percent: number
}
