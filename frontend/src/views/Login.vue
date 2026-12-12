<template>
  <div class="login-wrapper">
    <div class="login-box">
      <h2>Приют "Верный друг"</h2>
      <p>{{ isRegister ? 'Создание аккаунта' : 'Вход в систему' }}</p>
      
      <form @submit.prevent="handleSubmit">
        <input type="text" v-model="username" placeholder="Логин" required />
        <input type="password" v-model="password" placeholder="Пароль" required />
        
        <button type="submit" class="primary" :disabled="loading">
          {{ loading ? 'Загрузка...' : (isRegister ? 'Зарегистрироваться' : 'Войти') }}
        </button>
      </form>

      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="success" class="success">{{ success }}</p>

      <div class="switch-mode" @click="toggleMode">
        {{ isRegister ? 'Уже есть аккаунт? Войти' : 'Нет аккаунта? Зарегистрироваться' }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'

const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')
const success = ref('')
const isRegister = ref(false)

const toggleMode = () => {
  isRegister.value = !isRegister.value
  error.value = ''
  success.value = ''
}

const handleSubmit = async () => {
  loading.value = true
  error.value = ''
  success.value = ''

  try {
    if (isRegister.value) {
      await api.post('register/', {
        username: username.value,
        password: password.value
      })
      success.value = 'Аккаунт создан! Теперь можете войти.'
      isRegister.value = false
    } else {
      const res = await api.post('token/', {
        username: username.value,
        password: password.value
      })
      localStorage.setItem('access_token', res.data.access)
      localStorage.setItem('refresh_token', res.data.refresh)
      router.push('/dashboard')
    }
  } catch (e) {
    if (e.response?.data?.error) {
      error.value = e.response.data.error
    } else {
      error.value = isRegister.value ? 'Ошибка регистрации' : 'Неверный логин или пароль'
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrapper { display: flex; justify-content: center; align-items: center; min-height: 100vh; background: #f0f2f5; }
.login-box { background: white; padding: 40px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); width: 100%; max-width: 400px; text-align: center; }
.login-box h2 { margin-bottom: 8px; color: #1a1a1a; font-size: 22px; }
.login-box p { color: #666; margin-bottom: 24px; }
form { display: flex; flex-direction: column; gap: 16px; }
input { padding: 12px; border: 1px solid #ddd; border-radius: 6px; font-size: 16px; }
button.primary { background: #2b6cb0; color: white; border: none; padding: 12px; border-radius: 6px; font-size: 16px; cursor: pointer; }
button.primary:hover { background: #235a94; }
button.primary:disabled { background: #ccc; cursor: not-allowed; }
.error { color: #c53030; margin-top: 10px; font-size: 14px; }
.success { color: #2f855a; margin-top: 10px; font-size: 14px; }
.switch-mode { margin-top: 20px; color: #2b6cb0; cursor: pointer; font-size: 14px; text-decoration: underline; }
.switch-mode:hover { color: #1a4f82; }
</style>