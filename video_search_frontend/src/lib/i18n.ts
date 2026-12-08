// UI copy per language. Selecting a language switches the whole interface and
// the example query, and is also injected into the model prompt so responses
// come back in the same language.
//
// NOTE: these translations are machine-authored. Have a native speaker review
// them before relying on them in front of an audience.

export interface Strings {
  /** Native name of the language, for the model prompt. */
  nativeName: string
  /** Product name, transliterated into each script rather than translated. */
  productName: string
  navQuery: string
  heroTitle: string
  heroEmphasis: string
  heroSubtitle: string
  placeholder: string
  searchAria: string
  runSearch: string
  askByVoice: string
  stopRecording: string
  discardRecording: string
  lookingFor: string
  spokenRequest: string
  change: string
  whereToLook: string
  uploadFootage: string
  searchLibrary: string
  footage: string
  fileHint: string
  dropHint: string
  findTheMoment: string
  searching: string
  nothingIndexed: string
  nothingIndexedBody: string
  watchingFootage: string
  moments: string
  momentsEmptyPrompt: string
  noMatches: string
  noMatchesBody: string
  resultsFor: string
  searchedFor: string
  viewMoments: string
  newSearch: string
  startOver: string
  navHowItWorks: string
  navUpload: string
  navDesign: string
  navTests: string
  navDeveloper: string
  matchSuffix: string
  searchFailed: string
  stageUploading: string
  stageDecoding: string
  stageUnderstanding: string
  stageScanning: string
  stageMatching: string
  stageLocalising: string
  stageClipping: string
  // Preprocess page
  buildIndexTitle: string
  buildIndexEmphasis: string
  buildIndexSubtitle: string
  uploadLongForm: string
  connectSource: string
  connectSourceHint: string
  notBuilt: string
  startIndexing: string
  indexingNow: string
  windowsIndexed: string
  driveHint: string
  driveWarning: string
  videosFound: string
  transcriptLabel: string
  objectsLabel: string
  actionsLabel: string
  audioEventsLabel: string
  vectorsLabel: string
  placeholderVectors: string
  connectDatabase: string
  // How it works page
  howTitle: string
  howEmphasis: string
  howSubtitle: string
  // Tests page
  testsTitle: string
  testsSubtitle: string
  placeholderBanner: string
  placeholderBannerBody: string
  challengeLabel: string
  handledLabel: string
  queryLabel: string
  tryItOut: string
  runningLabel: string
  walkthroughDone: string
  // Developer page
  developerTitle: string
  developerSubtitle: string
  deploymentProfile: string
  deploymentProfileHint: string
  vectorStore: string
  vectorStoreHint: string
  queryModelLabel: string
  queryModelHint: string
  indexModelLabel: string
  indexModelHint: string
  apiKeysLabel: string
  apiKeysHint: string
  activeLabel: string
  stageModels: string
  namedVectors: string
  onboardWelcomeTitle: string
  onboardWelcomeBody: string
  onboardLanguageTitle: string
  onboardLanguageBody: string
  onboardProfileTitle: string
  onboardProfileBody: string
  onboardApiHint: string
  onboardLocalHint: string
  onboardModelTitle: string
  onboardModelBody: string
  onboardKeyTitle: string
  onboardKeyBody: string
  onboardKeyPlaceholder: string
  onboardKeyNote: string
  onboardSkip: string
  onboardNext: string
  onboardFinish: string
  rerunSetup: string
  // Error messages
  errorApiKeyRequired: string
  errorUploadTooLarge: string
  errorVideoTooLong: string
  errorRateLimited: string
  errorServerBusy: string
  errorServerBudgetExhausted: string
  errorLibraryIdRequired: string
  errorLocalModelsUnavailable: string
  errorUnknown: string
  developerPageLink: string
}

