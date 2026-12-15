<script setup lang="ts">
import { ref } from 'vue'
import { registerUser } from '@/services/api'

const emit = defineEmits<{
  registerSuccess: [email: string]
  goLogin: []
}>()

const nombre = ref('')
const apellido = ref('')
const email = ref('')
const password = ref('')
const confirmPassword = ref('')
const loading = ref(false)
const errorMessage = ref('')

async function handleSubmit() {
  errorMessage.value = ''

  if (nombre.value.trim().length < 2 || apellido.value.trim().length < 2) {
    errorMessage.value = 'Nombre y apellido deben tener al menos 2 caracteres.'
    return
  }

  if (!email.value.trim()) {
    errorMessage.value = 'Ingresa un correo electrónico válido.'
    return
  }

  if (password.value.length < 6) {
    errorMessage.value = 'La contraseña debe tener al menos 6 caracteres.'
    return
  }

  if (password.value !== confirmPassword.value) {
    errorMessage.value = 'Las contraseñas no coinciden.'
    return
  }

  loading.value = true
  try {
    const user = await registerUser({
      nombre: nombre.value.trim(),
      apellido: apellido.value.trim(),
      email: email.value.trim(),
      password: password.value,
      confirm_password: confirmPassword.value,
    })
    emit('registerSuccess', user.email)
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo completar el registro.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="auth-shell">
    <section class="auth-card" aria-labelledby="register-title">
      <div class="auth-brand">
        <div class="brand-badge" aria-hidden="true">C</div>
        <span class="brand-name">CatScope</span>
      </div>

      <header class="auth-header">
        <h1 id="register-title" class="auth-title">Crear cuenta</h1>
        <p class="auth-subtitle">Completa tus datos para registrarte.</p>
      </header>

      <form class="auth-form" @submit.prevent="handleSubmit" novalidate>
        <div v-if="errorMessage" class="alert alert-error" role="alert">
          {{ errorMessage }}
        </div>

        <div class="field-row">
          <div class="field">
            <label for="register-nombre">Nombre</label>
            <input
              id="register-nombre"
              v-model="nombre"
              type="text"
              autocomplete="given-name"
              placeholder="Ana"
              required
            />
          </div>

          <div class="field">
            <label for="register-apellido">Apellido</label>
            <input
              id="register-apellido"
              v-model="apellido"
              type="text"
              autocomplete="family-name"
              placeholder="García"
              required
            />
          </div>
        </div>

        <div class="field">
          <label for="register-email">Correo electrónico</label>
          <input
            id="register-email"
            v-model="email"
            type="email"
            autocomplete="email"
            placeholder="tu@correo.com"
            required
          />
        </div>

        <div class="field">
          <label for="register-password">Contraseña</label>
          <input
            id="register-password"
            v-model="password"
            type="password"
            autocomplete="new-password"
            placeholder="Mínimo 6 caracteres"
            required
          />
        </div>

        <div class="field">
          <label for="register-confirm-password">Confirmar contraseña</label>
          <input
            id="register-confirm-password"
            v-model="confirmPassword"
            type="password"
            autocomplete="new-password"
            placeholder="Repite tu contraseña"
            required
          />
        </div>

        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? 'Creando cuenta...' : 'Registrarse' }}
        </button>
      </form>

      <footer class="auth-footer">
        ¿Ya tienes una cuenta?
        <button type="button" class="link-btn" @click="emit('goLogin')">
          Inicia sesión
        </button>
      </footer>
    </section>
  </main>
</template>
