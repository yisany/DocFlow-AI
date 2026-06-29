import type {
  ApiErrorEnvelope,
  Artifact,
  ChatSseEvent,
  Conversation,
  ConversationDetail,
  DocumentDetail,
  DocumentListItem,
  DocumentOneClickResponse,
  DocumentUploadResponse,
  DocumentVersion,
  IndexingRecord,
  PageResponse,
  ParseJob,
  ParseRoutingOverride,
  UploadProgress,
} from './types'

const API_PREFIX = '/api'

export class DocFlowApiError extends Error {
  constructor(
    public readonly code: string,
    message: string,
    public readonly status: number,
  ) {
    super(message)
    this.name = 'DocFlowApiError'
  }
}

export async function listDocuments(page = 1, pageSize = 20): Promise<PageResponse<DocumentListItem>> {
  return requestJson(`/documents?page=${page}&page_size=${pageSize}`)
}

export async function getDocument(documentId: string): Promise<DocumentDetail> {
  return requestJson(`/documents/${documentId}`)
}

export async function deleteDocument(documentId: string): Promise<void> {
  await requestEmpty(`/documents/${documentId}`, { method: 'DELETE' })
}

export async function createParseJob(
  documentId: string,
  routingOverride?: ParseRoutingOverride,
): Promise<ParseJob> {
  return requestJson(`/documents/${documentId}/parse`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(routingOverride ?? {}),
  })
}

export async function listDocumentParseJobs(documentId: string): Promise<ParseJob[]> {
  return requestJson(`/documents/${documentId}/parse-jobs`)
}

export async function getParseJob(parseJobId: string): Promise<ParseJob> {
  return requestJson(`/parse-jobs/${parseJobId}`)
}

export async function retryParseJob(parseJobId: string): Promise<ParseJob> {
  return requestJson(`/parse-jobs/${parseJobId}/retry`, { method: 'POST' })
}

export async function createIndexingRecord(documentVersionId: string): Promise<IndexingRecord> {
  return requestJson(`/document-versions/${documentVersionId}/indexing`, { method: 'POST' })
}

export async function listIndexingRecords(documentVersionId: string): Promise<IndexingRecord[]> {
  return requestJson(`/document-versions/${documentVersionId}/indexing`)
}

export async function retryIndexingRecord(indexingRecordId: string): Promise<IndexingRecord> {
  return requestJson(`/indexing-records/${indexingRecordId}/retry`, { method: 'POST' })
}

export async function syncIndexingRecord(indexingRecordId: string): Promise<IndexingRecord> {
  return requestJson(`/indexing-records/${indexingRecordId}/sync`, { method: 'POST' })
}

export async function listArtifacts(documentId: string): Promise<Artifact[]> {
  return requestJson(`/documents/${documentId}/artifacts`)
}

export async function createConversation(title?: string): Promise<Conversation> {
  return requestJson('/conversations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  })
}

export async function listConversations(page = 1, pageSize = 20): Promise<PageResponse<Conversation>> {
  return requestJson(`/conversations?page=${page}&page_size=${pageSize}`)
}

export async function getConversation(conversationId: string): Promise<ConversationDetail> {
  return requestJson(`/conversations/${conversationId}`)
}

export async function streamChatAnswer(
  conversationId: string,
  question: string,
  onEvent: (event: ChatSseEvent) => void,
): Promise<void> {
  const response = await fetch(`${API_PREFIX}/conversations/${conversationId}/chat/stream`, {
    method: 'POST',
    headers: {
      Accept: 'text/event-stream',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ question }),
  })
  if (!response.ok) {
    throw await toApiError(response)
  }
  if (response.body === null) {
    throw new DocFlowApiError('stream_unavailable', '浏览器不支持流式响应', response.status)
  }
  await readSseStream(response.body, onEvent)
}

export async function fetchArtifactText(artifactId: string): Promise<string> {
  const response = await fetch(artifactDownloadUrl(artifactId))
  if (!response.ok) {
    throw await toApiError(response)
  }
  return response.text()
}

export function artifactDownloadUrl(artifactId: string): string {
  return `${API_PREFIX}/artifacts/${artifactId}/download`
}

export function documentVersionDownloadUrl(documentVersionId: string): string {
  return `${API_PREFIX}/document-versions/${documentVersionId}/download`
}

export async function setCurrentDocumentVersion(documentVersionId: string): Promise<DocumentVersion> {
  return requestJson(`/document-versions/${documentVersionId}/set-current`, { method: 'POST' })
}

