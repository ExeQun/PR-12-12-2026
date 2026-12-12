<template>
  <div v-if="visible" class="toast" :class="type">
    {{ message }}
  </div>
</template>

<script setup>
import { ref } from 'vue'

const visible = ref(false)
const message = ref('')
const type = ref('info')

function show(msg, t = 'info') {
  message.value = msg
  type.value = t
  visible.value = true
  setTimeout(() => visible.value = false, 3000)
}

// Экспортируем функцию, чтобы вызывать её из других файлов
defineExpose({ show })
</script>

<style scoped>
.toast {
  position: fixed; bottom: 20px; right: 20px;
  padding: 12px 20px; border-radius: 6px; color: white;
  z-index: 9999; box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  font-size: 14px;
}
.toast.info { background: #333; }
.toast.error { background: #c53030; }
.toast.success { background: #2f855a; }
</style>