import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Dashboard from '../views/Dashboard.vue'
import Animals from '../views/Animals.vue'
import Enclosures from '../views/Enclosures.vue'
import Volunteers from '../views/Volunteers.vue'
import Walks from '../views/Walks.vue'
import AuditLog from '../views/AuditLog.vue'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/login', component: Login },
  { path: '/dashboard', component: Dashboard },
  { path: '/animals', component: Animals },
  { path: '/enclosures', component: Enclosures },
  { path: '/volunteers', component: Volunteers },
  { path: '/walks', component: Walks },
  { path: '/auditlog', component: AuditLog },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const isAuth = !!localStorage.getItem('access_token')
  if (to.path !== '/login' && !isAuth) next('/login')
  else next()
})

export default router