export function uploadDocument(
  file: File,
  onProgress?: (progress: UploadProgress) => void,
): Promise<DocumentUploadResponse> {
  return new Promise((resolve, reject) => {
    // 上传进度需要依赖 XHR 的 progress 事件；fetch 目前不适合这里的 UI 反馈需求。
    const request = new XMLHttpRequest()
    const form = new FormData()
    form.append('file', file)

    request.open('POST', `${API_PREFIX}/documents`)
    request.responseType = 'json'

    request.upload.onprogress = (event) => {
      if (!event.lengthComputable || onProgress === undefined) {
        return
      }
      onProgress({
        loaded: event.loaded,
        total: event.total,
        percent: Math.round((event.loaded / event.total) * 100),
      })
    }

    request.onload = () => {
      if (request.status >= 200 && request.status < 300) {
        resolve(request.response as DocumentUploadResponse)
        return
      }
      reject(errorFromBody(request.response as ApiErrorEnvelope | null, request.status))
    }
    request.onerror = () => {
      reject(new DocFlowApiError('network_error', '网络请求失败', 0))
    }
    request.send(form)
  })
}

export function oneClickDocumentWorkflow(
  file: File,
  onProgress?: (progress: UploadProgress) => void,
): Promise<DocumentOneClickResponse> {
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest()
    const form = new FormData()
    form.append('file', file)

    request.open('POST', `${API_PREFIX}/documents/one-click`)
    request.responseType = 'json'

    request.upload.onprogress = (event) => {
      if (!event.lengthComputable || onProgress === undefined) {
        return
      }
      onProgress({
        loaded: event.loaded,
        total: event.total,
        percent: Math.round((event.loaded / event.total) * 100),
      })
    }

    request.onload = () => {
      if (request.status >= 200 && request.status < 300) {
        resolve(request.response as DocumentOneClickResponse)
        return
      }
      reject(errorFromBody(request.response as ApiErrorEnvelope | null, request.status))
    }
    request.onerror = () => {
      reject(new DocFlowApiError('network_error', '网络请求失败', 0))
    }
    request.send(form)
  })
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_PREFIX}${path}`, {
    headers: { Accept: 'application/json', ...init?.headers },
    ...init,
  })
  if (!response.ok) {
    throw await toApiError(response)
  }
  return response.json() as Promise<T>
}

async function requestEmpty(path: string, init?: RequestInit): Promise<void> {
  const response = await fetch(`${API_PREFIX}${path}`, {
    headers: { Accept: 'application/json', ...init?.headers },
    ...init,
  })
  if (!response.ok) {
    throw await toApiError(response)
  }
}

async function readSseStream(
  body: ReadableStream<Uint8Array>,
  onEvent: (event: ChatSseEvent) => void,
): Promise<void> {
  const reader = body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { value, done } = await reader.read()
    if (done) {
      break
    }
    buffer += decoder.decode(value, { stream: true })
    // 一个 chunk 里可能包含多条事件，也可能只包含半条事件，需要用空行分帧并保留尾部残片。
    const parts = buffer.split('\n\n')
    buffer = parts.pop() ?? ''
    for (const part of parts) {
      const event = parseSseEvent(part)
      if (event !== null) {
        onEvent(event)
      }
    }
  }
  buffer += decoder.decode()
  const event = parseSseEvent(buffer)
  if (event !== null) {
    onEvent(event)
  }
}

function parseSseEvent(block: string): ChatSseEvent | null {
  const dataLine = block
    .split('\n')
    .find((line) => line.startsWith('data: '))
  if (dataLine === undefined) {
    return null
  }
  // 当前后端约定只使用 data 行承载 JSON 负载，没有额外 event/id 字段。
  return JSON.parse(dataLine.slice('data: '.length)) as ChatSseEvent
}

async function toApiError(response: Response): Promise<DocFlowApiError> {
  let body: ApiErrorEnvelope | null = null
  try {
    body = (await response.json()) as ApiErrorEnvelope
  } catch {
    body = null
  }
  return errorFromBody(body, response.status)
}

function errorFromBody(body: ApiErrorEnvelope | null, status: number): DocFlowApiError {
  const error = body?.detail?.error
  return new DocFlowApiError(
    error?.code ?? 'request_failed',
    error?.message ?? '请求失败',
    status,
  )
}
