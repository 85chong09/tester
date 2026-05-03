import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/dashboard'
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '首页' }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/system/Users.vue'),
        meta: { title: '用户管理' }
      },
      {
        path: 'projects',
        name: 'Projects',
        component: () => import('@/views/system/Projects.vue'),
        meta: { title: '项目管理' }
      },
      {
        path: 'bugs',
        name: 'Bugs',
        component: () => import('@/views/bug/BugList.vue'),
        meta: { title: 'Bug列表' }
      },
      {
        path: 'bugs/:id',
        name: 'BugDetail',
        component: () => import('@/views/bug/BugDetail.vue'),
        meta: { title: 'Bug详情' }
      },
      {
        path: 'bug-stats',
        name: 'BugStatistics',
        component: () => import('@/views/bug/BugStatistics.vue'),
        meta: { title: 'Bug统计' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.meta.requiresAuth !== false && !authStore.isAuthenticated) {
    next('/login')
  } else if (to.path === '/login' && authStore.isAuthenticated) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
