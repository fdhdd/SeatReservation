<template>
  <div class="chat-widget">
    <div class="chat-messages" ref="messagesEnd">
      <div v-for="msg in messages" :key="msg.id" :class="['chat-message', msg.role]">
        <span v-if="msg.role === 'user'">🧑‍🎓</span>
        <span v-else-if="msg.role === 'loading'">⏳</span>
        <span v-else>🤖</span>
        <span v-if="msg.role === 'loading'" class="chat-text loading-text">
          <span class="loading-icon">⚡</span>
          <span>正在思考中...</span>
        </span>
        <span v-else class="chat-text" v-html="formatMessage(msg.content)"></span>
      </div>
    </div>
    <div class="chat-input-row">
      <el-input
        v-model="input"
        placeholder="请输入你的问题..."
        @keyup.enter="sendMessage"
        clearable
        class="chat-input"
      />
      <el-button type="primary" @click="sendMessage" :loading="loading">发送</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import axios from '../apis/http'

const messages = ref([
  { id: 1, role: 'assistant', content: '你好，我是智能助手，有什么可以帮您？' }
])
const input = ref('')
const loading = ref(false)
const conversationId = ref(null)
const messagesEnd = ref(null)

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesEnd.value) {
      messagesEnd.value.scrollTop = messagesEnd.value.scrollHeight
    }
  })
}

const formatMessage = (content) => {
  if (!content) return ''
  let formatted = content
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
  
  formatted = formatted.replace(/([。！？])\s*/g, '$1<br/>')
  formatted = formatted.replace(/([；;])\s*/g, '$1<br/>')
  formatted = formatted.replace(/(\n|\r\n)/g, '<br/>')
  formatted = formatted.replace(/([\u4e00-\u9fa5a-zA-Z0-9]+：)/g, '<strong>$1</strong>')
  formatted = formatted.replace(/- (\S)/g, '<br/>&bull; $1')
  
  return formatted
}

const sendMessage = async () => {
  if (!input.value.trim()) return
  const userMsg = { id: Date.now(), role: 'user', content: input.value }
  messages.value.push(userMsg)
  loading.value = true
  const loadingMsgId = Date.now() + 1
  messages.value.push({
    id: loadingMsgId,
    role: 'loading',
    content: ''
  })
  scrollToBottom()
  const question = input.value
  input.value = ''
  try {
    const res = await axios.post('/assistant/conversations/chat/', {
      conversation_id: conversationId.value,
      message: question
    })
    const loadingIndex = messages.value.findIndex(m => m.id === loadingMsgId)
    if (loadingIndex !== -1) {
      messages.value.splice(loadingIndex, 1)
    }
    if (res.data) {
      conversationId.value = res.data.conversation_id
      messages.value.push({
        id: Date.now() + 2,
        role: 'assistant',
        content: res.data.assistant_message?.content || '（无回复）'
      })
    } else {
      ElMessage.error('助手无响应')
    }
  } catch (e) {
    const loadingIndex = messages.value.findIndex(m => m.id === loadingMsgId)
    if (loadingIndex !== -1) {
      messages.value.splice(loadingIndex, 1)
    }
    ElMessage.error('请求失败，请稍后重试')
  } finally {
    loading.value = false
    scrollToBottom()
  }
}
</script>

<style scoped>
.chat-widget {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  width: 100%;
  max-width: 420px;
  background: #fff;
  display: flex;
  flex-direction: column;
  height: 480px;
}
.chat-messages {
  flex: 1;
  overflow-y: auto;
  margin-bottom: 12px;
  padding-right: 4px;
}
.chat-message {
  margin-bottom: 8px;
  display: flex;
  align-items: flex-start;
}
.chat-message.user {
  justify-content: flex-end;
  color: #409eff;
}
.chat-message.assistant {
  justify-content: flex-start;
  color: #606266;
}
.chat-message.loading {
  justify-content: flex-start;
  color: #909399;
}
.chat-text {
  margin-left: 6px;
  margin-right: 6px;
  word-break: break-all;
  line-height: 1.8;
}
.loading-text {
  display: flex;
  align-items: center;
  gap: 8px;
}
.loading-icon {
  animation: spin 1.5s linear infinite;
  font-size: 16px;
}
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
.chat-input-row {
  display: flex;
  gap: 8px;
}
.chat-input {
  flex: 1;
}
</style>
