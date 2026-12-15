<script setup lang="ts">
import { onMounted, ref } from 'vue'
import {
  clearStoredToken,
  getCurrentUser,
  getStoredToken,
  type User,
} from '@/services/api'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import MainView from '@/views/MainView.vue'

type ViewName = 'login' | 'register' | 'main'

const activeView = ref<ViewName>('login')
const currentUser = ref<User | null>(null)
const checkingSession = ref(true)
const registeredEmail = ref('')
const loginNotice = ref('')

onMounted(async () => {
  const token = getStoredToken()
  if (!token) {
    checkingSession.value = false
    return
  }

  try {
    currentUser.value = await getCurrentUser(token)
    activeView.value = 'main'
  } catch {
    clearStoredToken()
    currentUser.value = null
    activeView.value = 'login'
  } finally {
    checkingSession.value = false
  }
})

function handleLoginSuccess(user: User) {
  currentUser.value = user
  loginNotice.value = ''
  activeView.value = 'main'
}

function handleRegisterSuccess(email: string) {
  registeredEmail.value = email
  loginNotice.value = 'Cuenta creada correctamente. Ya puedes iniciar sesión.'
  activeView.value = 'login'
}

function handleLogout() {
  clearStoredToken()
  currentUser.value = null
  loginNotice.value = ''
  activeView.value = 'login'
}

function goToRegister() {
  loginNotice.value = ''
  activeView.value = 'register'
}

function goToLogin() {
  activeView.value = 'login'
}
</script>

<template>
  <div v-if="checkingSession" class="auth-shell">
    <div class="session-loader" role="status" aria-live="polite">
      Verificando sesión...
    </div>
  </div>

  <MainView
    v-else-if="activeView === 'main' && currentUser"
    :user="currentUser"
    @logout="handleLogout"
  />

  <RegisterView
    v-else-if="activeView === 'register'"
    @register-success="handleRegisterSuccess"
    @go-login="goToLogin"
  />

  <LoginView
    v-else
    :initial-email="registeredEmail"
    :notice="loginNotice"
    @login-success="handleLoginSuccess"
    @go-register="goToRegister"
  />
</template>

<style scoped>
.session-loader {
  padding: 0.9rem 1.4rem;
  border-radius: var(--radius-md);
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  box-shadow: var(--shadow-sm);
  color: var(--text-secondary);
  font-weight: 500;
}
</style>
