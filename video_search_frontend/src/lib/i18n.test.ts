import { describe, it, expect } from 'vitest'
import { en, hi, kn, bn, ta, te } from './i18n'
import type { Strings } from './i18n'
import { LANGUAGE_OPTIONS } from './languages'

const LANGUAGES: Record<string, Strings> = {
  en,
  hi,
  kn,
  bn,
  ta,
  te,
}

// Keys that may legitimately stay in English (brand names, product nouns).
// Keep this tiny: a long list would make the "no English duplicates" check
// meaningless.
const ENGLISH_EQUIVALENT_ALLOWLIST = new Set(['productName'])

describe('i18n language coverage', () => {
  it('every language has every Strings key', () => {
    for (const [, strings] of Object.entries(LANGUAGES)) {
      const missing = Object.keys(en).filter((k: string) => !(k in strings))
      expect(missing).toEqual([])
    }
  })

  it('no language has empty string values', () => {
    for (const [, strings] of Object.entries(LANGUAGES)) {
      for (const [, value] of Object.entries(strings)) {
        expect(value).not.toBe('')
      }
    }
  })

  it('no language value equals English except allowlisted keys', () => {
    for (const [lang, strings] of Object.entries(LANGUAGES)) {
      if (lang === 'en') continue
      for (const key of Object.keys(strings) as (keyof Strings)[]) {
        const value = strings[key]
        if (en[key] === value) {
          expect(ENGLISH_EQUIVALENT_ALLOWLIST.has(key)).toBe(true)
        }
      }
    }
  })

  it('keeps the English-equivalent allowlist deliberately small', () => {
    expect(ENGLISH_EQUIVALENT_ALLOWLIST.size).toBeLessThan(10)
  })

  it('localizes the provider error messages in every language', () => {
    const keys: (keyof Strings)[] = [
      'errorProviderAuthFailed',
      'errorProviderQuotaExceeded',
      'errorProviderUnavailable',
      'errorProviderError',
    ]
    for (const [lang, strings] of Object.entries(LANGUAGES)) {
      if (lang === 'en') continue
      for (const key of keys) {
        expect(strings[key]).not.toBe(en[key])
      }
    }
  })
})

describe('language selector consistency', () => {
  it('LANGUAGE_OPTIONS matches the languages in i18n.ts', () => {
    const i18nLanguages = Object.keys(LANGUAGES).sort()
    const optionsLanguages = LANGUAGE_OPTIONS.map((o) => o.code).sort()
    expect(optionsLanguages).toEqual(i18nLanguages)
  })
})
