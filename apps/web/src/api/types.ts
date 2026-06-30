export interface ApiErrorBody {
  code: string
  message: string
  stage?: string
  retryable?: boolean
  user_action?: string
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
  status: DocumentStatus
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
  status: DocumentStatus
  latest_version: DocumentVersion
  created_at: string
}

export interface DocumentOneClickResponse {
  document: DocumentUploadResponse
  parse_job: ParseJob
  indexing_record: IndexingRecord | null
}

export interface ParseJob {
  id: string
  document_version_id: string
  status: ParseStatus
  progress_percent: number
  error_message: string | null
  routing_snapshot: RoutingSnapshot | null
  quality_report: ParseQualityReport | null
  pipeline_error: PipelineErrorSummary | null
  created_at: string
  updated_at: string
}

export type QualityLevel = 'ok' | 'warning' | 'degraded' | 'failed'

export interface ParseQualityReport {
  quality_level: QualityLevel
  metrics: {
    extracted_block_count: number
    block_count: number
    text_character_count: number
    heading_count: number
    table_count: number
    media_count: number
    missing_location_count: number
    suspicious_text_count: number
    dangling_resource_count: number
  }
  warnings: string[]
  failed_checks: string[]
  checker_version: string
}

export interface PipelineErrorSummary {
  stage: string
  code: string
  message: string
  retryable: boolean
  user_action: string
}

export interface ParseRoutingOverride {
  document_type?: 'generic' | 'job_guide'
  profile?: 'generic' | 'job-guide'
  parser_id?: 'docx' | 'markdown' | 'text'
}

export interface RoutingSnapshot {
  schema_version: string
  format: string
  classification_result: {
    document_type: string
    confidence: number
    source: string
    evidence: string[]
    classifier_version: string
  }
  routing_decision: {
    parser_id: string
    profile: string
    source: string
    reason: string
    override_mode: string
    validated_by: string[]
    router_version: string
  }
  selected_parser_version: string
  selected_processor_version: string
}

export interface IndexingRecord {
  id: string
  document_version_id: string
  status: ProcessStatus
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

export type DocumentStatus =
  | 'uploaded'
  | 'upload_fail'
  | 'parsing'
  | 'parsed'
  | 'parse_fail'
  | 'processing'
  | 'completed'
  | 'process_fail'

export type ParseStatus = 'uploaded' | 'parsing' | 'cancel' | 'done' | 'fail'

export type ProcessStatus = 'unstart' | 'running' | 'cancel' | 'done' | 'fail'

export interface Conversation {
  id: string
  title: string | null
  ragflow_dataset_id: string
  created_at: string
  updated_at: string
}

export interface ConversationDetail extends Conversation {
  messages: ChatMessage[]
}

export interface ChatCitation {
  id?: string
  message_id?: string
  document_id: string | null
  document_version_id: string | null
  document_title: string | null
  section_title: string | null
  chunk_id: string | null
  excerpt: string | null
  rank: number
  source_snapshot: Record<string, unknown> | null
  created_at?: string
}

export interface ChatMessage {
  id: string
  conversation_id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  status: string
  error_message: string | null
  citations: ChatCitation[]
  created_at: string
  updated_at: string
}

export type ChatSseEventType = 'start' | 'delta' | 'citation' | 'done' | 'error'

export interface ChatSseEvent {
  conversation_id: string
  message_id: string | null
  event_type: ChatSseEventType
  delta: string | null
  answer: string | null
  citation: ChatCitation | null
  error_message: string | null
}
