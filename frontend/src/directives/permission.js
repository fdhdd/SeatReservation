/**
 * 权限检查指令 - v-permission
 * 使用示例: <el-button v-permission="'user.manage'">管理用户</el-button>
 */

import { useAuthStore } from '@/store/auth'

export const vPermission = {
  mounted(el, binding) {
    const authStore = useAuthStore()
    const requiredPermission = binding.value

    if (typeof requiredPermission === 'string') {
      if (!authStore.hasPermission(requiredPermission)) {
        el.style.display = 'none'
      }
    } else if (Array.isArray(requiredPermission)) {
      // 检查是否拥有任意一个权限
      if (!authStore.hasAnyPermission(requiredPermission)) {
        el.style.display = 'none'
      }
    }
  },
  updated(el, binding) {
    const authStore = useAuthStore()
    const requiredPermission = binding.value

    if (typeof requiredPermission === 'string') {
      if (!authStore.hasPermission(requiredPermission)) {
        el.style.display = 'none'
      } else {
        el.style.display = ''
      }
    } else if (Array.isArray(requiredPermission)) {
      if (!authStore.hasAnyPermission(requiredPermission)) {
        el.style.display = 'none'
      } else {
        el.style.display = ''
      }
    }
  }
}

/**
 * 菜单权限指令 - v-menu-permissions
 * 使用示例: <div v-menu-permissions="item"></div>
 */
export const vMenuPermissions = {
  mounted(el, binding) {
    const authStore = useAuthStore()
    const menuItem = binding.value

    if (!menuItem || !menuItem.permission) {
      return
    }

    if (!authStore.hasPermission(menuItem.permission)) {
      el.style.display = 'none'
    }
  },
  updated(el, binding) {
    const authStore = useAuthStore()
    const menuItem = binding.value

    if (!menuItem || !menuItem.permission) {
      return
    }

    if (!authStore.hasPermission(menuItem.permission)) {
      el.style.display = 'none'
    } else {
      el.style.display = ''
    }
  }
}

export default {
  install(app) {
    app.directive('permission', vPermission)
    app.directive('menuPermissions', vMenuPermissions)
  }
}
