<template>
  <div>
    <h2>Животные</h2>
    
    <div class="toolbar">
      <input 
        type="text" 
        v-model="searchQuery" 
        placeholder="Поиск по кличке, виду или статусу..." 
        class="search" 
      />
      <button class="primary" @click="showForm = !showForm">
        {{ showForm ? 'Отмена' : 'Добавить животное' }}
      </button>
    </div>

    <!-- Форма добавления -->
    <div v-if="showForm" class="card form-card">
      <h3>Новое животное</h3>
      <form @submit.prevent="submitAnimal">
        <div class="grid">
          <label>Кличка <input v-model="form.name" required /></label>
          <label>Вид 
            <select v-model="form.species">
              <option value="dog">Собака</option>
              <option value="cat">Кошка</option>
            </select>
          </label>
          <label>Дата рождения <input type="date" v-model="form.birth_date" /></label>
          <label>Статус
            <select v-model="form.status">
              <option value="looking">Ищет дом</option>
              <option value="sick">Болен</option>
              <option value="foster">На передержке</option>
              <option value="adopted">Пристроен</option>
            </select>
          </label>
          <label>Вольер
            <select v-model="form.enclosure">
              <option :value="null">Не выбран</option>
              <option v-for="enc in enclosures" :key="enc.id" :value="enc.id">
                {{ enc.name }} ({{ enc.current_occupancy }}/{{ enc.capacity }})
              </option>
            </select>
          </label>
        </div>
        
        <div class="photo-upload">
          <label>Фото</label>
          <input type="file" accept="image/*" @change="onFileChange" />
          <div v-if="preview" class="preview">
            <img :src="preview" alt="Превью" />
          </div>
        </div>

        <button type="submit" class="primary" style="margin-top: 15px;">Сохранить</button>
      </form>
    </div>

    <!-- Список животных -->
    <div class="list" v-if="animals.length > 0">
      <div v-for="animal in animals" :key="animal.id" class="animal-item">
        <!-- ИСПРАВЛЕННАЯ СТРОКА: проверяем, начинается ли путь с http -->
        <img 
          v-if="animal.photo" 
          :src="animal.photo.startsWith('http') ? animal.photo : `http://127.0.0.1:8000${animal.photo}`" 
          class="thumb" 
          @error="e => e.target.style.display = 'none'"
        />
        <div v-else class="thumb placeholder">Нет фото</div>
        <div>
          <h4>{{ animal.name }}</h4>
          <p>
            {{ animal.species === 'dog' ? 'Собака' : 'Кошка' }} • 
            {{ animal.age }} мес. • 
            <span class="status">{{ animal.status }}</span>
          </p>
        </div>
      </div>
    </div>
    <p v-else class="empty">Животных пока нет или ничего не найдено.</p>

    <Toast ref="toast" />
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import api from '../api'
import Toast from '../components/Toast.vue'

const animals = ref([])
const enclosures = ref([])
const searchQuery = ref('')
const showForm = ref(false)
const toast = ref(null)

const form = ref({
  name: '', species: 'dog', birth_date: '', status: 'looking', enclosure: null, photo: null
})
const preview = ref(null)

// ЗАДАЧА 3: Debounce поиск
let debounceTimer = null
watch(searchQuery, (newVal) => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    fetchAnimals(newVal)
  }, 300)
})

async function fetchAnimals(search = '') {
  try {
    const res = await api.get('animals/', { params: { search } })
    animals.value = res.data
  } catch (e) {
    toast.value?.show('Ошибка загрузки животных', 'error')
  }
}

async function fetchEnclosures() {
  try {
    const res = await api.get('enclosures/')
    enclosures.value = res.data
  } catch (e) {
    console.error(e)
  }
}

// ЗАДАЧА 5: Превью фото до отправки
function onFileChange(e) {
  const file = e.target.files[0]
  if (!file) return
  form.value.photo = file
  preview.value = URL.createObjectURL(file)
}

async function submitAnimal() {
  const formData = new FormData()
  formData.append('name', form.value.name)
  formData.append('species', form.value.species)
  formData.append('status', form.value.status)
  if (form.value.birth_date) formData.append('birth_date', form.value.birth_date)
  if (form.value.enclosure) formData.append('enclosure', form.value.enclosure)
  if (form.value.photo) formData.append('photo', form.value.photo)

  try {
    await api.post('animals/', formData)
    toast.value?.show('Животное успешно добавлено!', 'success')
    showForm.value = false
    form.value = { name: '', species: 'dog', birth_date: '', status: 'looking', enclosure: null, photo: null }
    preview.value = null
    fetchAnimals()
  } catch (e) {
    // Достаем текст ошибки из ответа Django (например, "Вольер переполнен")
    let msg = 'Ошибка сохранения'
    if (e.response?.data) {
      const errors = e.response.data
      msg = Object.values(errors).flat()[0] || msg
    }
    toast.value?.show(msg, 'error')
  }
}

onMounted(() => {
  fetchAnimals()
  fetchEnclosures()
})
</script>

<style scoped>
.toolbar { display: flex; gap: 16px; margin: 20px 0; }
.search { max-width: 400px; padding: 8px; border: 1px solid #ccc; border-radius: 6px; width: 100%; }
.primary { background: #2b6cb0; color: white; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; }
.primary:hover { background: #235a94; }
.form-card { margin-bottom: 20px; background: white; padding: 20px; border-radius: 8px; border: 1px solid #e2e8f0; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; }
.photo-upload { margin-top: 15px; }
.preview img { max-width: 150px; border-radius: 6px; margin-top: 10px; border: 1px solid #eee; }
.list { display: flex; flex-direction: column; gap: 10px; }
.animal-item { display: flex; align-items: center; gap: 15px; background: white; padding: 15px; border-radius: 8px; border: 1px solid #e2e8f0; }
.thumb { width: 60px; height: 60px; object-fit: cover; border-radius: 6px; background: #eee; display: flex; align-items: center; justify-content: center; font-size: 10px; color: #999; }
.status { font-weight: bold; color: #2b6cb0; }
.empty { color: #666; margin-top: 20px; }
</style>