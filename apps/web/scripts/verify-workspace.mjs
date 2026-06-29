import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..')

const files = {
  app: await readFile(resolve(root, 'src/App.vue'), 'utf8'),
  main: await readFile(resolve(root, 'src/main.ts'), 'utf8'),
  router: await readFile(resolve(root, 'src/router/index.ts'), 'utf8'),
  client: await readFile(resolve(root, 'src/api/client.ts'), 'utf8'),
  types: await readFile(resolve(root, 'src/api/types.ts'), 'utf8'),
  polling: await readFile(resolve(root, 'src/composables/useParseJobPolling.ts'), 'utf8'),
  workbench: await readFile(resolve(root, 'src/pages/DocumentWorkbench.vue'), 'utf8'),
  publishingCenter: await readFile(resolve(root, 'src/pages/PublishingCenter.vue'), 'utf8'),
  chatWorkspace: await readFile(resolve(root, 'src/pages/ChatWorkspace.vue'), 'utf8'),
  uploadPanel: await readFile(resolve(root, 'src/components/document/UploadPanel.vue'), 'utf8'),
  documentList: await readFile(resolve(root, 'src/components/document/DocumentList.vue'), 'utf8'),
  detailPanel: await readFile(resolve(root, 'src/components/document/DocumentDetailPanel.vue'), 'utf8'),
  parseTimeline: await readFile(resolve(root, 'src/components/document/ParseJobTimeline.vue'), 'utf8'),
  markdownPreview: await readFile(resolve(root, 'src/components/document/MarkdownPreview.vue'), 'utf8'),
  publishableList: await readFile(resolve(root, 'src/components/publishing/PublishableDocumentList.vue'), 'utf8'),
  recordList: await readFile(resolve(root, 'src/components/publishing/IndexingRecordList.vue'), 'utf8'),
  detailDrawer: await readFile(resolve(root, 'src/components/publishing/IndexingDetailDrawer.vue'), 'utf8'),
  conversationList: await readFile(resolve(root, 'src/components/chat/ConversationList.vue'), 'utf8'),
  chatThread: await readFile(resolve(root, 'src/components/chat/ChatThread.vue'), 'utf8'),
  chatComposer: await readFile(resolve(root, 'src/components/chat/ChatComposer.vue'), 'utf8'),
  citationPanel: await readFile(resolve(root, 'src/components/chat/CitationPanel.vue'), 'utf8'),
  messageItem: await readFile(resolve(root, 'src/components/chat/ChatMessageItem.vue'), 'utf8'),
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
  ['Vue Router is installed in main', files.main.includes('.use(router)')],
  ['Router defines overview route', files.router.includes("name: 'overview'")],
  ['Router defines document route', files.router.includes("path: '/documents'")],
  ['Router defines publishing route', files.router.includes("path: '/publishing'")],
  ['Router defines chat route', files.router.includes("path: '/chat'")],
  ['App renders router view', files.app.includes('<RouterView />')],
  ['App no longer owns document list state', !files.app.includes('const documents = ref')],
  ['App no longer owns chat stream state', !files.app.includes('streamChatAnswer')],
  ['Conversation type is declared', files.types.includes('export interface Conversation')],
  ['Chat message type is declared', files.types.includes('export interface ChatMessage')],
  ['Chat citation type is declared', files.types.includes('export interface ChatCitation')],
  ['Upload input accepts v0.4 formats', files.workbench.includes('accept=".docx,.md,.markdown,.txt"')],
  ['Drag and drop upload is wired', files.uploadPanel.includes('@drop.prevent="handleDrop"')],
  ['Document list empty state is rendered', files.documentList.includes('暂无文档')],
  [
    'Error feedback uses alert role',
    files.workbench.includes('role="alert"') &&
      files.publishingCenter.includes('role="alert"') &&
      files.chatWorkspace.includes('role="alert"'),
  ],
  [
    'Success feedback uses status role',
    files.workbench.includes('role="status"') &&
      files.publishingCenter.includes('role="status"') &&
      files.chatWorkspace.includes('role="status"'),
  ],
  ['Parse action is available', files.workbench.includes('@start-parse="startParse"')],
  ['Retry action is available', files.workbench.includes('@retry-parse="retryCurrentJob"')],
  ['Indexing action is available', files.publishingCenter.includes('@submit="startIndexingForDocument"')],
  ['Indexing retry action is available', files.publishingCenter.includes('@retry="retryIndexingRecordFromList"')],
  ['Chat workspace is rendered', files.chatWorkspace.includes('id="chat"')],
  ['Conversation refresh is wired', files.chatWorkspace.includes('@refresh="refreshConversations()"')],
  ['Conversation creation is wired', files.chatWorkspace.includes('@create="startConversation"')],
  ['Question submit is wired', files.chatWorkspace.includes('@submit="sendQuestion"')],
  ['Chat draft is bound to composer', files.chatWorkspace.includes('@update:model-value="chatDraft = $event"')],
  ['Chat citations are rendered inline', files.messageItem.includes('message.citations.length > 0')],
  ['Chat error message is rendered', files.messageItem.includes('message.error_message')],
  ['Indexing polling is bounded', files.publishingCenter.includes('indexingPollAttempts.value >= 120')],
  ['Indexing polling cleans up on unmount', files.publishingCenter.includes('onBeforeUnmount')],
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
  ['Chat workspace includes conversation list', files.chatWorkspace.includes('ConversationList')],
  ['Chat workspace includes chat thread', files.chatWorkspace.includes('ChatThread')],
  ['Chat workspace includes composer', files.chatWorkspace.includes('ChatComposer')],
  ['Chat workspace follows compact QA prototype', files.chatWorkspace.includes('grid-template-columns: 260px minmax(0, 1fr)')],
  ['Conversation list supports selection', files.conversationList.includes("emit('select'")],
  ['Chat thread supports citation selection', files.chatThread.includes("emit('selectCitation'")],
  ['Chat composer exposes submit', files.chatComposer.includes("@submit.prevent=\"emit('submit')\"")],
  ['Citation panel supports citation selection', files.citationPanel.includes("emit('selectCitation'")],
  ['Polling stops on done status', files.polling.includes("'done'")],
  ['Polling stops on fail status', files.polling.includes("'fail'")],
  ['Polling is bounded', files.polling.includes('attempts >= 120')],
  ['Polling cleans up on unmount', files.polling.includes('onBeforeUnmount(stopPolling)')],
  ['Web client does not expose RAGFlow secrets', !files.client.includes('RAGFLOW_API_KEY')],
  ['App does not expose LLM secrets', !files.app.includes('LLM_API_KEY')],
]

for (const [message, passed] of checks) {
  assert.equal(passed, true, message)
}

console.log(`Verified ${checks.length} web workspace workflow checks.`)
