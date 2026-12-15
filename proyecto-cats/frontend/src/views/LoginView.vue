<script setup lang="ts">
import { ref, watch } from 'vue'
import { loginUser, type User } from '@/services/api'

const props = defineProps<{
  initialEmail?: string
  notice?: string
}>()

const emit = defineEmits<{
  loginSuccess: [user: User]
  goRegister: []
}>()

const email = ref(props.initialEmail ?? '')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')

watch(
  () => props.initialEmail,
  (value) => {
    if (value) email.value = value
  },
)

async function handleSubmit() {
  errorMessage.value = ''

  if (!email.value.trim() || !password.value) {
    errorMessage.value = 'Completa tu correo y contraseña.'
    return
  }

  loading.value = true
  try {
    const response = await loginUser({
      email: email.value.trim(),
      password: password.value,
    })
    emit('loginSuccess', response.user)
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo iniciar sesión.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="auth-shell">
    <section class="auth-card" aria-labelledby="login-title">
      <div class="auth-brand">
        <div class="brand-badge" aria-hidden="true">C</div>
        <span class="brand-name">CatScope</span>
      </div>

      <header class="auth-header">
        <h1 id="login-title" class="auth-title">Iniciar sesión</h1>
        <p class="auth-subtitle">Accede con tu cuenta para continuar.</p>
      </header>

      <form class="auth-form" @submit.prevent="handleSubmit" novalidate>
        <div v-if="notice && !errorMessage" class="alert alert-success" role="status">
          {{ notice }}
        </div>

        <div v-if="errorMessage" class="alert alert-error" role="alert">
          {{ errorMessage }}
        </div>

        <div class="field">
          <label for="login-email">Correo electrónico</label>
          <input
            id="login-email"
            v-model="email"
            type="email"
            autocomplete="email"
            placeholder="tu@correo.com"
            required
          />
        </div>

        <div class="field">
          <label for="login-password">Contraseña</label>
          <input
            id="login-password"
            v-model="password"
            type="password"
            autocomplete="current-password"
            placeholder="••••••••"
            required
          />
        </div>

        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? 'Verificando...' : 'Entrar' }}
        </button>
      </form>

      <footer class="auth-footer">
        ¿No tienes cuenta?
        <button type="button" class="link-btn" @click="emit('goRegister')">
          Regístrate aquí
        </button>
      </footer>
    </section>
  </main>
</template>
