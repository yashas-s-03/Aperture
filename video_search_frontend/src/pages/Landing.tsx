import { useEffect, useRef, useState } from 'react'
import { Nav } from '../components/Nav'
import { BackgroundVideo } from '../components/BackgroundVideo'
import { ParticleField } from '../components/ParticleField'
import { SourceChoice, type Source } from '../components/SourceChoice'
import { MomentResults } from '../components/MomentResults'
import { StageSequence } from '../components/StageSequence'
import { QueryComposer, EMPTY_ATTACHMENTS, type Attachments } from '../components/QueryComposer'
import { runQuickSearch, searchLibrary, SearchApiError, type QuickSearchResponse, clipUrl } from '../lib/api'
import { getApiLimits, checkFileSize, type ApiLimits } from '../lib/apiLimits'
import { mapApiError } from '../lib/errorMapper'
import type { Recording } from '../components/VoiceRecorder'
import { LANGUAGE_OPTIONS } from '../lib/languages'
import { stringsFor, RTL_LANGUAGES } from '../lib/i18n'
import { QUERY_STAGES } from '../lib/stages'
import { useLanguage, getApiKey } from '../lib/settings'
import type { LibrarySearchResult } from '../lib/api'
import { formatTimestamp } from '../lib/format'

type Step = 'ask' | 'source' | 'results'

