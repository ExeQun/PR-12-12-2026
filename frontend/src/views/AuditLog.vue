<template>
  <div>
    <h2>История изменений (Аудит)</h2>
    <div v-if="logs.length === 0" class="empty">Логов пока нет. Измените статус животного в админке.</div>
    <table class="card" v-else>
      <thead>
        <tr>
          <th>Время</th>
          <th>Действие</th>
          <th>Объект</th>
          <th>ID</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="log in logs" :key="log.id">
          <td>{{ new Date(log.timestamp).toLocaleString('ru-RU') }}</td>
          <td>{{ log.action }}</td>
          <td>{{ log.object_type }}</td>
          <td>{{ log.object_id }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const logs = ref([])

onMounted(async () => {
  try {
    const res = await api.get('auditlogs/')
    logs.value = res.data
  } catch (e) {
    console.error('Ошибка загрузки логов', e)
  }
})
</script>

<style scoped>
.empty { color: #666; margin-top: 20px; }
table { width: 100%; border-collapse: collapse; margin-top: 20px; background: white; border-radius: 8px; overflow: hidden; border: 1px solid #e2e8f0; }
th, td { padding: 12px; text-align: left; border-bottom: 1px solid #e2e8f0; }
th { background: #f8f9fa; }
</style>