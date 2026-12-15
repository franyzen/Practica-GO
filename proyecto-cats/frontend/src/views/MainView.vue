<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import {
  ApiError,
  fetchCatBreeds,
  searchCatBreeds,
  type CatBreed,
  type User,
} from '@/services/api'

defineProps<{
  user: User
}>()

const emit = defineEmits<{
  logout: []
}>()

const breeds = ref<CatBreed[]>([])
const searchQuery = ref('')
const page = ref(0)
const loading = ref(true)
const errorMessage = ref('')
const activeMode = ref<'catalog' | 'search'>('catalog')

const QUICK_SEARCHES = ['Bengal', 'Siamese', 'Persian', 'Maine Coon', 'Ragdoll']

let debounceTimer: ReturnType<typeof setTimeout> | null = null
let activeController: AbortController | null = null

function cancelPendingRequest() {
  if (activeController) {
    activeController.abort()
    activeController = null
  }
}

async function loadBreeds() {
  cancelPendingRequest()
  const controller = new AbortController()
  activeController = controller

  const term = searchQuery.value.trim()
  loading.value = true
  errorMessage.value = ''

  try {
    if (term) {
      activeMode.value = 'search'
      breeds.value = await searchCatBreeds(term, 12, controller.signal)
    } else {
      activeMode.value = 'catalog'
      breeds.value = await fetchCatBreeds(12, page.value, controller.signal)
    }
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      return
    }
    if (error instanceof ApiError && error.status === 401) {
      emit('logout')
      return
    }
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudieron cargar los datos de gatos.'
  } finally {
    if (activeController === controller) {
      loading.value = false
      activeController = null
    }
  }
}

watch(searchQuery, (newValue, oldValue) => {
  if (debounceTimer) {
    clearTimeout(debounceTimer)
  }

  // Reinicia la página al volver al catálogo general
  if (!newValue.trim() && oldValue.trim()) {
    page.value = 0
  }

  debounceTimer = setTimeout(() => {
    void loadBreeds()
  }, 350)
})

function selectQuickSearch(term: string) {
  searchQuery.value = term
}

function clearSearch() {
  searchQuery.value = ''
}

function changePage(delta: number) {
  const next = page.value + delta
  if (next < 0) return
  page.value = next
  void loadBreeds()
}

function temperamentTags(temperament: string): string[] {
  return temperament
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
    .slice(0, 3)
}

function handleImageError(breed: CatBreed) {
  breed.image_url = null
}

onMounted(() => {
  void loadBreeds()
})

onBeforeUnmount(() => {
  if (debounceTimer) clearTimeout(debounceTimer)
  cancelPendingRequest()
})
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
      <section class="search-panel" aria-label="Buscador de razas">
        <div class="panel-heading">
          <div>
            <h1 class="panel-title">Explorar razas de gatos</h1>
            <p class="panel-subtitle">
              Datos e imágenes consultados en tiempo real desde The Cat API vía FastAPI.
            </p>
          </div>
        </div>

        <div class="search-bar-wrap">
          <svg
            class="search-icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            aria-hidden="true"
          >
            <circle cx="11" cy="11" r="7" />
            <path d="m20 20-3.5-3.5" />
          </svg>

          <input
            v-model="searchQuery"
            type="search"
            class="search-input"
            placeholder="Buscar raza en tiempo real (ej. Bengal, Siamese, Persian)..."
            aria-label="Buscar razas de gatos"
          />

          <button
            v-if="searchQuery.trim()"
            type="button"
            class="clear-btn"
            @click="clearSearch"
          >
            Limpiar
          </button>
        </div>

        <div class="quick-filters">
          <span class="quick-label">Sugerencias:</span>
          <button
            v-for="term in QUICK_SEARCHES"
            :key="term"
            type="button"
            class="chip-btn"
            :class="{ active: searchQuery.trim().toLowerCase() === term.toLowerCase() }"
            @click="selectQuickSearch(term)"
          >
            {{ term }}
          </button>
        </div>
      </section>

      <div class="status-row">
        <p class="status-text">
          <template v-if="loading">
            Consultando The Cat API...
          </template>
          <template v-else-if="activeMode === 'search'">
            {{ breeds.length }} resultado(s) para «{{ searchQuery.trim() }}»
          </template>
          <template v-else>
            Mostrando {{ breeds.length }} razas · Página {{ page + 1 }}
          </template>
        </p>

        <div v-if="activeMode === 'catalog'" class="pagination">
          <button
            type="button"
            class="btn btn-ghost"
            :disabled="loading || page === 0"
            @click="changePage(-1)"
          >
            Anterior
          </button>
          <button
            type="button"
            class="btn btn-ghost"
            :disabled="loading || breeds.length < 12"
            @click="changePage(1)"
          >
            Siguiente
          </button>
        </div>
      </div>

      <div v-if="errorMessage" class="error-box" role="alert">
        <p>{{ errorMessage }}</p>
        <button type="button" class="btn btn-ghost" @click="loadBreeds">
          Reintentar
        </button>
      </div>

      <section v-else-if="loading" class="cats-grid" aria-label="Cargando resultados">
        <article v-for="n in 6" :key="n" class="cat-card skeleton-card">
          <div class="skeleton-img"></div>
          <div class="cat-body">
            <div class="skeleton-line title"></div>
            <div class="skeleton-line"></div>
            <div class="skeleton-line short"></div>
          </div>
        </article>
      </section>

      <section v-else-if="breeds.length === 0" class="empty-state">
        <h2>Sin coincidencias</h2>
        <p>No se encontraron razas para «{{ searchQuery.trim() }}».</p>
        <button type="button" class="btn btn-ghost" @click="clearSearch">
          Ver catálogo completo
        </button>
      </section>

      <section v-else class="cats-grid" aria-label="Resultados de razas">
        <article v-for="breed in breeds" :key="breed.id" class="cat-card">
          <div class="cat-media">
            <img
              v-if="breed.image_url"
              :src="breed.image_url"
              :alt="breed.name"
              loading="lazy"
              @error="handleImageError(breed)"
            />
            <div v-else class="cat-media-fallback">
              Sin imagen disponible
            </div>
          </div>

          <div class="cat-body">
            <div class="cat-header">
              <h2 class="cat-name">{{ breed.name }}</h2>
              <span v-if="breed.origin" class="origin-badge">{{ breed.origin }}</span>
            </div>

            <p v-if="breed.life_span" class="cat-meta">
              Esperanza de vida: {{ breed.life_span }} años
            </p>

            <div v-if="breed.temperament" class="tag-list">
              <span
                v-for="tag in temperamentTags(breed.temperament)"
                :key="tag"
                class="trait-tag"
              >
                {{ tag }}
              </span>
            </div>

            <p v-if="breed.description" class="cat-description">
              {{ breed.description }}
            </p>

            <a
              v-if="breed.wikipedia_url"
              :href="breed.wikipedia_url"
              target="_blank"
              rel="noopener noreferrer"
              class="cat-link"
            >
              Ver en Wikipedia ↗
            </a>
          </div>
        </article>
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
  background: rgba(255, 255, 255, 0.88);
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
  padding: 2rem 1.5rem 3rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.search-panel {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 1.6rem;
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
}

