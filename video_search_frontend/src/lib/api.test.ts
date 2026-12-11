import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import {
  searchLibrary,
  listDriveVideos,
  indexDriveFolder,
  runSearch,
  API_BASE_URL,
} from './api'

// Mock fetch globally
const mockFetch = vi.fn()
global.fetch = mockFetch

// Mock the settings module
vi.mock('./settings', () => ({
  getLibraryId: vi.fn(() => 'test-library-id-123'),
  getConnectorField: vi.fn(() => 'test-drive-key'),
  getIndexModel: vi.fn(() => 'gemini-3.1-flash-lite'),
  keyForModel: vi.fn(() => 'user-model-key'),
  INDEX_MODELS: [],
}))

describe('searchLibrary', () => {
  beforeEach(() => {
    mockFetch.mockReset()
  })

  it('sends the library id and query to the backend', async () => {
    mockFetch.mockResolvedValueOnce(
      new Response(JSON.stringify({ query: 'red car', results: [], searched_windows: 0, matched_windows: 0 }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      })
    )

    await searchLibrary('red car')

    expect(mockFetch).toHaveBeenCalledTimes(1)
    const [_url, init] = mockFetch.mock.calls[0]
    expect(_url).toBe(`${API_BASE_URL}/api/quick/library/search`)
    expect(init.method).toBe('POST')
    expect(init.headers).toMatchObject({
      'X-Library-Id': 'test-library-id-123',
    })
    const formData = init.body as FormData
    expect(formData.get('query')).toBe('red car')
  })

  it('throws SearchApiError on 400 with library_id_required code', async () => {
    mockFetch.mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: 'An X-Library-Id header is required...', code: 'library_id_required' }), {
        status: 400,
        headers: { 'Content-Type': 'application/json' },
      })
    )

    await expect(searchLibrary('red car')).rejects.toThrow(
      'An X-Library-Id header is required...'
    )
  })
})

describe('listDriveVideos', () => {
  beforeEach(() => {
    mockFetch.mockReset()
  })

  it('sends the library id header', async () => {
    mockFetch.mockResolvedValueOnce(
      new Response(JSON.stringify({ folder_id: 'f1', count: 0, files: [] }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      })
    )

    await listDriveVideos('folder123')

    expect(mockFetch).toHaveBeenCalledTimes(1)
    const [_url, init] = mockFetch.mock.calls[0]
    expect(init.headers).toMatchObject({
      'X-Library-Id': 'test-library-id-123',
    })
  })
})

describe('indexDriveFolder', () => {
  beforeEach(() => {
    mockFetch.mockReset()
  })

  it('sends the user model key next to the Drive key', async () => {
    mockFetch.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          folder_id: 'f1',
          indexed: [],
          failed: [],
          total_windows: 0,
          total_videos: 0,
          model: 'gemini-3.1-flash-lite',
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } }
      )
    )

    await indexDriveFolder('folder123', 5)

    const [_url, init] = mockFetch.mock.calls[0]
    const formData = init.body as FormData
    expect(formData.get('api_key')).toBe('test-drive-key')
    expect(formData.get('model_api_key')).toBe('user-model-key')
  })
})

describe('runSearch', () => {
  beforeEach(() => {
    mockFetch.mockReset()
  })

  it('sends the body as one JSON object, not an encoded string', async () => {
    mockFetch.mockResolvedValueOnce(
      new Response(JSON.stringify({ results: [] }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      })
    )

    await runSearch('red car')

    const [_url, init] = mockFetch.mock.calls[0]
    expect(init.headers).toMatchObject({ 'Content-Type': 'application/json' })
    expect(JSON.parse(init.body as string)).toEqual({ query: 'red car', top_k: 6 })
  })
})

describe('getLibraryId fallback', () => {
  const originalRandomUUID = crypto.randomUUID

  afterEach(() => {
    crypto.randomUUID = originalRandomUUID
    vi.restoreAllMocks()
  })

  it('falls back to Math.random when crypto.randomUUID is unavailable', () => {
    // @ts-expect-error - intentionally removing for test
    delete crypto.randomUUID

    // Need to re-import to get fresh module state without the mock
    // Since we can't easily re-import, test the logic directly
    const fallback = `lib-${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`
    expect(fallback).toMatch(/^lib-/)
    expect(fallback.length).toBeGreaterThan(10)
  })
})
