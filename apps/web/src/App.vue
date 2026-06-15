<script setup lang="ts">
const pipeline = [
  { name: '上传完成', detail: '工程作业指导书.docx', state: 'done' },
  { name: '结构解析', detail: '正在生成知识库 Markdown', state: 'active' },
  { name: '知识入库', detail: '等待 RAGFlow 索引', state: 'pending' },
]
</script>

<template>
  <div class="shell">
    <aside class="sidebar">
      <a class="brand" href="#" aria-label="DocFlow AI 首页">
        <span class="brand-mark">D</span>
        <span>DocFlow AI</span>
      </a>

      <nav class="nav" aria-label="主导航">
        <a class="nav-item active" href="#documents">文档工作台</a>
        <a class="nav-item" href="#knowledge">知识库</a>
        <a class="nav-item" href="#assistants">会话助手</a>
      </nav>

      <div class="sidebar-foot">
        <span class="service-dot"></span>
        本地服务待启动
      </div>
    </aside>

    <main class="workspace" id="documents">
      <header class="topbar">
        <div>
          <p class="eyebrow">DOCUMENT OPERATIONS</p>
          <h1>文档工作台</h1>
        </div>
        <button class="primary-action">上传文档</button>
      </header>

      <section class="upload-zone" aria-label="上传文档">
        <div class="upload-copy">
          <span class="step-number">01</span>
          <div>
            <h2>将文档转化为可检索知识</h2>
            <p>拖入 DOCX 文件，解析任务将在后台运行。后续将支持 PDF、PPTX 与 XLSX。</p>
          </div>
        </div>
        <button class="secondary-action">选择文件</button>
      </section>

      <section class="operations">
        <div class="section-heading">
          <div>
            <p class="eyebrow">CURRENT PIPELINE</p>
            <h2>处理进度</h2>
          </div>
          <span class="job-id">任务 DF-0001</span>
        </div>

        <ol class="pipeline-list">
          <li v-for="(item, index) in pipeline" :key="item.name" :class="item.state">
            <span class="pipeline-index">0{{ index + 1 }}</span>
            <div class="pipeline-copy">
              <strong>{{ item.name }}</strong>
              <span>{{ item.detail }}</span>
            </div>
            <span class="pipeline-state">
              {{ item.state === 'done' ? '已完成' : item.state === 'active' ? '处理中' : '待处理' }}
            </span>
          </li>
        </ol>
      </section>

      <footer class="workspace-foot">
        <span>API · Worker · RAGFlow</span>
        <span>初始化版本 0.1.0</span>
      </footer>
    </main>
  </div>
</template>

