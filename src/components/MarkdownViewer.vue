<template>
  <div class="markdown-viewer" v-html="renderedMarkdown"></div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { marked } from 'marked'

const props = defineProps({
  content: {
    type: String,
    default: ''
  }
})

const renderedMarkdown = ref('')

marked.setOptions({
  gfm: true,
  breaks: true
})

const renderMarkdown = () => {
  if (!props.content) {
    renderedMarkdown.value = ''
    return
  }
  renderedMarkdown.value = marked(props.content)
}

watch(() => props.content, renderMarkdown)

onMounted(renderMarkdown)
</script>

<style scoped>
.markdown-viewer {
  font-size: 14px;
  line-height: 1.8;
  color: #303133;
}

.markdown-viewer :deep(h1) {
  font-size: 24px;
  font-weight: 600;
  margin: 24px 0 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
}

.markdown-viewer :deep(h2) {
  font-size: 20px;
  font-weight: 600;
  margin: 20px 0 12px;
}

.markdown-viewer :deep(h3) {
  font-size: 18px;
  font-weight: 600;
  margin: 16px 0 10px;
}

.markdown-viewer :deep(p) {
  margin: 10px 0;
}

.markdown-viewer :deep(strong) {
  font-weight: 600;
  color: #303133;
}

.markdown-viewer :deep(em) {
  font-style: italic;
}

.markdown-viewer :deep(code) {
  background: #f6f8fa;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.9em;
  font-family: 'Monaco', 'Menlo', monospace;
  color: #c7254e;
}

.markdown-viewer :deep(pre) {
  background: #f6f8fa;
  padding: 16px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 12px 0;
}

.markdown-viewer :deep(pre code) {
  background: none;
  padding: 0;
  color: #303133;
}

.markdown-viewer :deep(blockquote) {
  border-left: 4px solid #4080ff;
  padding-left: 16px;
  margin: 12px 0;
  color: #909399;
  background: rgba(64, 128, 255, 0.05);
  padding: 12px 16px;
  border-radius: 0 8px 8px 0;
}

.markdown-viewer :deep(ul),
.markdown-viewer :deep(ol) {
  margin: 10px 0;
  padding-left: 24px;
}

.markdown-viewer :deep(li) {
  margin: 6px 0;
}

.markdown-viewer :deep(a) {
  color: #4080ff;
  text-decoration: none;

  &:hover {
    text-decoration: underline;
  }
}

.markdown-viewer :deep(img) {
  max-width: 100%;
  border-radius: 8px;
}

.markdown-viewer :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}

.markdown-viewer :deep(th),
.markdown-viewer :deep(td) {
  border: 1px solid #e4e7ed;
  padding: 8px 12px;
  text-align: left;
}

.markdown-viewer :deep(th) {
  background: #f5f7fa;
  font-weight: 600;
}
</style>