const en: Strings = {
  productName: 'Aperture',
  navQuery: 'Query',
  nativeName: 'English',
  heroTitle: 'Ask your footage',
  heroEmphasis: 'anything',
  heroSubtitle:
    'Natural-language search across video archives, ask in your own language and retrieve the exact moment.',
  placeholder: 'a person opening a red door at night',
  searchAria: 'Search your footage',
  runSearch: 'Run search',
  askByVoice: 'Ask by voice',
  stopRecording: 'Stop recording',
  discardRecording: 'Discard recording',
  lookingFor: 'Looking for',
  spokenRequest: 'Spoken request',
  change: 'Change',
  whereToLook: 'Where should I look?',
  uploadFootage: 'Upload footage',
  searchLibrary: 'Search existing library',
  footage: 'Footage',
  fileHint: 'MP4, WebM, MOV, AVI, or MKV.',
  dropHint: 'Drop a video here, or click to browse',
  findTheMoment: 'Find the moment',
  searching: 'Searching…',
  nothingIndexed: 'Nothing indexed yet',
  nothingIndexedBody:
    'There is no indexed library on this machine right now. Upload footage instead and it will be searched directly.',
  watchingFootage: 'Watching the footage',
  moments: 'Moments',
  momentsEmptyPrompt: 'Ask a question above, then choose the footage to search.',
  noMatches: 'No matching moments',
  noMatchesBody: 'Nothing in this footage matched that description. Try describing it differently.',
  resultsFor: 'Results for',
  searchedFor: 'Searched for',
  viewMoments: 'View moments',
  newSearch: 'New search',
  startOver: 'Start over',
  navHowItWorks: 'How it works',
  navUpload: 'Preprocess',
  navDesign: 'Design',
  navTests: 'Tests',
  navDeveloper: 'Developer',
  matchSuffix: 'match',
  searchFailed: 'The search could not be completed.',
  stageUploading: 'Uploading footage',
  stageDecoding: 'Decoding and probing duration',
  stageUnderstanding: 'Understanding the request',
  stageScanning: 'Scanning visual, audio, and speech',
  stageMatching: 'Matching against the request',
  stageLocalising: 'Localising exact moments',
  stageClipping: 'Cutting playable clips',
  buildIndexTitle: 'Build the',
  buildIndexEmphasis: 'index',
  buildIndexSubtitle:
    'Upload long-form footage and watch it become time-aligned, searchable windows. Uses the indexing model selected in Developer settings.',
  uploadLongForm: 'Upload long-form video',
  connectSource: 'Connect a source',
  connectSourceHint: 'Point the index at footage you already have instead of uploading it.',
  notBuilt: 'not built',
  startIndexing: 'Start indexing',
  indexingNow: 'Indexing…',
  windowsIndexed: 'windows indexed',
  driveHint: 'Paste a folder link shared as “anyone with the link”.',
  driveWarning:
    'Needs a Google Cloud project you administer, with the Drive API enabled. A key from AI Studio will not work: it belongs to a Google-managed project you cannot enable APIs on.',
  videosFound: 'videos found',
  transcriptLabel: 'transcript',
  objectsLabel: 'objects',
  actionsLabel: 'actions',
  audioEventsLabel: 'audio events',
  vectorsLabel: 'vectors',
  placeholderVectors: 'Placeholder vectors: hashes of the window text, not learned embeddings.',
  connectDatabase: 'Connect a database',
  howTitle: 'How it',
  howEmphasis: 'works',
  howSubtitle: 'The path a video takes from upload to a playable answer.',
  testsTitle: 'Edge cases',
  testsSubtitle:
    'Inputs chosen to stress a specific assumption in the architecture, rather than to show it working on easy footage.',
  placeholderBanner: 'Metrics on this page are placeholders pending real runs, not measured results.',
  placeholderBannerBody:
    'Every card is marked placeholder and “Try it out” replays a scripted walkthrough on a timer.',
  challengeLabel: 'Challenge',
  handledLabel: 'How the architecture handles it',
  queryLabel: 'Query',
  tryItOut: 'Try it out',
  runningLabel: 'Running…',
  walkthroughDone: 'Scripted replay, not a live run.',
  developerTitle: 'Developer',
  developerSubtitle: 'Runtime configuration for this browser. Applied to the next run.',
  deploymentProfile: 'Deployment profile',
  deploymentProfileHint:
    'Where models run. This decides the vector contract, so an index built under one profile cannot be searched under the other.',
  vectorStore: 'Vector store',
  vectorStoreHint:
    'Where indexed windows are written. The single-call search path uses neither; it holds no state.',
  queryModelLabel: 'Query model',
  queryModelHint: 'Locates matching sections when a search runs.',
  indexModelLabel: 'Indexing model',
  indexModelHint: 'Segments uploaded footage into windows and describes each one.',
  apiKeysLabel: 'API keys',
  apiKeysHint:
    'Sent with the request and held in sessionStorage only, so they are dropped when this tab closes. Never written to disk.',
  activeLabel: 'Active',
  stageModels: 'stage models',
  namedVectors: 'named vectors',
  onboardWelcomeTitle: 'Ask your footage anything',
  onboardWelcomeBody:
    'Search video by describing what you are looking for, in your own language, by typing, speaking, or showing a reference image. A few quick choices and you are set up. No account needed.',
  onboardLanguageTitle: 'Pick your language',
  onboardLanguageBody: 'Changes the whole interface and the language answers come back in.',
  onboardProfileTitle: 'Where should models run?',
  onboardProfileBody: 'This decides the vector contract, so it is worth getting right up front.',
  onboardApiHint: 'Hosted. Fastest to start, needs a key.',
  onboardLocalHint: 'On your machine. No key, needs downloads.',
  onboardModelTitle: 'Choose your models',
  onboardModelBody: 'One model finds moments, the other builds the index. Both changeable later.',
  onboardKeyTitle: 'Add an API key',
  onboardKeyBody: 'Optional. Leave blank to use the key configured on the server.',
  onboardKeyPlaceholder: 'Paste a key, or skip',
  onboardKeyNote:
    'Held in sessionStorage for this tab only, dropped when you close it, and never written to disk.',
  onboardSkip: 'Skip setup',
  onboardNext: 'Continue',
  onboardFinish: 'Start searching',
  rerunSetup: 'Run setup again',
  // Error messages
  errorApiKeyRequired: 'No API key available. Enter one in Developer settings or paste your key below.',
  errorUploadTooLarge: 'The upload is larger than the {maxUploadMB} MB limit. Choose a smaller file.',
  errorVideoTooLong: 'The video is longer than the {maxVideoMinutes} minute limit. Upload a shorter video.',
  errorRateLimited: 'Too many requests. Try again in {retryAfter} seconds.',
  errorServerBusy: 'The server is busy with other video requests. Try again shortly.',
  errorServerBudgetExhausted: "The server's daily budget has been exhausted. Try again later.",
  errorLibraryIdRequired: 'A library ID is required. Please refresh and try again.',
  errorLocalModelsUnavailable: 'The local query model stack is not available on this deployment.',
  errorUnknown: 'An unexpected error occurred. Please try again.',
  developerPageLink: 'Go to Developer page',
}

