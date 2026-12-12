<template>
  <div>
    <h2>Волонтёры (Рейтинг за 30 дней)</h2>
    <table class="card">
      <thead>
        <tr><th>Имя</th><th>Телефон</th><th>Выгулов</th><th>Минут</th><th>Рейтинг</th></tr>
      </thead>
      <tbody>
        <tr v-for="v in volunteers" :key="v.id">
          <td>{{ v.first_name }} {{ v.last_name }}</td>
          <td>{{ v.phone }}</td>
          <td>{{ v.walks_count }}</td>
          <td>{{ v.total_minutes }}</td>
          <td><strong>{{ v.rating }}</strong></td>
        </tr>
        <tr v-if="volunteers.length === 0"><td colspan="5" style="text-align: center;">Нет данных</td></tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'
const volunteers = ref([])
onMounted(async () => {
  try {
    const res = await api.get('volunteers/rating/')
    volunteers.value = res.data
  } catch (e) {
    console.error('Ошибка загрузки рейтинга', e)
  }
})
</script>

<style scoped>
table { width: 100%; border-collapse: collapse; margin-top: 20px; background: white; border-radius: 8px; overflow: hidden; border: 1px solid #e2e8f0; }
th, td { padding: 12px; text-align: left; border-bottom: 1px solid #e2e8f0; }
th { background: #f8f9fa; }
</style>