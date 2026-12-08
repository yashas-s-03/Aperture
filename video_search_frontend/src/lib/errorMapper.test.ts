import { describe, it, expect } from 'vitest'
import { mapApiError, parseErrorBody, ApiErrorMapper } from './errorMapper'

describe('mapApiError', () => {
  it('maps api_key_required to localized message with developer link', () => {
    const result = mapApiError('api_key_required', undefined, 'english')
    expect(result.message).toContain('API key')
    expect(result.linkToDeveloper).toBe(true)
  })

  it('maps upload_too_large', () => {
    const result = mapApiError('upload_too_large', undefined, 'english')
    expect(result.message).toContain('MB limit')
    expect(result.linkToDeveloper).toBeUndefined()
  })

  it('maps video_too_long', () => {
    const result = mapApiError('video_too_long', undefined, 'english')
    expect(result.message).toContain('minute limit')
  })

  it('maps rate_limited with retry-after info', () => {
    const result = mapApiError('rate_limited', undefined, 'english')
    expect(result.message).toContain('Too many requests')
  })

  it('maps server_busy', () => {
    const result = mapApiError('server_busy', undefined, 'english')
    expect(result.message).toContain('busy')
  })

  it('maps server_budget_exhausted', () => {
    const result = mapApiError('server_budget_exhausted', undefined, 'english')
    expect(result.message).toContain('budget')
  })

  it('maps library_id_required', () => {
    const result = mapApiError('library_id_required', undefined, 'english')
    expect(result.message).toContain('library ID')
  })

  it('maps local_models_unavailable', () => {
    const result = mapApiError('local_models_unavailable', undefined, 'english')
    expect(result.message).toContain('local query model')
  })

  it('maps unknown codes to detail message', () => {
    const result = mapApiError('unknown_code', 'Something went wrong', 'english')
    expect(result.message).toBe('Something went wrong')
  })

  it('maps undefined code to unknown error', () => {
    const result = mapApiError(undefined, undefined, 'english')
    expect(result.message).toContain('unexpected error')
  })
})

describe('parseErrorBody', () => {
  it('extracts code and detail from JSON body', () => {
    const result = parseErrorBody({ code: 'api_key_required', detail: 'No key' })
    expect(result.code).toBe('api_key_required')
    expect(result.detail).toBe('No key')
  })

  it('returns undefined for non-object body', () => {
    expect(parseErrorBody(null)).toEqual({ code: undefined, detail: undefined })
    expect(parseErrorBody('string')).toEqual({ code: undefined, detail: undefined })
    expect(parseErrorBody(42)).toEqual({ code: undefined, detail: undefined })
  })
})

describe('ApiErrorMapper', () => {
  it('returns localized messages for different languages', () => {
    const mapper = new ApiErrorMapper('hindi')
    const result = mapper.map('api_key_required', undefined)
    expect(result.message).toContain('API')
  })

  it('falls back to English for unknown language', () => {
    const mapper = new ApiErrorMapper('unknown_lang')
    const result = mapper.map('api_key_required', undefined)
    expect(result.message).toContain('API key')
  })
})
