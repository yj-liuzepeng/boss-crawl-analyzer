<template>
  <teleport to="body">
    <transition-group name="message" tag="div" class="message-container">
      <div
        v-for="message in messages"
        :key="message.id"
        :class="['custom-message', `custom-message--${message.type}`]"
        @click="removeMessage(message.id)"
      >
        <div class="message-icon">
          <el-icon v-if="message.type === 'success'"><Check /></el-icon>
          <el-icon v-else-if="message.type === 'error'"><Close /></el-icon>
          <el-icon v-else-if="message.type === 'warning'"><Warning /></el-icon>
          <el-icon v-else><InfoFilled /></el-icon>
        </div>
        <div class="message-content">
          {{ message.message }}
        </div>
        <div class="message-close" @click.stop="removeMessage(message.id)">
          <el-icon><Close /></el-icon>
        </div>
      </div>
    </transition-group>
  </teleport>
</template>

<script setup>
import { ref } from 'vue'
import { Check, Close, Warning, InfoFilled } from '@element-plus/icons-vue'

const messages = ref([])

let messageIdCounter = 0

const addMessage = (type, message, duration = 3000) => {
  const id = ++messageIdCounter
  const messageObj = {
    id,
    type,
    message,
    duration
  }
  
  messages.value.push(messageObj)
  
  if (duration > 0) {
    setTimeout(() => {
      removeMessage(id)
    }, duration)
  }
  
  return id
}

const removeMessage = (id) => {
  const index = messages.value.findIndex(msg => msg.id === id)
  if (index > -1) {
    messages.value.splice(index, 1)
  }
}

const success = (message, duration) => addMessage('success', message, duration)
const error = (message, duration) => addMessage('error', message, duration)
const warning = (message, duration) => addMessage('warning', message, duration)
const info = (message, duration) => addMessage('info', message, duration)

const clear = () => {
  messages.value = []
}

defineExpose({
  success,
  error,
  warning,
  info,
  clear
})
</script>

<style scoped>
.message-container {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: 12px;
  pointer-events: none;
}

.custom-message {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  min-width: 320px;
  max-width: 480px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.3);
  cursor: pointer;
  pointer-events: auto;
  transition: all 0.3s ease;
  transform: translateX(0);
}

.custom-message:hover {
  transform: translateX(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.custom-message--success {
  border-left: 4px solid #34d399;
}

.custom-message--success .message-icon {
  color: #34d399;
}

.custom-message--error {
  border-left: 4px solid #f87171;
}

.custom-message--error .message-icon {
  color: #f87171;
}

.custom-message--warning {
  border-left: 4px solid #fbbf24;
}

.custom-message--warning .message-icon {
  color: #fbbf24;
}

.custom-message--info {
  border-left: 4px solid #60a5fa;
}

.custom-message--info .message-icon {
  color: #60a5fa;
}

.message-icon {
  font-size: 20px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
}

.message-content {
  flex: 1;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  line-height: 1.5;
  word-break: break-word;
}

.message-close {
  font-size: 16px;
  color: #9ca3af;
  cursor: pointer;
  transition: color 0.2s ease;
  padding: 2px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.message-close:hover {
  color: #6b7280;
  background: rgba(0, 0, 0, 0.05);
}

/* 动画效果 */
.message-enter-active {
  transition: all 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.message-leave-active {
  transition: all 0.3s ease-in;
}

.message-enter-from {
  transform: translateX(100%);
  opacity: 0;
}

.message-leave-to {
  transform: translateX(100%);
  opacity: 0;
}

.message-move {
  transition: transform 0.3s ease;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .message-container {
    top: 10px;
    right: 10px;
    left: 10px;
  }
  
  .custom-message {
    min-width: auto;
    max-width: none;
    margin: 0;
  }
}
</style>
