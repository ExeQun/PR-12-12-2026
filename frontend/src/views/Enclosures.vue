<template>
  <div>
    <h2>Вольеры</h2>
    <div class="grid">
      <div v-for="enc in enclosures" :key="enc.id" class="card">
        <h3>{{ enc.name }}</h3>
        <p>Тип: {{ enc.type === 'dog' ? 'Собачий' : enc.type === 'cat' ? 'Кошачий' : 'Карантин' }}</p>
        <div class="bar">
          <div class="fill" :style="{ width: (enc.current_occupancy / enc.capacity) * 100 + '%' }"
               :class="{ full: enc.current_occupancy >= enc.capacity }"></div>
        </div>
        <p>{{ enc.current_occupancy }} / {{ enc.capacity }} занято</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const enclosures = ref([])

onMounted(async () => {
  try {
    const res = await api.get('enclosures/')
    enclosures.value = res.data
    console.log('Данные вольеров:', res.data) // <--- ВАЖНО: смотрим в консоль
  } catch (e) {
    console.error('Ошибка загрузки вольеров:', e)
  }
})
</script>