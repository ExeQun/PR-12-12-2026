<template>
  <div>
    <h2>Панель управления</h2>
    <div class="stats-grid" v-if="stats">
      <div class="card"><h3>Всего животных</h3><p class="number">{{ stats.total_animals }}</p></div>
      <div class="card"><h3>Ищут дом</h3><p class="number">{{ stats.looking_for_home }}</p></div>
      <div class="card"><h3>Болеют</h3><p class="number">{{ stats.sick_animals }}</p></div>
      <div class="card"><h3>Волонтёров</h3><p class="number">{{ stats.total_volunteers }}</p></div>
      <div class="card"><h3>Переполнено вольеров</h3><p class="number">{{ stats.full_enclosures }}</p></div>
    </div>
    <p v-else>Загрузка статистики...</p>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const stats = ref(null)

onMounted(async () => {
  try {
    const res = await api.get('stats/')
    stats.value = res.data
  } catch (e) {
    console.error('Ошибка загрузки статистики', e)
  }
})
</script>

<style scoped>
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 20px; margin-top: 20px; }
.card { background: white; padding: 20px; border-radius: 8px; border: 1px solid #e2e8f0; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.02); }
.number { font-size: 32px; font-weight: bold; color: #2b6cb0; margin-top: 10px; }
</style>