<template>
  <div>
    <h2>Журнал выгулов</h2>
    
    <div class="toolbar">
      <button class="primary" @click="showForm = !showForm">
        {{ showForm ? 'Отмена' : 'Добавить выгул' }}
      </button>
    </div>

    <!-- Форма добавления -->
    <div v-if="showForm" class="card form-card">
      <h3>Новый выгул</h3>
      <form @submit.prevent="submitWalk">
        <div class="grid">
          <label>Животное
            <select v-model="form.animal" required>
              <option :value="null" disabled>Выберите животное</option>
              <option v-for="a in animals" :key="a.id" :value="a.id">{{ a.name }}</option>
            </select>
          </label>
          
          <label>Волонтёр
            <select v-model="form.volunteer" required>
              <option :value="null" disabled>Выберите волонтёра</option>
              <option v-for="v in volunteers" :key="v.id" :value="v.id">
                {{ v.first_name }} {{ v.last_name }}
              </option>
            </select>
          </label>
          
          <label>Длительность (минут)
            <input type="number" v-model="form.duration_minutes" required min="1" />
          </label>
        </div>
        
        <button type="submit" class="primary" style="margin-top: 15px;">Сохранить</button>
      </form>
    </div>

    <!-- Таблица выгулов -->
    <div v-if="walks.length === 0" class="empty">Выгулов пока нет.</div>
    <table class="card" v-else>
      <thead>
        <tr>
          <th>Дата и время</th>
          <th>Животное</th>
          <th>Волонтёр</th>
          <th>Длительность (мин)</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="walk in walks" :key="walk.id">
          <td>{{ new Date(walk.walk_date).toLocaleString('ru-RU') }}</td>
          <td>{{ walk.animal_name || 'Неизвестно' }}</td>
          <td>{{ walk.volunteer_name || 'Неизвестно' }}</td>
          <td>{{ walk.duration_minutes }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const walks = ref([])
const animals = ref([])
const volunteers = ref([])
const showForm = ref(false)

const form = ref({
  animal: null,
  volunteer: null,
  duration_minutes: 30
})

async function fetchWalks() {
  try {
    const res = await api.get('walks/')
    walks.value = res.data
  } catch (e) {
    console.error('Ошибка загрузки выгулов', e)
  }
}

async function fetchDependencies() {
  try {
    const [resA, resV] = await Promise.all([
      api.get('animals/'),
      api.get('volunteers/')
    ])
    animals.value = resA.data
    volunteers.value = resV.data
  } catch (e) {
    console.error('Ошибка загрузки данных для формы', e)
  }
}

async function submitWalk() {
  try {
    // Отправляем данные, Django сам поставит текущую дату
    await api.post('walks/', {
      animal: form.value.animal,
      volunteer: form.value.volunteer,
      duration_minutes: form.value.duration_minutes
    })
    showForm.value = false
    form.value = { animal: null, volunteer: null, duration_minutes: 30 }
    fetchWalks()
    alert('Выгул добавлен!')
  } catch (e) {
    console.error(e)
    alert('Ошибка при добавлении выгула')
  }
}

onMounted(() => {
  fetchWalks()
  fetchDependencies()
})
</script>

<style scoped>
.toolbar { display: flex; gap: 16px; margin: 20px 0; }
.primary { background: #2b6cb0; color: white; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; }
.primary:hover { background: #235a94; }
.form-card { margin-bottom: 20px; background: white; padding: 20px; border-radius: 8px; border: 1px solid #e2e8f0; }
.grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 15px; }
select, input { padding: 8px; border: 1px solid #ccc; border-radius: 6px; width: 100%; }
.empty { color: #666; margin-top: 20px; }
table { width: 100%; border-collapse: collapse; margin-top: 20px; background: white; border-radius: 8px; overflow: hidden; border: 1px solid #e2e8f0; }
th, td { padding: 12px; text-align: left; border-bottom: 1px solid #e2e8f0; }
th { background: #f8f9fa; }
</style>