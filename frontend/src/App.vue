<template>
  <div class="app-layout">
    <aside class="sidebar">
      <h1>🐾 Верный друг</h1>
      <nav>
        <router-link to="/dashboard">Дашборд</router-link>
        <router-link to="/animals">Животные</router-link>
        <router-link to="/enclosures">Вольеры</router-link>
        <router-link to="/volunteers">Волонтёры</router-link>
        <router-link to="/walks">Выгулы</router-link>
        <router-link to="/auditlog">История</router-link>
      </nav>
      <button class="logout" @click="logout">Выйти</button>
    </aside>
    
    <main class="content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()

function logout() {
  localStorage.removeItem('access_token')
  router.push('/login')
}
</script>

<style scoped>
.app-layout { display: flex; min-height: 100vh; }
.sidebar {
  width: 220px;
  background: #1a1a1a;
  color: white;
  padding: 20px;
  display: flex;
  flex-direction: column;
}
.sidebar h1 { font-size: 18px; margin-bottom: 20px; color: #fff; }
.sidebar nav { display: flex; flex-direction: column; gap: 8px; flex-grow: 1; }
.sidebar a { color: #aaa; text-decoration: none; padding: 10px; border-radius: 4px; font-size: 14px; }
.sidebar a:hover, .sidebar a.router-link-active { background: #333; color: white; }
.logout { margin-top: auto; background: transparent; border: 1px solid #444; color: #aaa; padding: 10px; border-radius: 4px; cursor: pointer; }
.logout:hover { background: #333; color: white; }
.content { flex: 1; padding: 30px; background: #f9f9f6; }
</style>