const hi: Strings = {
  ...en,
  navDesign: 'डिज़ाइन',
  buildIndexTitle: 'सूचकांक',
  buildIndexEmphasis: 'बनाएँ',
  buildIndexSubtitle: 'लंबा फुटेज अपलोड करें और उसे समय-संरेखित, खोजने योग्य विंडो में बदलते देखें। डेवलपर सेटिंग्स में चुने गए मॉडल का उपयोग होता है।',
  uploadLongForm: 'लंबा वीडियो अपलोड करें',
  connectSource: 'स्रोत जोड़ें',
  connectSourceHint: 'अपलोड करने के बजाय पहले से मौजूद फुटेज की ओर सूचकांक को इंगित करें।',
  notBuilt: 'नहीं बना',
  startIndexing: 'अनुक्रमण शुरू करें',
  indexingNow: 'अनुक्रमण हो रहा है…',
  windowsIndexed: 'विंडो अनुक्रमित',
  driveHint: '“लिंक वाले किसी भी व्यक्ति” के रूप में साझा फ़ोल्डर लिंक चिपकाएँ।',
  driveWarning: 'ऐसा Google Cloud प्रोजेक्ट चाहिए जिसका आप प्रशासन करते हों और जिसमें Drive API सक्षम हो। AI Studio की कुंजी काम नहीं करेगी।',
  videosFound: 'वीडियो मिले',
  transcriptLabel: 'प्रतिलेख',
  objectsLabel: 'वस्तुएँ',
  actionsLabel: 'क्रियाएँ',
  audioEventsLabel: 'ध्वनि घटनाएँ',
  vectorsLabel: 'सदिश',
  placeholderVectors: 'प्लेसहोल्डर सदिश: विंडो पाठ के हैश, सीखे गए एम्बेडिंग नहीं।',
  connectDatabase: 'डेटाबेस जोड़ें',
  howTitle: 'यह कैसे',
  howEmphasis: 'काम करता है',
  howSubtitle: 'अपलोड से चलाने योग्य उत्तर तक वीडियो का मार्ग।',
  testsTitle: 'किनारे के मामले',
  testsSubtitle: 'ऐसे इनपुट जो आर्किटेक्चर की किसी विशिष्ट धारणा पर दबाव डालते हैं, न कि आसान फुटेज पर काम दिखाने के लिए।',
  placeholderBanner: 'इस पृष्ठ के आँकड़े प्लेसहोल्डर हैं, मापे गए परिणाम नहीं।',
  placeholderBannerBody: 'हर कार्ड प्लेसहोल्डर चिह्नित है और “आज़माएँ” एक स्क्रिप्टेड वॉकथ्रू चलाता है।',
  challengeLabel: 'चुनौती',
  handledLabel: 'आर्किटेक्चर इसे कैसे संभालता है',
  queryLabel: 'प्रश्न',
  tryItOut: 'आज़माएँ',
  runningLabel: 'चल रहा है…',
  walkthroughDone: 'स्क्रिप्टेड रीप्ले, लाइव रन नहीं।',
  developerTitle: 'डेवलपर',
  developerSubtitle: 'इस ब्राउज़र के लिए रनटाइम कॉन्फ़िगरेशन। अगले रन पर लागू।',
  deploymentProfile: 'तैनाती प्रोफ़ाइल',
  deploymentProfileHint: 'मॉडल कहाँ चलते हैं। यह सदिश अनुबंध तय करता है, इसलिए एक प्रोफ़ाइल में बना सूचकांक दूसरी में खोजा नहीं जा सकता।',
  vectorStore: 'सदिश भंडार',
  vectorStoreHint: 'अनुक्रमित विंडो कहाँ लिखी जाती हैं। एकल-कॉल खोज पथ इनमें से किसी का उपयोग नहीं करता।',
  queryModelLabel: 'प्रश्न मॉडल',
  queryModelHint: 'खोज चलने पर मेल खाते अनुभाग ढूँढता है।',
  indexModelLabel: 'अनुक्रमण मॉडल',
  indexModelHint: 'अपलोड किए गए फुटेज को विंडो में बाँटता है और प्रत्येक का वर्णन करता है।',
  apiKeysLabel: 'API कुंजियाँ',
  apiKeysHint: 'अनुरोध के साथ भेजी जाती हैं और केवल sessionStorage में रहती हैं। डिस्क पर कभी नहीं लिखी जातीं।',
  activeLabel: 'सक्रिय',
  stageModels: 'चरण मॉडल',
  namedVectors: 'नामित सदिश',
  productName: 'अपर्चर',
  navQuery: 'खोज',
  nativeName: 'हिन्दी',
  heroTitle: 'अपने फुटेज से पूछें',
  heroEmphasis: 'कुछ भी',
  heroSubtitle:
    'वीडियो संग्रह में प्राकृतिक भाषा खोज, अपनी भाषा में पूछें और ठीक वही पल पाएँ।',
  placeholder: 'रात में लाल दरवाज़ा खोलता हुआ व्यक्ति',
  searchAria: 'अपने फुटेज में खोजें',
  runSearch: 'खोजें',
  askByVoice: 'बोलकर पूछें',
  stopRecording: 'रिकॉर्डिंग रोकें',
  discardRecording: 'रिकॉर्डिंग हटाएँ',
  lookingFor: 'खोज रहे हैं',
  spokenRequest: 'बोला गया अनुरोध',
  change: 'बदलें',
  whereToLook: 'मुझे कहाँ देखना चाहिए?',
  uploadFootage: 'फुटेज अपलोड करें',
  searchLibrary: 'मौजूदा लाइब्रेरी खोजें',
  footage: 'फुटेज',
  fileHint: 'MP4, WebM, MOV, AVI या MKV।',
  dropHint: 'यहाँ वीडियो छोड़ें, या ब्राउज़ करने के लिए क्लिक करें',
  findTheMoment: 'वह पल खोजें',
  searching: 'खोज रहे हैं…',
  nothingIndexed: 'अभी कुछ भी अनुक्रमित नहीं है',
  nothingIndexedBody:
    'इस मशीन पर अभी कोई अनुक्रमित लाइब्रेरी नहीं है। इसके बजाय फुटेज अपलोड करें, उसे सीधे खोजा जाएगा।',
  watchingFootage: 'फुटेज देखा जा रहा है',
  moments: 'पल',
  momentsEmptyPrompt: 'ऊपर प्रश्न पूछें, फिर खोजने के लिए फुटेज चुनें।',
  noMatches: 'कोई मेल खाता पल नहीं',
  noMatchesBody: 'इस फुटेज में उस विवरण से कुछ मेल नहीं खाया। इसे अलग तरह से बताएँ।',
  resultsFor: 'परिणाम',
  searchedFor: 'खोजा गया',
  viewMoments: 'पल देखें',
  newSearch: 'नई खोज',
  startOver: 'फिर से शुरू करें',
  navHowItWorks: 'यह कैसे काम करता है',
  navUpload: 'प्रीप्रोसेस',
  navTests: 'परीक्षण',
  navDeveloper: 'डेवलपर',
  matchSuffix: 'मेल',
  errorApiKeyRequired: 'कोई API की उपलब्ध नहीं है। डेवलपर सेटिंग्स में दर्ज करें या नीचे अपनी की पेस्ट करें।',
  errorUploadTooLarge: 'अपलोड {maxUploadMB} MB से बड़ा है। छोटी फ़ाइल चुनें।',
  errorVideoTooLong: 'वीडियो {maxVideoMinutes} मिनट से अधिक लंबा है। छोटा वीडियो अपलोड करें।',
  errorRateLimited: 'बहुत अनुरोध। {retryAfter} सेकंड बाद पुनः प्रयास करें।',
  errorServerBusy: 'सर्वर दूसरे वीडियो अनुरोधों में व्यस्त है। थोड़ी देर बाद प्रयास करें।',
  errorServerBudgetExhausted: 'सर्वर का दैनिक बजट समाप्त हो गया है। बाद में प्रयास करें।',
  errorLibraryIdRequired: 'लाइब्रेरी आईडी आवश्यक है। रीफ्रेश करके पुनः प्रयास करें।',
  errorLocalModelsUnavailable: 'स्थानीय क्वेरी मॉडल स्टैक इस तैनाती पर उपलब्ध नहीं है।',
  errorUnknown: 'अप्रत्याशित त्रुटि हुई। पुनः प्रयास करें।',
  developerPageLink: 'डेवलपर पृष्ठ पर जाएँ',
}
const kn: Strings = {
  ...en,
  navDesign: 'ವಿನ್ಯಾಸ',
  productName: 'ಅಪರಚಾರ',
  navQuery: 'ಅನುಸಂಧಾನ',
  nativeName: 'ಕನ್ನಡ',
  heroTitle: 'ನಿಮ್ಮ ದೃಶ್ಯಾವಳಿಯನ್ನು ಕೇಳಿ',
  heroEmphasis: 'ಏನಾದರೂ',
  heroSubtitle: 'ವೀಡಿಯೊ ಸಂಗ್ರಹದಲ್ಲಿ ಸಹಜ ಭಾಷೆಯ ಹುಡುಕಾಟ, ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಕೇಳಿ ಮತ್ತು ನಿಖರವಾದ ಕ್ಷಣವನ್ನು ಪಡೆಯಿರಿ.',
  placeholder: 'ರಾತ್ರಿ ಕೆಂಪು ಬಾಗಿಲು ತೆರೆಯುತ್ತಿರುವ ವ್ಯಕ್ತಿ',
  searchAria: 'ನಿಮ್ಮ ದೃಶ್ಯಾವಳಿಯಲ್ಲಿ ಹುಡುಕಿ',
  runSearch: 'ಹುಡುಕಿ',
  askByVoice: 'ಧ್ವನಿಯ ಮೂಲಕ ಕೇಳಿ',
  stopRecording: 'ರೆಕಾರ್ಡಿಂಗ್ ನಿಲ್ಲಿಸಿ',
  discardRecording: 'ರೆಕಾರ್ಡಿಂಗ್ ಅಳಿಸಿ',
  lookingFor: 'ಹುಡುಕುತ್ತಿರುವವು',
  spokenRequest: 'ಮಾತನಾಡಿದ ವಿನಂತಿ',
  change: 'ಬದಲಾಯಿಸಿ',
  whereToLook: 'ನಾನು ಎಲ್ಲಿ ಹುಡುಕಬೇಕು?',
  uploadFootage: 'ವೀಡಿಯೊ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ',
  searchLibrary: 'ಅಸ್ತಿತ್ವದಲ್ಲಿರುವ ಗ್ರಂಥಾಲಯ ಹುಡುಕಿ',
  footage: 'ದೃಶ್ಯಾವಳಿ',
  fileHint: 'MP4, WebM, MOV, AVI ಅಥವಾ MKV.',
  dropHint: 'ಈಗέντು ವೀಡಿಯೊ ಇ Anthropic ರಿಸಿ ವा ಕ್ಲಿಕ್ ಮಾಡಿ ಬ್ರೌಸ್ ಮಾಡಲು',
  findTheMoment: 'ಅವಧಿಯನ್ನು ಹುಡುಕಿ',
  searching: 'ಹುಡುತ್ತಿದೆ…',
  nothingIndexed: 'ಇನ್ದಿಗೇ ಏನೂ ಇಂಡೆಕ್ಸ್ ಮಾಡಿಲ್ಲ',
  nothingIndexedBody: 'ಈ ಯಂತ್ರದಲ್ಲಿ ಇನ್ನೂ enige indexing ಲೈಬ್ರರಿ ಇಲ್ಲ. ಅಪ್‌ಲೋಡ್ ಆವರಿಸಿ ಅದು ಹುಡುಕಲು ಲಭ್ಯವಿರುತ್ತದೆ.',
  watchingFootage: 'ದೃಶ್ಯಾವಳಿ ನೋಡುತ್ತಿದೆ',
  moments: 'ಕ್ಷಣಗಳು',
  momentsEmptyPrompt: 'ಮೇಲ мереณ์ ಕೇಳಿ, ನಂತರ ಹುಡುಕಲು ಫूटೇಜ್ ಆಯ್ಕೆಮಾಡಿ.',
  noMatches: 'ಹೀಗೆ ಯಾವುದೇ ಕ್ಷಣವಿಲ್ಲ',
  noMatchesBody: 'ಈ ದೃಶ್ಯಾವಳಿಯಲ್ಲಿ ನಿಮ್ಮ ವಿವರಣೆಗೆ sembla ಏನೂ ಹೊಂದಿಲ್ಲ. ಬೇರೆ ರೀತಿಯಲ್ಲಿ ವಿವರಿಸಲು ಪ್ರಯತ್ನಿಸಿ.',
  resultsFor: 'ಫಲಿತಾಂಶಗಳು',
  searchedFor: 'ಹುಡುಕ okupaturik',
  viewMoments: 'ಕ್ಷಣಗಳನ್ನು ನೋಡಿ',
  newSearch: 'ಹೊಸ ಹುಡುಕಾಟ',
  startOver: 'ಮರುಪ್ರಾರಂಭಿಸಿ',
  navHowItWorks: 'ಇದು ಹೇಗೆ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ',
  navUpload: 'ಪ್ರಿ-ಪ್ರೊಸೆಸ್',
  navTests: 'ಪರೀಕ್ಷೆಗಳು',
  navDeveloper: 'ಡೆವಲಪರ್',
  matchSuffix: 'ಮATCH',
  errorApiKeyRequired: 'ಯಾವುದೇ API ಕೀ ಲಭ್ಯವಿಲ್ಲ. ಡೆವಲಪರ್ ಸೆಟ್ಟಿಂಗ್‌ಗಳಲ್ಲಿ ನಮೂದಿಸಿ ಅಥವಾ ಕೆಳಗೆ ನಿಮ್ಮ ಕೀ ಪೇಸ್ಟ್ ಮಾಡಿ।',
  errorUploadTooLarge: 'ಅಪ್‌ಲೋಡ್ {maxUploadMB} MB ಗಿಂತ ದೊಡ್ಡದಾಗಿದೆ. ಕನಿಷ್ಠ ಗಾತ್ರದ ಫೈಲ್ ಆಯ್ಕೆಮಾಡಿ।',
  errorVideoTooLong: 'ವೀಡಿಯೊ {maxVideoMinutes} ನಿಮಿಷಗಳಿಗಿಂತ ದೀರ್ಘವಾಗಿದೆ. ಚಿಕ್ಕ ವೀಡಿಯೊ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ।',
  errorRateLimited: 'ಹೆಚ್ಚು ವಿನಂತಿಗಳು. {retryAfter} ಸೆಕೆಂಡುಗಳ ನಂತರ ಪ್ರಯತ್ನಿಸಿ।',
  errorServerBusy: 'ಸರ್ವರ್ ಇತರ ವೀಡಿಯೊ ವಿನಂತಿಗಳാൽ ವೈವಿಧ್ಯಮ episódiosಎ valstambhada ಇದೆ. ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಪ್ರಯತ್ನಿಸಿ.',
  errorServerBudgetExhausted: 'ಸರ್ವರ್‌ನ ದೈನಿಕ ಬಜೆಟ್ ನಿಮಿತ್ತ exhaustion شده. ನಂತರ ಪ್ರಯತ್ನಿಸಿ.',
  errorLibraryIdRequired: 'ಲೈಬ್ರೆರಿ ಐಡೀ ಅಗತ್ಯವಿದೆ. ರಿಫ್ರೆಶ್ ಮಾಡಿ ಪುನಃ ಪ್ರಯತ್ನಿಸಿ.',
  errorLocalModelsUnavailable: 'ಸ್ಥಳೀಯ ಕ್ವೆರಿ ಮಾಡೆಲ್ ಸ್ಟ್ಯಾಕ್ ಈ ಪ್ಲಾಟ್‌ಫಾರ್ಮ್‌ನಲ್ಲಿ ಲಭ್ಯವಿಲ್ಲ.',
  errorUnknown: 'ಅನಿರೀಕ್ಷಿತ ದೋಷ expenseivable sure ನನಗೆ.',
  developerPageLink: 'ಡೆವಲಪರ್ ಪುಟಕ್ಕೆ ಹೋಗಿ',
}