.panel-title {
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--text-primary);
  margin-bottom: 0.25rem;
}

.panel-subtitle {
  font-size: 0.94rem;
  color: var(--text-secondary);
}

.search-bar-wrap {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 0.95rem;
  width: 18px;
  height: 18px;
  color: var(--text-muted);
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: 0.82rem 5.4rem 0.82rem 2.75rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-page);
  font-size: 0.96rem;
  transition: border-color 0.18s ease, box-shadow 0.18s ease, background-color 0.18s ease;
}

.search-input:focus {
  outline: none;
  background: var(--bg-surface);
  border-color: var(--accent);
  box-shadow: 0 0 0 4px var(--accent-ring);
}

.clear-btn {
  position: absolute;
  right: 0.6rem;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  padding: 0.34rem 0.7rem;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--text-secondary);
  cursor: pointer;
}

.clear-btn:hover {
  background: var(--bg-subtle);
  color: var(--text-primary);
}

.quick-filters {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}

.quick-label {
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--text-muted);
  margin-right: 0.2rem;
}

.chip-btn {
  padding: 0.3rem 0.72rem;
  border-radius: 999px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
}

.chip-btn:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.chip-btn.active {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent);
  font-weight: 600;
}

.status-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.status-text {
  font-size: 0.88rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.pagination {
  display: flex;
  gap: 0.5rem;
}

.cats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
  gap: 1.25rem;
}

.cat-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: transform 0.16s ease, box-shadow 0.16s ease;
}

.cat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-card);
}

.cat-media {
  aspect-ratio: 4 / 3;
  background: var(--bg-subtle);
  overflow: hidden;
}

.cat-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.cat-media-fallback {
  width: 100%;
  height: 100%;
  display: grid;
  place-items: center;
  font-size: 0.85rem;
  color: var(--text-muted);
}

.cat-body {
  padding: 1.15rem;
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  flex: 1;
}

.cat-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.6rem;
}

.cat-name {
  font-size: 1.08rem;
  font-weight: 700;
  letter-spacing: -0.015em;
  color: var(--text-primary);
}

.origin-badge {
  flex-shrink: 0;
  padding: 0.2rem 0.55rem;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 0.75rem;
  font-weight: 600;
}

.cat-meta {
  font-size: 0.82rem;
  color: var(--text-muted);
  font-weight: 500;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.trait-tag {
  padding: 0.18rem 0.55rem;
  border-radius: 6px;
  background: var(--bg-subtle);
  color: var(--text-secondary);
  font-size: 0.76rem;
  font-weight: 500;
}

.cat-description {
  font-size: 0.88rem;
  color: var(--text-secondary);
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.cat-link {
  margin-top: auto;
  padding-top: 0.35rem;
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--accent);
  text-decoration: none;
  align-self: flex-start;
}

.cat-link:hover {
  text-decoration: underline;
}

.error-box,
.empty-state {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 2rem 1.5rem;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.85rem;
}

.error-box {
  border-color: var(--danger-border);
  background: var(--danger-bg);
  color: var(--danger-text);
}

.empty-state h2 {
  font-size: 1.15rem;
  font-weight: 700;
  color: var(--text-primary);
}

.empty-state p {
  color: var(--text-secondary);
  font-size: 0.92rem;
}

.skeleton-card:hover {
  transform: none;
  box-shadow: var(--shadow-sm);
}

.skeleton-img {
  aspect-ratio: 4 / 3;
  background: linear-gradient(90deg, #e2e8f0 25%, #f1f5f9 50%, #e2e8f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}

.skeleton-line {
  height: 12px;
  border-radius: 6px;
  background: #e2e8f0;
}

.skeleton-line.title {
  height: 18px;
  width: 60%;
}

.skeleton-line.short {
  width: 40%;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@media (max-width: 560px) {
  .topbar-inner {
    padding: 0.85rem 1rem;
  }

  .user-pill {
    display: none;
  }

  .main-content {
    padding: 1.25rem 1rem 2.25rem;
  }

  .search-panel {
    padding: 1.2rem;
  }
}
</style>
