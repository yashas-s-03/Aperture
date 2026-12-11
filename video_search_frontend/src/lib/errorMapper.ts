import { stringsFor } from './i18n'

export interface ErrorInfo {
  message: string
  retryAfter?: number
  linkToDeveloper?: boolean
}

export interface ErrorMapper {
  map(code: string | undefined, detail: string | undefined): ErrorInfo
}

/** Map backend error codes to localized user-facing messages. */
export class ApiErrorMapper implements ErrorMapper {
  private strings: ReturnType<typeof stringsFor>

  constructor(language: string) {
    this.strings = stringsFor(language)
  }

  map(code: string | undefined, detail: string | undefined): ErrorInfo {
    switch (code) {
      case 'api_key_required':
        return {
          message: this.strings.errorApiKeyRequired,
          linkToDeveloper: true,
        }
      case 'upload_too_large':
        return { message: this.strings.errorUploadTooLarge }
      case 'video_too_long':
        return { message: this.strings.errorVideoTooLong }
      case 'rate_limited':
        return {
          message: this.strings.errorRateLimited,
        }
      case 'server_busy':
        return { message: this.strings.errorServerBusy }
      case 'server_budget_exhausted':
        return { message: this.strings.errorServerBudgetExhausted }
      case 'library_id_required':
        return { message: this.strings.errorLibraryIdRequired }
      case 'local_models_unavailable':
        return { message: this.strings.errorLocalModelsUnavailable }
      case 'provider_auth_failed':
        return {
          message: this.strings.errorProviderAuthFailed,
          linkToDeveloper: true,
        }
      case 'provider_quota_exceeded':
        return { message: this.strings.errorProviderQuotaExceeded }
      case 'provider_unavailable':
        return { message: this.strings.errorProviderUnavailable }
      case 'provider_error':
        return { message: this.strings.errorProviderError }
      default:
        return { message: detail ?? this.strings.errorUnknown }
    }
  }
}

/** Singleton mapper instance, rebuilt when the selected language changes. */
let mapperInstance: ApiErrorMapper | null = null
let mapperLanguage: string | null = null

export function getErrorMapper(language: string): ApiErrorMapper {
  if (!mapperInstance || mapperLanguage !== language) {
    mapperInstance = new ApiErrorMapper(language)
    mapperLanguage = language
  }
  return mapperInstance
}

/** Map an API error response to a user-facing message. */
export function mapApiError(
  code: string | undefined,
  detail: string | undefined,
  language: string,
): ErrorInfo {
  return getErrorMapper(language).map(code, detail)
}

/** Parse an error response body to extract code and detail. */
export function parseErrorBody(body: unknown): { code?: string; detail?: string } {
  if (body && typeof body === 'object') {
    const obj = body as Record<string, unknown>
    return {
      code: typeof obj.code === 'string' ? obj.code : undefined,
      detail: typeof obj.detail === 'string' ? obj.detail : undefined,
    }
  }
  return { code: undefined, detail: undefined }
}