const bn: Strings = {
  ...en,
  productName: 'অ্যাপারচার',
  nativeName: 'বাংলা',
}

const ta: Strings = {
  ...en,
  productName: 'அபரچார்',
  nativeName: 'தமிழ்',
}

const te: Strings = {
  ...en,
  productName: 'అపర్చార్',
  nativeName: 'తెలుగు',
}

const mr: Strings = {
  ...en,
  productName: 'அபர்சார்',
  nativeName: 'मराठी',
}

const gu: Strings = {
  ...en,
  productName: 'અપરચાર',
  nativeName: 'ગુજરાતી',
}

const ml: Strings = {
  ...en,
  productName: 'അപര്‍ച്ചാര്‍',
  nativeName: 'മലയാളം',
}

const pa: Strings = {
  ...en,
  productName: 'ਅਪਰਚਾਰ',
  nativeName: 'ਪੰਜਾਬੀ',
}

const ur: Strings = {
  ...en,
  productName: 'اپرچار',
  nativeName: 'اردو',
}

const sa: Strings = {
  ...en,
  productName: 'अपर्चारः',
  nativeName: 'संस्कृतम्',
}

const strings: Record<string, Strings> = {
  en,
  hi,
  kn,
  bn,
  ta,
  te,
  mr,
  gu,
  ml,
  pa,
  ur,
  sa,
}

export function stringsFor(language: string): Strings {
  return strings[language] || en
}


export const RTL_LANGUAGES = new Set(['ar', 'he', 'ur', 'fa'])

