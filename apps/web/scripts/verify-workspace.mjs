import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..')

const files = {
  app: await readFile(resolve(root, 'src/App.vue'), 'utf8'),
  client: await readFile(resolve(root, 'src/api/client.ts'), 'utf8'),
  types: await readFile(resolve(root, 'src/api/types.ts'), 'utf8'),
  polling: await readFile(resolve(root, 'src/composables/useParseJobPolling.ts'), 'utf8'),
  workbench: await readFile(resolve(root, 'src/pages/DocumentWorkbench.vue'), 'utf8'),
  publishingCenter: await readFile(resolve(root, 'src/pages/PublishingCenter.vue'), 'utf8'),
  uploadPanel: await readFile(resolve(root, 'src/components/document/UploadPanel.vue'), 'utf8'),
  documentList: await readFile(resolve(root, 'src/components/document/DocumentList.vue'), 'utf8'),
  detailPanel: await readFile(resolve(root, 'src/components/document/DocumentDetailPanel.vue'), 'utf8'),
  parseTimeline: await readFile(resolve(root, 'src/components/document/ParseJobTimeline.vue'), 'utf8'),
  markdownPreview: await readFile(resolve(root, 'src/components/document/MarkdownPreview.vue'), 'utf8'),
  publishableList: await readFile(resolve(root, 'src/components/publishing/PublishableDocumentList.vue'), 'utf8'),
  recordList: await readFile(resolve(root, 'src/components/publishing/IndexingRecordList.vue'), 'utf8'),
  detailDrawer: await readFile(resolve(root, 'src/components/publishing/IndexingDetailDrawer.vue'), 'utf8'),
}

const checks = [
  ['API client uses /api prefix', files.client.includes("API_PREFIX = '/api'")],
  ['Document upload API is available', files.client.includes('uploadDocument(')],
  ['Document listing API is available', files.client.includes('listDocuments(')],
  ['Parse job creation API is available', files.client.includes('createParseJob(')],
  ['Parse job retry API is available', files.client.includes('retryParseJob(')],
  ['Indexing creation API is available', files.client.includes('createIndexingRecord(')],
  ['Indexing listing API is available', files.client.includes('listIndexingRecords(')],
  ['Indexing retry API is available', files.client.includes('retryIndexingRecord(')],
  ['Artifact download URL is controlled', files.client.includes('artifactDownloadUrl(')],
  ['Conversation creation API is available', files.client.includes('createConversation(')],
  ['Conversation listing API is available', files.client.includes('listConversations(')],
  ['Conversation detail API is available', files.client.includes('getConversation(')],
  ['Chat stream API is available', files.client.includes('streamChatAnswer(')],
  ['Chat stream uses SSE accept header', files.client.includes("'text/event-stream'")],
  ['Chat stream parses server events', files.client.includes('parseSseEvent(')],
  ['Conversation type is declared', files.types.includes('export interface Conversation')],
  ['Chat message type is declared', files.types.includes('export interface ChatMessage')],
  ['Chat citation type is declared', files.types.includes('export interface ChatCitation')],
  ['Upload input accepts DOCX files', files.workbench.includes('accept=".docx"')],
  ['Drag and drop upload is wired', files.uploadPanel.includes('@drop.prevent="handleDrop"')],
  ['Document list empty state is rendered', files.documentList.includes('暂无文档')],
  ['Error feedback uses alert role', files.app.includes('role="alert"')],
  ['Success feedback uses status role', files.app.includes('role="status"')],
  ['Parse action is available', files.app.includes('@start-parse="startParse"')],
  ['Retry action is available', files.app.includes('@retry-parse="retryCurrentJob"')],
  ['Indexing action is available', files.app.includes('@submit-document="startIndexingForDocument"')],
  ['Indexing retry action is available', files.app.includes('@retry-record="retryIndexingRecordFromList"')],
  ['Chat workspace is rendered', files.app.includes('id="chat"')],
  ['Conversation refresh is wired', files.app.includes('@click="refreshConversations()"')],
  ['Conversation creation is wired', files.app.includes('@click="startConversation"')],
  ['Question submit is wired', files.app.includes('@submit.prevent="sendQuestion"')],
  ['Chat draft is bound to textarea', files.app.includes('v-model="chatDraft"')],
  ['Chat citations are rendered', files.app.includes('citation-list')],
  ['Chat error message is rendered', files.app.includes('message.error_message')],
  ['Indexing polling is bounded', files.app.includes('indexingPollAttempts.value >= 120')],
  ['Indexing polling cleans up on unmount', files.app.includes('onBeforeUnmount')],
  ['Markdown preview does not use v-html', !files.markdownPreview.includes('v-html')],
  ['Markdown preview uses text pre block', files.markdownPreview.includes('<pre>{{ markdownPreview')],
  ['Parse timeline component exists', files.detailPanel.includes('ParseJobTimeline')],
  ['Workbench page composes upload panel', files.workbench.includes('UploadPanel')],
  ['Workbench page composes document list', files.workbench.includes('DocumentList')],
  ['Workbench page composes detail panel', files.workbench.includes('DocumentDetailPanel')],
  ['Workbench page composes markdown preview', files.workbench.includes('MarkdownPreview')],
  ['Publishing center page exists', files.publishingCenter.includes('PublishableDocumentList')],
  ['Publishing center includes record list', files.publishingCenter.includes('IndexingRecordList')],
  ['Publishing center includes detail drawer', files.publishingCenter.includes('IndexingDetailDrawer')],
  ['Publishable list supports submit action', files.publishableList.includes("emit('submit'")],
  ['Record list supports retry action', files.recordList.includes("emit('retry'")],
  ['Record detail drawer shows error information', files.detailDrawer.includes('错误信息')],
  ['Polling stops on parsed status', files.polling.includes("'parsed'")],
  ['Polling stops on failed status', files.polling.includes("'failed'")],
  ['Polling is bounded', files.polling.includes('attempts >= 120')],
  ['Polling cleans up on unmount', files.polling.includes('onBeforeUnmount(stopPolling)')],
  ['Web client does not expose RAGFlow secrets', !files.client.includes('RAGFLOW_API_KEY')],
  ['App does not expose LLM secrets', !files.app.includes('LLM_API_KEY')],
]

for (const [message, passed] of checks) {
  assert.equal(passed, true, message)
}

console.log(`Verified ${checks.length} web workspace workflow checks.`)
