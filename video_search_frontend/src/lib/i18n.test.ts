import { describe, it, expect } from 'vitest'
import { en, hi, kn, bn, ta, te } from './i18n'
import { LANGUAGE_OPTIONS } from './languages'

const LANGUAGES: Record<string, Record<string, string>> = {
  en,
  hi,
  kn,
  bn,
  ta,
  te,
}

// Keys that are allowed to be identical to the English value (brand names,
// technical terms, or not yet translated in all languages).
const ENGLISH_EQUIVALENT_ALLOWLIST = new Set([
  'productName',
  'navQuery',
  'nativeName',
  'heroTitle',
  'heroEmphasis',
  'heroSubtitle',
  'placeholder',
  'searchAria',
  'runSearch',
  'askByVoice',
  'stopRecording',
  'discardRecording',
  'lookingFor',
  'spokenRequest',
  'change',
  'whereToLook',
  'uploadFootage',
  'searchLibrary',
  'footage',
  'fileHint',
  'dropHint',
  'findTheMoment',
  'searching',
  'nothingIndexed',
  'nothingIndexedBody',
  'watchingFootage',
  'moments',
  'momentsEmptyPrompt',
  'noMatches',
  'noMatchesBody',
  'resultsFor',
  'searchedFor',
  'viewMoments',
  'newSearch',
  'startOver',
  'navHowItWorks',
  'navUpload',
  'navDesign',
  'navTests',
  'navDeveloper',
  'matchSuffix',
  'searchFailed',
  'stageUploading',
  'stageDecoding',
  'stageUnderstanding',
  'stageScanning',
  'stageMatching',
  'stageLocalising',
  'stageClipping',
  'buildIndexTitle',
  'buildIndexEmphasis',
  'buildIndexSubtitle',
  'uploadLongForm',
  'connectSource',
  'connectSourceHint',
  'notBuilt',
  'startIndexing',
  'indexingNow',
  'windowsIndexed',
  'driveHint',
  'driveWarning',
  'videosFound',
  'transcriptLabel',
  'objectsLabel',
  'actionsLabel',
  'audioEventsLabel',
  'vectorsLabel',
  'placeholderVectors',
  'connectDatabase',
  'howTitle',
  'howEmphasis',
  'howSubtitle',
  'testsTitle',
  'testsSubtitle',
  'placeholderBanner',
  'placeholderBannerBody',
  'challengeLabel',
  'handledLabel',
  'queryLabel',
  'tryItOut',
  'runningLabel',
  'walkthroughDone',
  'developerTitle',
  'developerSubtitle',
  'deploymentProfile',
  'deploymentProfileHint',
  'vectorStore',
  'vectorStoreHint',
  'queryModelLabel',
  'queryModelHint',
  'indexModelLabel',
  'indexModelHint',
  'apiKeysLabel',
  'apiKeysHint',
  'activeLabel',
  'stageModels',
  'namedVectors',
  'onboardWelcomeTitle',
  'onboardWelcomeBody',
  'onboardLanguageTitle',
  'onboardLanguageBody',
  'onboardProfileTitle',
  'onboardProfileBody',
  'onboardApiHint',
  'onboardLocalHint',
  'onboardModelTitle',
  'onboardModelBody',
  'onboardKeyTitle',
  'onboardKeyBody',
  'onboardKeyPlaceholder',
  'onboardKeyNote',
  'onboardSkip',
  'onboardNext',
  'onboardFinish',
  'rerunSetup',
  'errorApiKeyRequired',
  'errorUploadTooLarge',
  'errorVideoTooLong',
  'errorRateLimited',
  'errorServerBusy',
  'errorServerBudgetExhausted',
  'errorLibraryIdRequired',
  'errorLocalModelsUnavailable',
  'errorUnknown',
  'developerPageLink',
  'customModelsNote',
])

describe('i18n language coverage', () => {
  it('every language has every Strings key', () => {
    const enKeys = new Set(Object.keys(en))
    for (const [lang, strings] of Object.entries(LANGUAGES)) {
      const missing = [...enKeys].filter((k) => !(k in strings))
      expect(missing).toEqual([], `Language ${lang} is missing keys: ${missing.join(', ')}`)
    }
  })

  it('no language has empty string values', () => {
    for (const [lang, strings] of Object.entries(LANGUAGES)) {
      for (const [key, value] of Object.entries(strings)) {
        expect(value).not.toBe('', `${lang}.${key} is empty`)
      }
    }
  })

  it('no language value equals English except allowlisted keys', () => {
    for (const [lang, strings] of Object.entries(LANGUAGES)) {
      if (lang === 'en') continue
      for (const [key, value] of Object.entries(strings)) {
        if (en[key] === value) {
          expect(ENGLISH_EQUIVALENT_ALLOWLIST.has(key)).toBe(
            true,
            `${lang}.${key} equals English value "${value}" but is not in the allowlist`
          )
        }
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
