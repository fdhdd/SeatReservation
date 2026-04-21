<template>
  <div class="chat-widget">
    <div class="chat-messages" ref="messagesEnd">
      <div v-for="msg in messages" :key="msg.id" :class="['chat-message', msg.role]">
        <span v-if="msg.role === 'user'">🧑‍🎓</span>
        <span v-else>🤖</span>
        <span class="chat-text">{{ msg.content }}</span>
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

const sendMessage = async () => {
  if (!input.value.trim()) return
  const userMsg = { id: Date.now(), role: 'user', content: input.value }
  messages.value.push(userMsg)
  loading.value = true
  const question = input.value
  input.value = ''
  try {
    const res = await axios.post('/assistant/conversations/chat/', {
      conversation_id: conversationId.value,
      message: question
    })
    if (res.data) {
      conversationId.value = res.data.conversation_id
      messages.value.push({
        id: Date.now() + 1,
        role: 'assistant',
        content: res.data.assistant_message?.content || '（无回复）'
      })
    } else {
      ElMessage.error('助手无响应')
    }
  } catch (e) {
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
.chat-text {
  margin-left: 6px;
  margin-right: 6px;
  word-break: break-all;
}
.chat-input-row {
  display: flex;
  gap: 8px;
}
.chat-input {
  flex: 1;
}
</style>
