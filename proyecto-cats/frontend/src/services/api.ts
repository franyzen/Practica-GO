const API_BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const TOKEN_STORAGE_KEY = 'catapi_access_token'

export interface User {
  id: number
  nombre: string
  apellido: string
  email: string
}

export interface RegisterPayload {
  nombre: string
  apellido: string
  email: string
  password: string
  confirm_password: string
}

export interface LoginPayload {
  email: string
  password: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: User
}

export interface HttpCat {
  status: number
  name: string
  description: string
  image_url: string
  detail_url: string | null
  category: string
}

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

interface ValidationErrorItem {
  msg?: string
}

interface FastApiErrorBody {
  detail?: string | ValidationErrorItem[]
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_STORAGE_KEY)
}

export function setStoredToken(token: string): void {
  localStorage.setItem(TOKEN_STORAGE_KEY, token)
}

export function clearStoredToken(): void {
  localStorage.removeItem(TOKEN_STORAGE_KEY)
}

function extractErrorMessage(body: FastApiErrorBody | null, fallback: string): string {
  if (!body || !body.detail) return fallback
  if (typeof body.detail === 'string') return body.detail
  if (Array.isArray(body.detail) && body.detail.length > 0) {
    const firstMsg = body.detail[0]?.msg
    if (firstMsg) {
      return firstMsg.replace(/^Value error,\s*/i, '')
    }
  }
  return fallback
}

async function requestJson<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  if (!headers.has('Content-Type') && options.body) {
    headers.set('Content-Type', 'application/json')
  }

  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers,
    })
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw error
    }
    throw new ApiError('No se pudo conectar con el servidor. Verifica que FastAPI esté activo.', 0)
  }

  const data = (await response.json().catch(() => null)) as FastApiErrorBody | T | null

  if (!response.ok) {
    const message = extractErrorMessage(
      data as FastApiErrorBody | null,
      `Error en la solicitud (${response.status})`,
    )
    throw new ApiError(message, response.status)
  }

  return data as T
}

function authHeaders(token?: string | null): HeadersInit {
  const resolved = token ?? getStoredToken()
  return resolved ? { Authorization: `Bearer ${resolved}` } : {}
}

export function registerUser(payload: RegisterPayload): Promise<User> {
  return requestJson<User>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function loginUser(payload: LoginPayload): Promise<TokenResponse> {
  const result = await requestJson<TokenResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
  setStoredToken(result.access_token)
  return result
}

export function getCurrentUser(token: string): Promise<User> {
  return requestJson<User>('/auth/me', {
    method: 'GET',
    headers: authHeaders(token),
  })
}

export function fetchHttpCats(
  limit = 12,
  page = 0,
  category?: string,
  signal?: AbortSignal,
): Promise<HttpCat[]> {
  const params = new URLSearchParams({
    limit: String(limit),
    page: String(page),
  })
  if (category) {
    params.set('category', category)
  }
  return requestJson<HttpCat[]>(`/cats/http?${params.toString()}`, {
    method: 'GET',
    headers: authHeaders(),
    signal,
  })
}

export function searchHttpCats(
  query: string,
  limit = 12,
  signal?: AbortSignal,
): Promise<HttpCat[]> {
  const params = new URLSearchParams({
    q: query,
    limit: String(limit),
  })
  return requestJson<HttpCat[]>(`/cats/search?${params.toString()}`, {
    method: 'GET',
    headers: authHeaders(),
    signal,
  })
}
