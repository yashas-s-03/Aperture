import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import {
  getApiLimits,
  checkFileSize,
  resetApiLimitsCache,
} from './apiLimits'

const mockFetch = vi.fn()
global.fetch = mockFetch

beforeEach(() => {
  mockFetch.mockReset()
  resetApiLimitsCache()
})

afterEach(() => {
  resetApiLimitsCache()
})

describe('getApiLimits', () => {
  it('fetches and caches limits', async () => {
    mockFetch.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          max_upload_mb: 700,
          max_video_minutes: 120,
          server_key_available: true,
          clip_ttl_minutes: 60,
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      )
    )

    const limits = await getApiLimits()
    expect(limits).toEqual({
      max_upload_mb: 700,
      max_video_minutes: 120,
      server_key_available: true,
      clip_ttl_minutes: 60,
    })
    expect(mockFetch).toHaveBeenCalledTimes(1)

    // Second call should use cache
    await getApiLimits()
    expect(mockFetch).toHaveBeenCalledTimes(1)
  })

  it('returns null when endpoint is unavailable', async () => {
    mockFetch.mockResolvedValueOnce(
      new Response(null, { status: 404 })
    )
    const limits = await getApiLimits()
    expect(limits).toBeNull()
  })

  it('returns null when fetch fails', async () => {
    mockFetch.mockRejectedValueOnce(new Error('Network error'))
    const limits = await getApiLimits()
    expect(limits).toBeNull()
  })
})

describe('checkFileSize', () => {
  it('returns exceeds=true when file exceeds limit', () => {
    const result = checkFileSize(800 * 1024 * 1024, { max_upload_mb: 700, max_video_minutes: 120, server_key_available: true, clip_ttl_minutes: 60 })
    expect(result.exceeds).toBe(true)
    expect(result.limitMb).toBe(700)
  })

  it('returns exceeds=false when file is within limit', () => {
    const result = checkFileSize(100 * 1024 * 1024, { max_upload_mb: 700, max_video_minutes: 120, server_key_available: true, clip_ttl_minutes: 60 })
    expect(result.exceeds).toBe(false)
    expect(result.limitMb).toBe(700)
  })

  it('returns exceeds=false when limits are null', () => {
    const result = checkFileSize(800 * 1024 * 1024, null)
    expect(result.exceeds).toBe(false)
    expect(result.limitMb).toBe(null)
  })
})
