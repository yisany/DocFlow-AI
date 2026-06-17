import type {
  ApiErrorEnvelope,
  Artifact,
  DocumentDetail,
  DocumentListItem,
  DocumentUploadResponse,
  IndexingRecord,
  PageResponse,
  ParseJob,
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

export async function createParseJob(documentId: string): Promise<ParseJob> {
  return requestJson(`/documents/${documentId}/parse`, { method: 'POST' })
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

export async function listArtifacts(documentId: string): Promise<Artifact[]> {
  return requestJson(`/documents/${documentId}/artifacts`)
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

export function uploadDocument(
  file: File,
  onProgress?: (progress: UploadProgress) => void,
): Promise<DocumentUploadResponse> {
  return new Promise((resolve, reject) => {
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
