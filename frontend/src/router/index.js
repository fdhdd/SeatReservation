import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import DashboardView from '../views/DashboardView.vue'
import UserManagement from '../views/admin/UserManagement.vue'
import RoleManagement from '../views/admin/RoleManagement.vue'
import PermissionManagement from '../views/admin/PermissionManagement.vue'
import ReservationManagement from '../views/admin/ReservationManagement.vue'
import RoomManagement from '../views/admin/RoomManagement.vue'
import SeatManagement from '../views/admin/SeatManagement.vue'
import SeatReservationView from '../views/student/SeatReservationView.vue'
import MyReservationsView from '../views/student/MyReservationsView.vue'
import InboxView from '../views/student/InboxView.vue'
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
  },
  {
    path: '/reservations/list',
    name: 'ReservationManagement',
    component: ReservationManagement,
    meta: { requiresAuth: true, requiredPermission: 'reservation.manage' }
  },
  {
    path: '/resources/rooms',
    name: 'RoomManagement',
    component: RoomManagement,
    meta: { requiresAuth: true, requiredPermission: 'room.manage' }
  },
  {
    path: '/resources/seats',
    name: 'SeatManagement',
    component: SeatManagement,
    meta: { requiresAuth: true, requiredPermission: 'seat.manage' }
  },
  {
    path: '/reservations/select',
    name: 'SeatReservation',
    component: SeatReservationView,
    meta: { requiresAuth: true, requiredPermission: 'reservation.view' }
  },
  {
    path: '/notifications/inbox',
    name: 'Inbox',
    component: InboxView,
    meta: { requiresAuth: true, requiredPermission: 'reservation.view' }
  },
  {
    path: '/reservations/my',
    name: 'MyReservations',
    component: MyReservationsView,
    meta: { requiresAuth: true, requiredPermission: 'reservation.view' }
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
