import { createApp } from 'vue'
import CustomMessage from '../components/CustomMessage.vue'
import ElementPlus from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

class MessageService {
  constructor() {
    this.messageInstance = null
    this.init()
  }

  init() {
    // 创建消息组件实例
    const messageApp = createApp(CustomMessage)
    messageApp.use(ElementPlus)
    
    // 注册Element Plus图标
    for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
      messageApp.component(key, component)
    }
    
    // 挂载到临时DOM节点
    const container = document.createElement('div')
    document.body.appendChild(container)
    
    this.messageInstance = messageApp.mount(container)
  }

  success(message, duration = 3000) {
    return this.messageInstance.success(message, duration)
  }

  error(message, duration = 4000) {
    return this.messageInstance.error(message, duration)
  }

  warning(message, duration = 3500) {
    return this.messageInstance.warning(message, duration)
  }

  info(message, duration = 3000) {
    return this.messageInstance.info(message, duration)
  }

  clear() {
    return this.messageInstance.clear()
  }
}

// 创建单例实例
const messageService = new MessageService()

// 导出方法
export const Message = {
  success: (message, duration) => messageService.success(message, duration),
  error: (message, duration) => messageService.error(message, duration),
  warning: (message, duration) => messageService.warning(message, duration),
  info: (message, duration) => messageService.info(message, duration),
  clear: () => messageService.clear()
}

export default Message