export function Landing() {
  const [language] = useLanguage()
  const t = stringsFor(language)
  const rtl = RTL_LANGUAGES.has(language)

  const [step, setStep] = useState<Step>('ask')
  const [query, setQuery] = useState('')
  const [askedQuery, setAskedQuery] = useState('')

  const [recording, setRecording] = useState<Recording | null>(null)
  const [askedRecording, setAskedRecording] = useState<Recording | null>(null)
  const [attachments, setAttachments] = useState<Attachments>(EMPTY_ATTACHMENTS)
  const [askedAttachments, setAskedAttachments] = useState<Attachments>(EMPTY_ATTACHMENTS)

  const [source, setSource] = useState<Source | null>(null)
  const [file, setFile] = useState<File | null>(null)

  const [busy, setBusy] = useState(false)
  const [elapsed, setElapsed] = useState(0)
  const [response, setResponse] = useState<QuickSearchResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [libraryResults, setLibraryResults] = useState<LibrarySearchResult[] | null>(null)
  // 0 means the library itself is empty; >0 means it has windows but none
  // matched this query.  The API distinguishes them, so the UI must too.
  const [librarySearchedWindows, setLibrarySearchedWindows] = useState<number | null>(null)
  const [libraryError, setLibraryError] = useState<string | null>(null)

  const [limits, setLimits] = useState<ApiLimits | null>(null)

  const startedAtRef = useRef<number | null>(null)

  useEffect(() => {
    if (!busy) return
    startedAtRef.current = performance.now()
    const id = window.setInterval(() => {
      if (startedAtRef.current != null) {
        setElapsed((performance.now() - startedAtRef.current) / 1000)
      }
    }, 200)
    return () => {
      window.clearInterval(id)
      startedAtRef.current = null
    }
  }, [busy])

  useEffect(() => {
    let cancelled = false
    ;(async () => {
      const limits = await getApiLimits()
      if (!cancelled) setLimits(limits)
    })()
    return () => {
      cancelled = true
    }
  }, [])

  const stageLabels: Record<string, string> = {
    uploading: t.stageUploading,
    decoding: t.stageDecoding,
    understanding: t.stageUnderstanding,
    scanning: t.stageScanning,
    matching: t.stageMatching,
    localising: t.stageLocalising,
    clipping: t.stageClipping,
  }

  const scrollToResults = () => {
    document.getElementById('results-section')?.scrollIntoView({ behavior: 'smooth' })
  }

  const askQuery = () => {
    const q = query.trim()
    const hasAny =
      q || recording || attachments.images.length > 0 || attachments.reference !== null
    if (!hasAny) return
    setAskedQuery(q)
    setAskedRecording(recording)
    setAskedAttachments(attachments)
    setError(null)
    setStep('source')
  }

  const backToQuery = () => {
    setStep('ask')
    setQuery(askedQuery)
    setRecording(askedRecording)
    setAttachments(askedAttachments)
    setSource(null)
    setError(null)
  }

  const findMoments = async () => {
    if (source === 'library') {
      setBusy(true)
      setElapsed(0)
      setError(null)
      setLibraryError(null)
      setResponse(null)
      setLibraryResults(null)
      setLibrarySearchedWindows(null)

      try {
        const result = await searchLibrary(askedQuery)
        setLibraryResults(result.results)
        setLibrarySearchedWindows(result.searched_windows)
        setStep('results')
        window.setTimeout(scrollToResults, 60)
      } catch (cause) {
        const err = cause instanceof SearchApiError ? cause : new SearchApiError(String(cause))
        const mapped = mapApiError(err.code, err.message, language)
        setLibraryError(mapped.message)
        // Keep the results card mounted so the error is visible; the message
        // guard above stops the "nothing indexed" body rendering alongside it.
        setLibraryResults([])
      } finally {
        setBusy(false)
      }
      return
    }

    if (!file) return

    // Pre-check file size against configured limit
    if (limits) {
      const sizeCheck = checkFileSize(file.size, limits)
      if (sizeCheck.exceeds) {
        const mapped = mapApiError('upload_too_large', undefined, language)
        setError(mapped.message)
        return
      }
    }

    // Check server key availability when no user key is set
    if (limits && !limits.server_key_available) {
      const hasKey = getApiKey('gemini') || getApiKey('openai')
      if (!hasKey) {
        const mapped = mapApiError('api_key_required', undefined, language)
        setError(mapped.message)
        return
      }
    }

    setBusy(true)
    setElapsed(0)
    setError(null)
    setResponse(null)
    setLibraryResults(null)
    setLibraryError(null)

    try {
      const result = await runQuickSearch(
        {
          query: askedQuery,
          audio: askedRecording?.blob ?? null,
          images: askedAttachments.images,
          reference: askedAttachments.reference,
          language: LANGUAGE_OPTIONS.find((item) => item.code === language)?.label ?? 'English',
        },
        file,
      )
      setResponse(result)
      setStep('results')
      window.setTimeout(scrollToResults, 60)
    } catch (cause) {
      const err = cause instanceof SearchApiError ? cause : new SearchApiError(String(cause))
      const mapped = mapApiError(err.code, err.message, language)
      setError(mapped.message)
    } finally {
      setBusy(false)
    }
  }

  const startOver = () => {
    setStep('ask')
    setQuery('')
    setAskedQuery('')
    setRecording(null)
    setAskedRecording(null)
    setAttachments(EMPTY_ATTACHMENTS)
    setAskedAttachments(EMPTY_ATTACHMENTS)
    setSource(null)
    setFile(null)
    setResponse(null)
    setError(null)
    setLibraryResults(null)
    setLibrarySearchedWindows(null)
  }

  const requestLabel =
    askedQuery ||
    (askedRecording ? `${t.spokenRequest} · ${askedRecording.seconds.toFixed(1)}s` : '') ||
    (askedAttachments.images.length ? askedAttachments.images[0].name : '') ||
    (askedAttachments.reference?.name ?? '')

  // Long uploads dominate the wait, so the stage animation is paced off file
  // size. Deliberately generous: finishing early and holding on the last stage
  // reads better than racing to the end and sitting there.
  const expectedSeconds = file ? Math.max(25, Math.min(180, file.size / 1_048_576 / 0.9)) : 30

  return (
    <div className="min-h-screen bg-black text-paper-100" dir={rtl ? 'rtl' : 'ltr'}>
      <section className="relative min-h-screen w-full overflow-hidden bg-black">
        <BackgroundVideo />
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-black/55 via-black/10 to-transparent" />
        <div className="pointer-events-none absolute inset-x-0 bottom-0 h-64 bg-gradient-to-b from-transparent to-black" />

        <div className="relative z-10 flex min-h-screen flex-col">
          <Nav />

          <div className="relative flex flex-1 flex-col items-center justify-center px-6 py-12 text-center md:-translate-y-[6%]">
            <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
              <div className="h-[34rem] w-[34rem] rounded-full border border-glow/10 blur-[1px]" />
              <div className="absolute h-[24rem] w-[24rem] rounded-full border border-glow/15" />
              <div className="absolute h-[15rem] w-[15rem] rounded-full bg-glow/5 blur-3xl" />
            </div>

            <div className="relative w-full">
              <h1
                className="text-5xl leading-tight tracking-tight text-white md:text-6xl lg:text-7xl"
                style={{ fontFamily: "'Instrument Serif', serif" }}
              >
                {t.heroTitle} <span className="italic text-glow">{t.heroEmphasis}</span>
              </h1>
              <p className="mx-auto mt-6 max-w-xl text-balance px-4 text-sm leading-relaxed text-white/70 md:text-base">
                {t.heroSubtitle}
              </p>

              <div className="mx-auto mt-10 w-full max-w-xl">
                {step === 'ask' && (
                  <div>
                    <div>
                      <QueryComposer
                        strings={t}
                        value={query}
                        onChange={setQuery}
                        recording={recording}
                        onRecorded={setRecording}
                        attachments={attachments}
                        onAttachments={setAttachments}
                        disabled={busy}
                        onSubmit={askQuery}
                        onError={setError}
                        rtl={rtl}
                      />
                    </div>
                  </div>
                )}

                {step === 'source' && !busy && (
                  <SourceChoice
                    strings={t}
                    query={requestLabel}
                    source={source}
                    file={file}
                    busy={busy}
                    onChangeQuery={backToQuery}
                    onPickSource={setSource}
                    onPickFile={setFile}
                    onSubmit={findMoments}
                  />
                )}

                {busy && (
                  <StageSequence
                    stages={QUERY_STAGES}
                    labels={stageLabels}
                    elapsedSeconds={elapsed}
                    expectedSeconds={expectedSeconds}
                    active
                  />
                )}

                {step === 'results' && !busy && (
                  <div className="liquid-glass rounded-2xl border border-white/10 bg-ink-900/70 p-4 text-left">
                    <p className="text-[11px] uppercase tracking-widest text-paper-300/40">
                      {t.searchedFor}
                    </p>
                    <p className="mt-1 text-sm text-paper-100">“{requestLabel}”</p>
                    <div className="mt-3 flex gap-2">
                      <button
                        type="button"
                        onClick={scrollToResults}
                        className="flex-1 rounded-xl bg-glow px-4 py-2 text-sm font-medium text-black transition-opacity hover:opacity-90"
                      >
                        {t.viewMoments}
                      </button>
                      <button
                        type="button"
                        onClick={startOver}
                        className="rounded-xl border border-white/15 px-4 py-2 text-sm text-paper-300/70 transition-colors hover:border-white/30 hover:text-paper-100"
                      >
                        {t.newSearch}
                      </button>
                    </div>
                  </div>
                )}

                {source === 'library' && libraryResults !== null && (
                  <div className="liquid-glass rounded-2xl border border-white/10 bg-ink-900/70 p-4 text-left">
                    <p className="text-[11px] uppercase tracking-widest text-paper-300/40">
                      {t.searchedFor}
                    </p>
                    <p className="mt-1 text-sm text-paper-100">“{requestLabel}”</p>
                    <div className="mt-3 flex gap-2">
                      <button
                        type="button"
                        onClick={scrollToResults}
                        className="flex-1 rounded-xl bg-glow px-4 py-2 text-sm font-medium text-black transition-opacity hover:opacity-90"
                      >
                        {t.viewMoments}
                      </button>
                      <button
                        type="button"
                        onClick={startOver}
                        className="rounded-xl border border-white/15 px-4 py-2 text-sm text-paper-300/70 transition-colors hover:border-white/30 hover:text-paper-100"
                      >
                        {t.newSearch}
                      </button>
                    </div>
                    {libraryError && (
                      <p className="mt-3 text-left text-sm text-red-300/90">{libraryError}</p>
                    )}
                    {!libraryError && libraryResults.length === 0 && librarySearchedWindows === 0 && (
                      <div className="mt-3 rounded-xl border border-white/10 bg-ink-800/40 px-4 py-8 text-center">
                        <p className="text-sm text-paper-100">{t.nothingIndexed}</p>
                        <p className="mt-1 text-xs text-paper-300/50">{t.nothingIndexedBody}</p>
                      </div>
                    )}
                    {!libraryError && libraryResults.length === 0 && (librarySearchedWindows ?? 0) > 0 && (
                      <div className="mt-3 rounded-xl border border-white/10 bg-ink-800/40 px-4 py-8 text-center">
                        <p className="text-sm text-paper-100">{t.noMatches}</p>
                        <p className="mt-1 text-xs text-paper-300/50">{t.noMatchesBody}</p>
                      </div>
                    )}
                    {libraryResults.length > 0 && (
                      <div className="mt-3 grid gap-4 sm:grid-cols-2">
                        {libraryResults.map((moment) => (
                          <div key={`${moment.window_id}-${moment.start}`}>
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-mono text-[11px] text-paper-300/40">#{moment.start}</span>
                              <span className="font-mono text-[11px] text-paper-300/50">
                                {formatTimestamp(moment.start)}, {formatTimestamp(moment.end)}
                              </span>
                            </div>
                            <p className="mt-2 text-sm leading-relaxed text-paper-100">
                              {moment.caption || moment.transcript || 'Matching moment'}
                            </p>
                            {moment.media_url ? (
                              <video
                                controls
                                preload="metadata"
                                src={clipUrl(moment.media_url)}
                                className="aspect-video w-full bg-black"
                              />
                            ) : null}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {error && !busy && (
                  <p className="mt-3 text-left text-sm text-red-300/90">{error}</p>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>

      <div className="relative bg-black">
        <ParticleField />
        <section
          id="results-section"
          className="relative z-10 mx-auto w-full max-w-3xl scroll-mt-10 px-6 py-16"
        >
          <div
            className="liquid-glass overflow-hidden rounded-2xl"
            style={{ backgroundColor: 'rgba(20,19,15,0.97)' }}
          >
            <div className="border-b border-ink-700 px-5 py-3">
              <span className="text-sm font-medium text-paper-100">{t.moments}</span>
            </div>
            <MomentResults
              strings={t}
              response={response}
              error={step === 'results' ? null : error}
            />
          </div>
        </section>
      </div>
    </div>
  )
}
