import { API_BASE_URL } from './api'

export interface ApiLimits {
  max_upload_mb: number
  max_video_minutes: number
  server_key_available: boolean
  clip_ttl_minutes: number
}

let cachedLimits: ApiLimits | null = null
let fetchPromise: Promise<ApiLimits | null> | null = null

/**
 * Fetch runtime limits from the backend, cached per session.
 * Returns null if the endpoint is unavailable (older backend) or the request fails.
 */
export async function getApiLimits(): Promise<ApiLimits | null> {
  if (cachedLimits) return cachedLimits
  if (fetchPromise) return fetchPromise

  fetchPromise = (async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/runtime/limits`, {
        headers: { Accept: 'application/json' },
      })
      if (!res.ok) return null
      const data = (await res.json()) as ApiLimits
      cachedLimits = data
      return data
    } catch {
      return null
    }
  })()

  return fetchPromise
}

/** Reset the cached limits (for tests). */
export function resetApiLimitsCache(): void {
  cachedLimits = null
  fetchPromise = null
}

/** Check if a file size exceeds the upload limit. Returns the limit MB or null if unknown. */
export function checkFileSize(
  fileSizeBytes: number,
  limits: ApiLimits | null,
): { exceeds: boolean; limitMb: number | null } {
  if (!limits) return { exceeds: false, limitMb: null }
  return {
    exceeds: fileSizeBytes > limits.max_upload_mb * 1024 * 1024,
    limitMb: limits.max_upload_mb,
  }
}
