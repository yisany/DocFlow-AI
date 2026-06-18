import { readFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { dirname, resolve } from 'node:path'
import assert from 'node:assert/strict'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..')

const files = {
  app: await readFile(resolve(root, 'src/App.vue'), 'utf8'),
  client: await readFile(resolve(root, 'src/api/client.ts'), 'utf8'),
  types: await readFile(resolve(root, 'src/api/types.ts'), 'utf8'),
  polling: await readFile(resolve(root, 'src/composables/useParseJobPolling.ts'), 'utf8'),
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
  ['Upload input accepts DOCX files', files.app.includes('accept=".docx"')],
  ['Drag and drop upload is wired', files.app.includes('@drop.prevent="handleDrop"')],
  ['Document list empty state is rendered', files.app.includes('暂无文档')],
  ['Error feedback uses alert role', files.app.includes('role="alert"')],
  ['Success feedback uses status role', files.app.includes('role="status"')],
  ['Parse action is available', files.app.includes('@click="startParse"')],
  ['Retry action is available', files.app.includes('@click="retryCurrentJob"')],
  ['Indexing action is available', files.app.includes('@click="startIndexing"')],
  ['Indexing retry action is available', files.app.includes('@click="retryCurrentIndexing"')],
  ['Chat workspace is rendered', files.app.includes('id="chat"')],
  ['Conversation refresh is wired', files.app.includes('@click="refreshConversations()"')],
  ['Conversation creation is wired', files.app.includes('@click="startConversation"')],
  ['Question submit is wired', files.app.includes('@submit.prevent="sendQuestion"')],
  ['Chat draft is bound to textarea', files.app.includes('v-model="chatDraft"')],
  ['Chat citations are rendered', files.app.includes('citation-list')],
  ['Chat error message is rendered', files.app.includes('message.error_message')],
  ['Indexing polling is bounded', files.app.includes('indexingPollAttempts.value >= 120')],
  ['Indexing polling cleans up on unmount', files.app.includes('onBeforeUnmount')],
  ['Markdown preview does not use v-html', !files.app.includes('v-html')],
  ['Markdown preview uses text pre block', files.app.includes('<pre>{{ markdownPreview')],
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
