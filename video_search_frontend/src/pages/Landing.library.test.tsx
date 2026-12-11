import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'

const mocks = vi.hoisted(() => ({
  searchLibrary: vi.fn(),
  runQuickSearch: vi.fn(),
}))

vi.mock('../lib/api', () => ({
  searchLibrary: mocks.searchLibrary,
  runQuickSearch: mocks.runQuickSearch,
  SearchApiError: class SearchApiError extends Error {
    code?: string

    constructor(message: string, code?: string) {
      super(message)
      this.code = code
    }
  },
  // Real helper concatenates API_BASE_URL; a fixed origin keeps the assertion
  // readable and proves the component uses the helper rather than the raw path.
  clipUrl: (path: string) => `http://api.test${path}`,
}))

vi.mock('../lib/apiLimits', () => ({
  getApiLimits: vi.fn().mockResolvedValue(null),
  checkFileSize: vi.fn(),
}))

// The hero video and canvas are irrelevant here and jsdom cannot decode media.
vi.mock('../components/BackgroundVideo', () => ({ BackgroundVideo: () => null }))
vi.mock('../components/ParticleField', () => ({ ParticleField: () => null }))

import { SearchApiError } from '../lib/api'
import { Landing } from './Landing'

function ask(query: string) {
  fireEvent.change(screen.getByLabelText('Search your footage'), {
    target: { value: query },
  })
  fireEvent.click(screen.getByLabelText('Run search'))
}

function chooseLibraryAndSearch() {
  fireEvent.click(screen.getByRole('button', { name: 'Search existing library' }))
  fireEvent.click(screen.getByRole('button', { name: 'Find the moment' }))
}

beforeEach(() => {
  window.localStorage.clear()
  window.sessionStorage.clear()
  mocks.searchLibrary.mockReset()
  mocks.runQuickSearch.mockReset()
  // jsdom does not implement scrolling; the component calls it after results.
  Element.prototype.scrollIntoView = vi.fn()
})

afterEach(async () => {
  // Landing schedules a 60 ms scroll after results; let it fire inside the
  // jsdom environment instead of after teardown, where `document` is gone.
  await new Promise((resolve) => setTimeout(resolve, 90))
  cleanup()
  vi.unstubAllGlobals()
})

describe('Landing library mode', () => {
  it('submits the typed query through searchLibrary', async () => {
    mocks.searchLibrary.mockResolvedValue({
      query: 'red car',
      filter: {},
      results: [],
      searched_windows: 0,
      matched_windows: 0,
    })

    render(<Landing />)
    ask('red car')
    chooseLibraryAndSearch()

    await waitFor(() => expect(mocks.searchLibrary).toHaveBeenCalledWith('red car'))
    expect(mocks.runQuickSearch).not.toHaveBeenCalled()
  })

  it('renders the empty-library message only when the result list is empty', async () => {
    mocks.searchLibrary.mockResolvedValue({ results: [], searched_windows: 0, matched_windows: 0 })

    render(<Landing />)
    ask('red car')
    chooseLibraryAndSearch()

    expect(await screen.findByText('Nothing indexed yet')).toBeTruthy()
  })

  it('renders no-matches, not nothing-indexed, when a populated library matches nothing', async () => {
    mocks.searchLibrary.mockResolvedValue({
      results: [],
      searched_windows: 42,
      matched_windows: 0,
    })

    render(<Landing />)
    ask('gibberish that matches nothing')
    chooseLibraryAndSearch()

    expect(await screen.findByText('No matching moments')).toBeTruthy()
    expect(screen.queryByText('Nothing indexed yet')).toBeNull()
  })

  it('renders a matching moment and plays its media_url', async () => {
    mocks.searchLibrary.mockResolvedValue({
      results: [
        {
          video_id: 'v1',
          video_name: 'street.mp4',
          window_id: 'w1',
          start: 12,
          end: 18,
          caption: 'A red car drives past the cafe',
          transcript: '',
          camera: null,
          recorded_at: null,
          score: 0.9,
          relative: 0.9,
          media_url: '/media/clips/w1.mp4',
        },
      ],
    })

    const { container } = render(<Landing />)
    ask('red car')
    chooseLibraryAndSearch()

    expect(await screen.findByText('A red car drives past the cafe')).toBeTruthy()
    expect(screen.queryByText('Nothing indexed yet')).toBeNull()
    const video = container.querySelector('video')
    expect(video).not.toBeNull()
    expect(video?.getAttribute('src')).toBe('http://api.test/media/clips/w1.mp4')
  })

  it('shows the localized library_id_required message for a 400', async () => {
    mocks.searchLibrary.mockRejectedValue(
      new SearchApiError('X-Library-Id header required', 'library_id_required'),
    )

    render(<Landing />)
    ask('red car')
    chooseLibraryAndSearch()

    expect(
      await screen.findByText('A library ID is required. Please refresh and try again.'),
    ).toBeTruthy()
    // The error guard wins: the empty-library copy must not appear too.
    expect(screen.queryByText('Nothing indexed yet')).toBeNull()
  })
})
