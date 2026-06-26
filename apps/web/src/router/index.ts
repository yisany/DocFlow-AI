import { createRouter, createWebHistory } from 'vue-router'

import ChatWorkspace from '../pages/ChatWorkspace.vue'
import DocumentWorkbench from '../pages/DocumentWorkbench.vue'
import OverviewDashboard from '../pages/OverviewDashboard.vue'
import PublishingCenter from '../pages/PublishingCenter.vue'

export const routes = [
  {
    path: '/',
    name: 'overview',
    component: OverviewDashboard,
    meta: {
      label: '工作台总览',
      eyebrow: 'DocFlow AI / 工作台总览',
      title: '工作台总览',
      description: '聚合文档、解析、发布和问答状态，帮助用户判断下一步动作。',
    },
  },
  {
    path: '/documents',
    name: 'documents',
    component: DocumentWorkbench,
    meta: {
      label: '文档解析',
      eyebrow: 'DocFlow AI / 文档解析工作台',
      title: '文档解析工作台',
      description: '承载单个 DOCX 从上传、解析、预览到发布引导的完整过程。',
    },
  },
  {
    path: '/publishing',
    name: 'publishing',
    component: PublishingCenter,
    meta: {
      label: '知识库发布',
      eyebrow: 'DocFlow AI / 知识库发布中心',
      title: '知识库发布中心',
      description: '展示可发布文档、入库状态、远端任务详情、失败原因与重试入口。',
    },
  },
  {
    path: '/chat',
    name: 'chat',
    component: ChatWorkspace,
    meta: {
      label: '知识库问答',
      eyebrow: 'DocFlow AI / 知识库问答工作台',
      title: '知识库问答工作台',
      description: '创建或切换会话，发起提问，并查看回答引用来源与证据片段。',
    },
  },
]

export const router = createRouter({
  history: createWebHistory(),
  routes,
})
