<script setup lang="ts">
import type { User } from '@/services/api'

defineProps<{
  user: User
}>()

const emit = defineEmits<{
  logout: []
}>()
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="topbar-inner">
        <div class="topbar-brand">
          <div class="brand-badge" aria-hidden="true">C</div>
          <span class="brand-name">CatScope</span>
        </div>

        <div class="topbar-actions">
          <span class="user-pill">
            {{ user.nombre }} {{ user.apellido }}
          </span>
          <button type="button" class="btn btn-ghost" @click="emit('logout')">
            Cerrar sesión
          </button>
        </div>
      </div>
    </header>

    <main class="main-content">
      <section class="empty-canvas" aria-label="Área principal">
        <p class="empty-kicker">Sesión iniciada</p>
        <h1 class="empty-title">Vista principal</h1>
        <p class="empty-subtitle">
          Espacio listo para integrar el contenido y buscador de The Cat API.
        </p>
      </section>
    </main>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border-subtle);
}

.topbar-inner {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0.9rem 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.topbar-brand {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
}

.topbar-actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.user-pill {
  padding: 0.42rem 0.85rem;
  border-radius: 999px;
  background: var(--bg-subtle);
  border: 1px solid var(--border-subtle);
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--text-secondary);
}

.main-content {
  flex: 1;
  width: 100%;
  max-width: 1120px;
  margin: 0 auto;
  padding: 2rem 1.5rem;
  display: flex;
}

.empty-canvas {
  flex: 1;
  min-height: 420px;
  border-radius: var(--radius-lg);
  border: 1px dashed var(--border-strong);
  background: rgba(255, 255, 255, 0.72);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 2.5rem 1.5rem;
}

.empty-kicker {
  font-size: 0.78rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--accent);
  background: var(--accent-soft);
  padding: 0.3rem 0.75rem;
  border-radius: 999px;
  margin-bottom: 0.9rem;
}

.empty-title {
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--text-primary);
  margin-bottom: 0.4rem;
}

.empty-subtitle {
  max-width: 420px;
  font-size: 0.95rem;
  color: var(--text-secondary);
}

@media (max-width: 560px) {
  .topbar-inner {
    padding: 0.85rem 1rem;
  }

  .user-pill {
    display: none;
  }

  .main-content {
    padding: 1.25rem 1rem;
  }
}
</style>
