import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { getLibraryId } from './settings'

const LIBRARY_ID_KEY = 'footageask:library-id'

beforeEach(() => {
  window.localStorage.clear()
})

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('getLibraryId', () => {
  it('generates once and persists the id for later calls', () => {
    vi.stubGlobal('crypto', { randomUUID: () => 'uuid-generated' })

    expect(getLibraryId()).toBe('uuid-generated')
    expect(window.localStorage.getItem(LIBRARY_ID_KEY)).toBe('uuid-generated')
    expect(getLibraryId()).toBe('uuid-generated')
  })

  it('reuses an id already stored in this browser', () => {
    window.localStorage.setItem(LIBRARY_ID_KEY, 'stored-id')
    // If the stored value is ignored this would blow up instead of returning it.
    vi.stubGlobal('crypto', {
      randomUUID: () => {
        throw new Error('should not generate when an id is stored')
      },
    })

    expect(getLibraryId()).toBe('stored-id')
  })

  it('falls back to a timestamp/random id when crypto.randomUUID is unavailable', () => {
    vi.stubGlobal('crypto', {})

    const id = getLibraryId()

    expect(id).toMatch(/^lib-[a-z0-9]+-[a-z0-9]+$/)
    expect(window.localStorage.getItem(LIBRARY_ID_KEY)).toBe(id)
    expect(getLibraryId()).toBe(id)
  })
})
