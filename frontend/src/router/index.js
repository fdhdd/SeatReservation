import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import DashboardView from '../views/DashboardView.vue'
import UserManagement from '../views/admin/UserManagement.vue'
import RoleManagement from '../views/admin/RoleManagement.vue'
import PermissionManagement from '../views/admin/PermissionManagement.vue'
import { useAuthStore } from '../store/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
    meta: { public: true }
  },
  {
    path: '/',
    name: 'Dashboard',
    component: DashboardView,
    meta: { requiresAuth: true }
  },
  {
    path: '/admin/users',
    name: 'UserManagement',
    component: UserManagement,
    meta: { requiresAuth: true, requiredPermission: 'user.manage' }
  },
  {
    path: '/admin/roles',
    name: 'RoleManagement',
    component: RoleManagement,
    meta: { requiresAuth: true, requiredPermission: 'role.manage' }
  },
  {
    path: '/admin/permissions',
    name: 'PermissionManagement',
    component: PermissionManagement,
    meta: { requiresAuth: true, requiredPermission: 'permission.manage' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to) => {
  const authStore = useAuthStore()

  // 公开路由，直接通过
  if (to.meta.public) {
    return true
  }

  // 需要认证但未登录，重定向到登录页
  if (!authStore.isAuthenticated) {
    return { path: '/login' }
  }

  // 检查权限
  if (to.meta.requiredPermission) {
    if (!authStore.hasPermission(to.meta.requiredPermission)) {
      return { path: '/' }
    }
  }

  return true
})

export default router
