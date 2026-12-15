const API_BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const TOKEN_STORAGE_KEY = 'catscope_access_token'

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
  } catch {
    throw new Error('No se pudo conectar con el servidor. Verifica que FastAPI esté activo.')
  }

  const data = (await response.json().catch(() => null)) as FastApiErrorBody | T | null

  if (!response.ok) {
    const message = extractErrorMessage(
      data as FastApiErrorBody | null,
      `Error en la solicitud (${response.status})`,
    )
    throw new Error(message)
  }

  return data as T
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
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })
}
