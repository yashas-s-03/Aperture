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
  errorProviderAuthFailed: string
  errorProviderQuotaExceeded: string
  errorProviderUnavailable: string
  errorProviderError: string
  errorUnknown: string
  developerPageLink: string
  customModelsNote: string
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
  errorProviderAuthFailed:
    'The model provider rejected the API key. Check the key on the Developer page.',
  errorProviderQuotaExceeded:
    'The model provider quota or rate limit was reached. Wait a moment and try again, or check your provider plan.',
  errorProviderUnavailable:
    'The model provider could not be reached. Try again in a moment.',
  errorProviderError:
    'The model provider returned an unexpected response. Try again.',
  errorUnknown: 'An unexpected error occurred. Please try again.',
  developerPageLink: 'Go to Developer page',
  customModelsNote: 'Saved locally, not used by search yet.',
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
  errorProviderAuthFailed: 'मॉडल प्रदाता ने API कुंजी अस्वीकार कर दी। डेवलपर पृष्ठ पर कुंजी जाँचें।',
  errorProviderQuotaExceeded: 'मॉडल प्रदाता की कोटा या दर सीमा पूरी हो गई। थोड़ी देर बाद पुनः प्रयास करें या अपनी योजना जाँचें।',
  errorProviderUnavailable: 'मॉडल प्रदाता तक नहीं पहुँचा जा सका। थोड़ी देर बाद पुनः प्रयास करें।',
  errorProviderError: 'मॉडल प्रदाता ने अप्रत्याशित प्रतिक्रिया दी। पुनः प्रयास करें।',
  errorUnknown: 'अप्रत्याशित त्रुटि हुई। पुनः प्रयास करें।',
  developerPageLink: 'डेवलपर पृष्ठ पर जाएँ',
  searchFailed: 'खोज पूरी नहीं हो सकी।',
  stageUploading: 'फुटेज अपलोड हो रहा है',
  stageDecoding: 'डिकोडिंग और अवधि जाँच',
  stageUnderstanding: 'अनुरोध समझा जा रहा है',
  stageScanning: 'दृश्य, ध्वनि और वाणी स्कैन की जा रही है',
  stageMatching: 'अनुरोध से मिलान किया जा रहा है',
  stageLocalising: 'सटीक पलों की पहचान की जा रही है',
  stageClipping: 'चलाने योग्य क्लिप काटी जा रही हैं',
  onboardWelcomeTitle: 'अपने फुटेज से कुछ भी पूछें',
  onboardWelcomeBody:
    'आप जो खोज रहे हैं उसका वर्णन करके वीडियो खोजें, अपनी भाषा में, टाइप करके, बोलकर या संदर्भ चित्र दिखाकर। कुछ त्वरित विकल्प और आप तैयार हैं। किसी खाते की आवश्यकता नहीं।',
  onboardLanguageTitle: 'अपनी भाषा चुनें',
  onboardLanguageBody: 'पूरा इंटरफ़ेस और उत्तरों की भाषा बदलता है।',
  onboardProfileTitle: 'मॉडल कहाँ चलें?',
  onboardProfileBody: 'यह सदिश अनुबंध तय करता है, इसलिए इसे शुरू में ही सही करना बेहतर है।',
  onboardApiHint: 'होस्टेड। शुरू करने में सबसे तेज़, एक कुंजी चाहिए।',
  onboardLocalHint: 'आपकी मशीन पर। कोई कुंजी नहीं, डाउनलोड चाहिए।',
  onboardModelTitle: 'अपने मॉडल चुनें',
  onboardModelBody: 'एक मॉडल पल ढूँढता है, दूसरा सूचकांक बनाता है। दोनों बाद में बदले जा सकते हैं।',
  onboardKeyTitle: 'एक API कुंजी जोड़ें',
  onboardKeyBody: 'वैकल्पिक। सर्वर पर कॉन्फ़िगर की गई कुंजी उपयोग करने के लिए खाली छोड़ें।',
  onboardKeyPlaceholder: 'कुंजी पेस्ट करें, या छोड़ दें',
  onboardKeyNote:
    'केवल इस टैब के लिए sessionStorage में रखी जाती है, बंद करने पर मिट जाती है, और कभी डिस्क पर नहीं लिखी जाती।',
  onboardSkip: 'सेटअप छोड़ें',
  onboardNext: 'जारी रखें',
  onboardFinish: 'खोज शुरू करें',
  rerunSetup: 'सेटअप फिर चलाएँ',
  customModelsNote: 'स्थानीय रूप से सहेजा गया, अभी खोज में उपयोग नहीं होता।',
}
const kn: Strings = {
  ...en,
  productName: 'ಅಪರಚಾರ',
  navQuery: 'ಅನುಸಂಧಾನ',
  nativeName: 'ಕನ್ನಡ',
  heroTitle: 'ನಿಮ್ಮ ದೃಶ್ಯಾವಳಿಯನ್ನು ಕೇಳಿ',
  heroEmphasis: 'ಏನಾದರೂ',
  heroSubtitle:
    'ವೀಡಿಯೊ ಸಂಗ್ರಹದಲ್ಲಿ ಸಹಜ ಭಾಷೆಯ ಹುಡುಕಾಟ, ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಕೇಳಿ ಮತ್ತು ನಿಖರವಾದ ಕ್ಷಣವನ್ನು ಪಡೆಯಿರಿ.',
  placeholder: 'ರಾತ್ರಿ ಕೆಂಪು ಬಾಗಿಲು ತೆರೆಯುತ್ತಿರುವ ವ್ಯಕ್ತಿ',
  searchAria: 'ನಿಮ್ಮ ದೃಶ್ಯಾವಳಿಯಲ್ಲಿ ಹುಡುಕಿ',
  runSearch: 'ಹುಡುಕಿ',
  askByVoice: 'ಧ್ವನಿಯ ಮೂಲಕ ಕೇಳಿ',
  stopRecording: 'ರೆಕಾರ್ಡಿಂಗ್ ನಿಲ್ಲಿಸಿ',
  discardRecording: 'ರೆಕಾರ್ಡಿಂಗ್ ಅಳಿಸಿ',
  lookingFor: 'ಹುಡುಕುತ್ತಿರುವುದು',
  spokenRequest: 'ಮಾತನಾಡಿದ ವಿನಂತಿ',
  change: 'ಬದಲಾಯಿಸಿ',
  whereToLook: 'ನಾನು ಎಲ್ಲಿ ಹುಡುಕಬೇಕು?',
  uploadFootage: 'ದೃಶ್ಯಾವಳಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ',
  searchLibrary: 'ಅಸ್ತಿತ್ವದಲ್ಲಿರುವ ಗ್ರಂಥಾಲಯವನ್ನು ಹುಡುಕಿ',
  footage: 'ದೃಶ್ಯಾವಳಿ',
  fileHint: 'MP4, WebM, MOV, AVI ಅಥವಾ MKV.',
  dropHint: 'ಇಲ್ಲಿ ವೀಡಿಯೊ ಬಿಡಿ, ಅಥವಾ ಬ್ರೌಸ್ ಮಾಡಲು ಕ್ಲಿಕ್ ಮಾಡಿ',
  findTheMoment: 'ಕ್ಷಣವನ್ನು ಹುಡುಕಿ',
  searching: 'ಹುಡುಕುತ್ತಿದೆ…',
  nothingIndexed: 'ಇನ್ನೂ ಏನೂ ಸೂಚಿಸಲಾಗಿಲ್ಲ',
  nothingIndexedBody:
    'ಈ ಯಂತ್ರದಲ್ಲಿ ಇನ್ನೂ ಸೂಚಿಸಿದ ಗ್ರಂಥಾಲಯವಿಲ್ಲ. ಬದಲಾಗಿ ದೃಶ್ಯಾವಳಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ, ಅದನ್ನು ನೇರವಾಗಿ ಹುಡುಕಲಾಗುತ್ತದೆ.',
  watchingFootage: 'ದೃಶ್ಯಾವಳಿಯನ್ನು ನೋಡುತ್ತಿದೆ',
  moments: 'ಕ್ಷಣಗಳು',
  momentsEmptyPrompt: 'ಮೇಲೆ ಪ್ರಶ್ನೆ ಕೇಳಿ, ನಂತರ ಹುಡುಕಲು ದೃಶ್ಯಾವಳಿ ಆಯ್ಕೆಮಾಡಿ.',
  noMatches: 'ಹೊಂದುವ ಕ್ಷಣಗಳಿಲ್ಲ',
  noMatchesBody: 'ಈ ದೃಶ್ಯಾವಳಿಯಲ್ಲಿ ಆ ವಿವರಣೆಗೆ ಏನೂ ಹೊಂದಿಲ್ಲ. ಬೇರೆ ರೀತಿಯಲ್ಲಿ ವಿವರಿಸಿ ಪ್ರಯತ್ನಿಸಿ.',
  resultsFor: 'ಇದರ ಫಲಿತಾಂಶಗಳು',
  searchedFor: 'ಹುಡುಕಿದ್ದು',
  viewMoments: 'ಕ್ಷಣಗಳನ್ನು ನೋಡಿ',
  newSearch: 'ಹೊಸ ಹುಡುಕಾಟ',
  startOver: 'ಮತ್ತೆ ಪ್ರಾರಂಭಿಸಿ',
  navHowItWorks: 'ಇದು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ',
  navUpload: 'ಪೂರ್ವಸಂಸ್ಕರಣೆ',
  navDesign: 'ವಿನ್ಯಾಸ',
  navTests: 'ಪರೀಕ್ಷೆಗಳು',
  navDeveloper: 'ಡೆವಲಪರ್',
  matchSuffix: 'ಹೊಂದಿಕೆ',
  searchFailed: 'ಹುಡುಕಾಟ ಪೂರ್ಣಗೊಳಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.',
  stageUploading: 'ದೃಶ್ಯಾವಳಿ ಅಪ್‌ಲೋಡ್ ಆಗುತ್ತಿದೆ',
  stageDecoding: 'ಡಿಕೋಡಿಂಗ್ ಮತ್ತು ಅವಧಿ ಪರಿಶೀಲನೆ',
  stageUnderstanding: 'ವಿನಂತಿಯನ್ನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳುತ್ತಿದೆ',
  stageScanning: 'ದೃಶ್ಯ, ಧ್ವನಿ ಮತ್ತು ಮಾತನ್ನು ಸ್ಕ್ಯಾನ್ ಮಾಡುತ್ತಿದೆ',
  stageMatching: 'ವಿನಂತಿಯೊಂದಿಗೆ ಹೊಂದಿಸುತ್ತಿದೆ',
  stageLocalising: 'ನಿಖರ ಕ್ಷಣಗಳನ್ನು ಗುರುತಿಸುತ್ತಿದೆ',
  stageClipping: 'ಪ್ಲೇ ಮಾಡಬಹುದಾದ ಕ್ಲಿಪ್‌ಗಳನ್ನು ಕತ್ತರಿಸುತ್ತಿದೆ',
  buildIndexTitle: 'ನಿರ್ಮಿಸಿ',
  buildIndexEmphasis: 'ಸೂಚಿಕೆ',
  buildIndexSubtitle:
    'ದೀರ್ಘ ದೃಶ್ಯಾವಳಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಮತ್ತು ಅದು ಸಮಯ-ಜೋಡಿತ, ಹುಡುಕಬಹುದಾದ ವಿಂಡೋಗಳಾಗಿ ಬದಲಾಗುವುದನ್ನು ನೋಡಿ. ಡೆವಲಪರ್ ಸೆಟ್ಟಿಂಗ್‌ಗಳಲ್ಲಿ ಆಯ್ಕೆ ಮಾಡಿದ ಸೂಚಿಕೆ ಮಾದರಿಯನ್ನು ಬಳಸುತ್ತದೆ.',
  uploadLongForm: 'ದೀರ್ಘ ವೀಡಿಯೊ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ',
  connectSource: 'ಮೂಲವನ್ನು ಸಂಪರ್ಕಿಸಿ',
  connectSourceHint: 'ಅಪ್‌ಲೋಡ್ ಮಾಡುವ ಬದಲು ನಿಮ್ಮ ಬಳಿ ಇರುವ ದೃಶ್ಯಾವಳಿಗೆ ಸೂಚಿಕೆಯನ್ನು ತೋರಿಸಿ.',
  notBuilt: 'ನಿರ್ಮಿಸಲಾಗಿಲ್ಲ',
  startIndexing: 'ಸೂಚಿಕೆ ಪ್ರಾರಂಭಿಸಿ',
  indexingNow: 'ಸೂಚಿಕೆ ಆಗುತ್ತಿದೆ…',
  windowsIndexed: 'ವಿಂಡೋಗಳು ಸೂಚಿಸಲಾಗಿವೆ',
  driveHint: '“ಲಿಂಕ್ ಇರುವ ಯಾರಿಗಾದರೂ” ಎಂದು ಹಂಚಿಕೊಂಡ ಫೋಲ್ಡರ್ ಲಿಂಕ್ ಅನ್ನು ಅಂಟಿಸಿ.',
  driveWarning:
    'ನೀವು ನಿರ್ವಹಿಸುವ Google Cloud ಪ್ರಾಜೆಕ್ಟ್ ಅಗತ್ಯ, ಅದರಲ್ಲಿ Drive API ಸಕ್ರಿಯವಾಗಿರಬೇಕು. AI Studio ಕೀ ಕೆಲಸ ಮಾಡುವುದಿಲ್ಲ: ಅದು ನೀವು API ಸಕ್ರಿಯಗೊಳಿಸಲಾಗದ Google-ನಿರ್ವಹಿತ ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ಸೇರಿದೆ.',
  videosFound: 'ವೀಡಿಯೊಗಳು ಸಿಕ್ಕಿವೆ',
  transcriptLabel: 'ಪ್ರತಿಲಿಪಿ',
  objectsLabel: 'ವಸ್ತುಗಳು',
  actionsLabel: 'ಕ್ರಿಯೆಗಳು',
  audioEventsLabel: 'ಧ್ವನಿ ಘಟನೆಗಳು',
  vectorsLabel: 'ವೆಕ್ಟರ್‌ಗಳು',
  placeholderVectors: 'ಪ್ಲೇಸ್‌ಹೋಲ್ಡರ್ ವೆಕ್ಟರ್‌ಗಳು: ವಿಂಡೋ ಪಠ್ಯದ ಹ್ಯಾಶ್‌ಗಳು, ಕಲಿತ ಎಂಬೆಡ್ಡಿಂಗ್‌ಗಳಲ್ಲ.',
  connectDatabase: 'ಡೇಟಾಬೇಸ್ ಸಂಪರ್ಕಿಸಿ',
  howTitle: 'ಇದು ಹೇಗೆ',
  howEmphasis: 'ಕೆಲಸ ಮಾಡುತ್ತದೆ',
  howSubtitle: 'ಅಪ್‌ಲೋಡ್‌ನಿಂದ ಪ್ಲೇ ಮಾಡಬಹುದಾದ ಉತ್ತರದವರೆಗೆ ವೀಡಿಯೊ ಕ್ರಮಿಸುವ ಮಾರ್ಗ.',
  testsTitle: 'ಅಂಚಿನ ಸಂದರ್ಭಗಳು',
  testsSubtitle:
    'ಸುಲಭ ದೃಶ್ಯಾವಳಿಯಲ್ಲಿ ಕೆಲಸ ತೋರಿಸುವ ಬದಲು ವಾಸ್ತುಶಿಲ್ಪದ ಒಂದು ನಿರ್ದಿಷ್ಟ ಊಹೆಯನ್ನು ಪರೀಕ್ಷಿಸಲು ಆಯ್ಕೆ ಮಾಡಿದ ಇನ್‌ಪುಟ್‌ಗಳು.',
  placeholderBanner:
    'ಈ ಪುಟದ ಮೆಟ್ರಿಕ್‌ಗಳು ನಿಜವಾದ ರನ್‌ಗಳಿಗಾಗಿ ಕಾಯುತ್ತಿರುವ ಪ್ಲೇಸ್‌ಹೋಲ್ಡರ್‌ಗಳು, ಅಳೆದ ಫಲಿತಾಂಶಗಳಲ್ಲ.',
  placeholderBannerBody:
    'ಪ್ರತಿ ಕಾರ್ಡ್ ಪ್ಲೇಸ್‌ಹೋಲ್ಡರ್ ಎಂದು ಗುರುತಿಸಲಾಗಿದೆ ಮತ್ತು “ಪ್ರಯತ್ನಿಸಿ” ಟೈಮರ್‌ನಲ್ಲಿ ಸ್ಕ್ರಿಪ್ಟ್ ಮಾಡಿದ ವಾಕ್‌ಥ್ರೂ ಅನ್ನು ಮತ್ತೆ ಪ್ಲೇ ಮಾಡುತ್ತದೆ.',
  challengeLabel: 'ಸವಾಲು',
  handledLabel: 'ವಾಸ್ತುಶಿಲ್ಪ ಇದನ್ನು ಹೇಗೆ ನಿಭಾಯಿಸುತ್ತದೆ',
  queryLabel: 'ಹುಡುಕಾಟ',
  tryItOut: 'ಪ್ರಯತ್ನಿಸಿ',
  runningLabel: 'ನಡೆಯುತ್ತಿದೆ…',
  walkthroughDone: 'ಸ್ಕ್ರಿಪ್ಟ್ ಮಾಡಿದ ಮರುಪ್ಲೇ, ನೇರ ರನ್ ಅಲ್ಲ.',
  developerTitle: 'ಡೆವಲಪರ್',
  developerSubtitle: 'ಈ ಬ್ರೌಸರ್‌ಗಾಗಿ ರನ್‌ಟೈಮ್ ಸಂರಚನೆ. ಮುಂದಿನ ರನ್‌ಗೆ ಅನ್ವಯಿಸುತ್ತದೆ.',
  deploymentProfile: 'ನಿಯೋಜನೆ ಪ್ರೊಫೈಲ್',
  deploymentProfileHint:
    'ಮಾದರಿಗಳು ಎಲ್ಲಿ ಚಲಿಸುತ್ತವೆ. ಇದು ವೆಕ್ಟರ್ ಒಪ್ಪಂದವನ್ನು ನಿರ್ಧರಿಸುತ್ತದೆ, ಆದ್ದರಿಂದ ಒಂದು ಪ್ರೊಫೈಲ್‌ನಲ್ಲಿ ನಿರ್ಮಿಸಿದ ಸೂಚಿಕೆಯನ್ನು ಇನ್ನೊಂದರಲ್ಲಿ ಹುಡುಕಲಾಗುವುದಿಲ್ಲ.',
  vectorStore: 'ವೆಕ್ಟರ್ ಸಂಗ್ರಹ',
  vectorStoreHint:
    'ಸೂಚಿಸಿದ ವಿಂಡೋಗಳನ್ನು ಎಲ್ಲಿ ಬರೆಯಲಾಗುತ್ತದೆ. ಏಕ-ಕರೆ ಹುಡುಕಾಟ ಮಾರ್ಗ ಯಾವುದನ್ನೂ ಬಳಸುವುದಿಲ್ಲ; ಅದು ಸ್ಥಿತಿಯನ್ನು ಇಟ್ಟುಕೊಳ್ಳುವುದಿಲ್ಲ.',
  queryModelLabel: 'ಹುಡುಕಾಟ ಮಾದರಿ',
  queryModelHint: 'ಹುಡುಕಾಟ ನಡೆದಾಗ ಹೊಂದುವ ಭಾಗಗಳನ್ನು ಕಂಡುಹಿಡಿಯುತ್ತದೆ.',
  indexModelLabel: 'ಸೂಚಿಕೆ ಮಾದರಿ',
  indexModelHint: 'ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ದೃಶ್ಯಾವಳಿಯನ್ನು ವಿಂಡೋಗಳಾಗಿ ವಿಭಜಿಸಿ ಪ್ರತಿಯೊಂದನ್ನು ವಿವರಿಸುತ್ತದೆ.',
  apiKeysLabel: 'API ಕೀಗಳು',
  apiKeysHint:
    'ವಿನಂತಿಯೊಂದಿಗೆ ಕಳುಹಿಸಲಾಗುತ್ತದೆ ಮತ್ತು sessionStorage ನಲ್ಲಿ ಮಾತ್ರ ಇಡಲಾಗುತ್ತದೆ, ಆದ್ದರಿಂದ ಈ ಟ್ಯಾಬ್ ಮುಚ್ಚಿದಾಗ ಅಳಿಸಲ್ಪಡುತ್ತದೆ. ಎಂದಿಗೂ ಡಿಸ್ಕ್‌ಗೆ ಬರೆಯಲಾಗುವುದಿಲ್ಲ.',
  activeLabel: 'ಸಕ್ರಿಯ',
  stageModels: 'ಹಂತದ ಮಾದರಿಗಳು',
  namedVectors: 'ಹೆಸರಿಸಿದ ವೆಕ್ಟರ್‌ಗಳು',
  onboardWelcomeTitle: 'ನಿಮ್ಮ ದೃಶ್ಯಾವಳಿಯನ್ನು ಏನಾದರೂ ಕೇಳಿ',
  onboardWelcomeBody:
    'ನೀವು ಹುಡುಕುತ್ತಿರುವುದನ್ನು ವಿವರಿಸಿ ವೀಡಿಯೊ ಹುಡುಕಿ, ನಿಮ್ಮ ಸ್ವಂತ ಭಾಷೆಯಲ್ಲಿ, ಟೈಪ್ ಮಾಡಿ, ಮಾತನಾಡಿ ಅಥವಾ ಉಲ್ಲೇಖ ಚಿತ್ರ ತೋರಿಸಿ. ಕೆಲವು ತ್ವರಿತ ಆಯ್ಕೆಗಳು ಮತ್ತು ನೀವು ಸಿದ್ಧ. ಖಾತೆ ಅಗತ್ಯವಿಲ್ಲ.',
  onboardLanguageTitle: 'ನಿಮ್ಮ ಭಾಷೆ ಆಯ್ಕೆಮಾಡಿ',
  onboardLanguageBody: 'ಇಡೀ ಇಂಟರ್‌ಫೇಸ್ ಮತ್ತು ಉತ್ತರಗಳು ಬರುವ ಭಾಷೆಯನ್ನು ಬದಲಾಯಿಸುತ್ತದೆ.',
  onboardProfileTitle: 'ಮಾದರಿಗಳು ಎಲ್ಲಿ ಚಲಿಸಬೇಕು?',
  onboardProfileBody: 'ಇದು ವೆಕ್ಟರ್ ಒಪ್ಪಂದವನ್ನು ನಿರ್ಧರಿಸುತ್ತದೆ, ಆದ್ದರಿಂದ ಮೊದಲೇ ಸರಿಪಡಿಸುವುದು ಒಳ್ಳೆಯದು.',
  onboardApiHint: 'ಹೋಸ್ಟ್ ಮಾಡಲಾಗಿದೆ. ಪ್ರಾರಂಭಿಸಲು ವೇಗವಾದದ್ದು, ಕೀ ಅಗತ್ಯ.',
  onboardLocalHint: 'ನಿಮ್ಮ ಯಂತ್ರದಲ್ಲಿ. ಕೀ ಇಲ್ಲ, ಡೌನ್‌ಲೋಡ್‌ಗಳು ಅಗತ್ಯ.',
  onboardModelTitle: 'ನಿಮ್ಮ ಮಾದರಿಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ',
  onboardModelBody: 'ಒಂದು ಮಾದರಿ ಕ್ಷಣಗಳನ್ನು ಕಂಡುಹಿಡಿಯುತ್ತದೆ, ಇನ್ನೊಂದು ಸೂಚಿಕೆಯನ್ನು ನಿರ್ಮಿಸುತ್ತದೆ. ಎರಡನ್ನೂ ನಂತರ ಬದಲಾಯಿಸಬಹುದು.',
  onboardKeyTitle: 'API ಕೀ ಸೇರಿಸಿ',
  onboardKeyBody: 'ಐಚ್ಛಿಕ. ಸರ್ವರ್‌ನಲ್ಲಿ ಸಂರಚಿಸಿದ ಕೀ ಬಳಸಲು ಖಾಲಿ ಬಿಡಿ.',
  onboardKeyPlaceholder: 'ಕೀ ಅಂಟಿಸಿ, ಅಥವಾ ಬಿಟ್ಟುಬಿಡಿ',
  onboardKeyNote:
    'ಈ ಟ್ಯಾಬ್‌ಗೆ ಮಾತ್ರ sessionStorage ನಲ್ಲಿ ಇಡಲಾಗುತ್ತದೆ, ಮುಚ್ಚಿದಾಗ ಅಳಿಸಲ್ಪಡುತ್ತದೆ, ಮತ್ತು ಎಂದಿಗೂ ಡಿಸ್ಕ್‌ಗೆ ಬರೆಯಲಾಗುವುದಿಲ್ಲ.',
  onboardSkip: 'ಸೆಟಪ್ ಬಿಟ್ಟುಬಿಡಿ',
  onboardNext: 'ಮುಂದುವರಿಸಿ',
  onboardFinish: 'ಹುಡುಕಾಟ ಪ್ರಾರಂಭಿಸಿ',
  rerunSetup: 'ಸೆಟಪ್ ಮತ್ತೆ ಚಲಾಯಿಸಿ',
  errorApiKeyRequired: 'API ಕೀ ಲಭ್ಯವಿಲ್ಲ. ಡೆವಲಪರ್ ಸೆಟ್ಟಿಂಗ್‌ಗಳಲ್ಲಿ ನಮೂದಿಸಿ ಅಥವಾ ಕೆಳಗೆ ನಿಮ್ಮ ಕೀ ಅಂಟಿಸಿ.',
  errorUploadTooLarge: 'ಅಪ್‌ಲೋಡ್ {maxUploadMB} MB ಮಿತಿಗಿಂತ ದೊಡ್ಡದಾಗಿದೆ. ಚಿಕ್ಕ ಫೈಲ್ ಆಯ್ಕೆಮಾಡಿ.',
  errorVideoTooLong: 'ವೀಡಿಯೊ {maxVideoMinutes} ನಿಮಿಷಗಳ ಮಿತಿಗಿಂತ ಉದ್ದವಾಗಿದೆ. ಚಿಕ್ಕ ವೀಡಿಯೊ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.',
  errorRateLimited: 'ಹಲವು ವಿನಂತಿಗಳು. {retryAfter} ಸೆಕೆಂಡುಗಳ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.',
  errorServerBusy: 'ಸರ್ವರ್ ಇತರ ವೀಡಿಯೊ ವಿನಂತಿಗಳಲ್ಲಿ ಬ್ಯುಸಿಯಾಗಿದೆ. ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಪ್ರಯತ್ನಿಸಿ.',
  errorServerBudgetExhausted: 'ಸರ್ವರ್‌ನ ದೈನಂದಿನ ಬಜೆಟ್ ಮುಗಿದಿದೆ. ನಂತರ ಪ್ರಯತ್ನಿಸಿ.',
  errorLibraryIdRequired: 'ಗ್ರಂಥಾಲಯ ಐಡಿ ಅಗತ್ಯ. ರಿಫ್ರೆಶ್ ಮಾಡಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.',
  errorLocalModelsUnavailable: 'ಸ್ಥಳೀಯ ಹುಡುಕಾಟ ಮಾದರಿ ಸ್ಟ್ಯಾಕ್ ಈ ನಿಯೋಜನೆಯಲ್ಲಿ ಲಭ್ಯವಿಲ್ಲ.',
  errorProviderAuthFailed: 'ಮಾಡೆಲ್ ಪೂರೈಕೆದಾರರು API ಕೀಯನ್ನು ತಿರಸ್ಕರಿಸಿದರು. ಡೆವಲಪರ್ ಪುಟದಲ್ಲಿ ಕೀಯನ್ನು ಪರಿಶೀಲಿಸಿ.',
  errorProviderQuotaExceeded:
    'ಮಾಡೆಲ್ ಪೂರೈಕೆದಾರರ ಕೋಟಾ ಅಥವಾ ದರ ಮಿತಿ ತಲುಪಿತು. ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ ಅಥವಾ ನಿಮ್ಮ ಯೋಜನೆಯನ್ನು ಪರಿಶೀಲಿಸಿ.',
  errorProviderUnavailable: 'ಮಾಡೆಲ್ ಪೂರೈಕೆದಾರರನ್ನು ತಲುಪಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.',
  errorProviderError: 'ಮಾಡೆಲ್ ಪೂರೈಕೆದಾರರು ಅನಿರೀಕ್ಷಿತ ಪ್ರತಿಕ್ರಿಯೆ ನೀಡಿದರು. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.',
  errorUnknown: 'ಅನಿರೀಕ್ಷಿತ ದೋಷ ಸಂಭವಿಸಿತು. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.',
  developerPageLink: 'ಡೆವಲಪರ್ ಪುಟಕ್ಕೆ ಹೋಗಿ',
  customModelsNote: 'ಸ್ಥಳೀಯವಾಗಿ ಉಳಿಸಲಾಗಿದೆ, ಇನ್ನೂ ಹುಡುಕಾಟದಲ್ಲಿ ಬಳಸಲಾಗಿಲ್ಲ.',
}

const bn: Strings = {
  productName: 'অ্যাপারচার',
  navQuery: 'অনুসন্ধান',
  nativeName: 'বাংলা',
  heroTitle: 'আপনার ফুটেজকে জিজ্ঞাসা করুন',
  heroEmphasis: 'যেকোনো কিছু',
  heroSubtitle:
    'ভিডিও সংরক্ষণাগারে স্বাভাবিক ভাষায় অনুসন্ধান করুন, নিজের ভাষায় জিজ্ঞাসা করুন এবং সঠিক মুহূর্তটি খুঁজে নিন।',
  placeholder: 'রাতে লাল দরজা খুলছে এমন একজন ব্যক্তি',
  searchAria: 'আপনার ফুটেজ অনুসন্ধান করুন',
  runSearch: 'অনুসন্ধান চালান',
  askByVoice: 'কণ্ঠে জিজ্ঞাসা করুন',
  stopRecording: 'রেকর্ডিং বন্ধ করুন',
  discardRecording: 'রেকর্ডিং বাতিল করুন',
  lookingFor: 'খুঁজছেন',
  spokenRequest: 'কথ্য অনুরোধ',
  change: 'পরিবর্তন',
  whereToLook: 'আমি কোথায় খুঁজব?',
  uploadFootage: 'ফুটেজ আপলোড করুন',
  searchLibrary: 'বিদ্যমান লাইব্রেরি অনুসন্ধান করুন',
  footage: 'ফুটেজ',
  fileHint: 'MP4, WebM, MOV, AVI বা MKV।',
  dropHint: 'এখানে একটি ভিডিও ছাড়ুন, বা ব্রাউজ করতে ক্লিক করুন',
  findTheMoment: 'মুহূর্তটি খুঁজুন',
  searching: 'অনুসন্ধান চলছে…',
  nothingIndexed: 'এখনও কিছু সূচিবদ্ধ হয়নি',
  nothingIndexedBody:
    'এই মেশিনে এখন কোনো সূচিবদ্ধ লাইব্রেরি নেই। পরিবর্তে ফুটেজ আপলোড করুন এবং এটি সরাসরি অনুসন্ধান করা হবে।',
  watchingFootage: 'ফুটেজ দেখা হচ্ছে',
  moments: 'মুহূর্ত',
  momentsEmptyPrompt: 'উপরে একটি প্রশ্ন করুন, তারপর অনুসন্ধানের জন্য ফুটেজ বেছে নিন।',
  noMatches: 'কোনো মিলিত মুহূর্ত নেই',
  noMatchesBody: 'এই ফুটেজে সেই বর্ণনার সাথে কিছু মেলেনি। ভিন্নভাবে বর্ণনা করে চেষ্টা করুন।',
  resultsFor: 'এর ফলাফল',
  searchedFor: 'অনুসন্ধান করা হয়েছে',
  viewMoments: 'মুহূর্ত দেখুন',
  newSearch: 'নতুন অনুসন্ধান',
  startOver: 'আবার শুরু করুন',
  navHowItWorks: 'এটি কীভাবে কাজ করে',
  navUpload: 'প্রিপ্রসেস',
  navDesign: 'ডিজাইন',
  navTests: 'পরীক্ষা',
  navDeveloper: 'ডেভেলপার',
  matchSuffix: 'মিল',
  searchFailed: 'অনুসন্ধান সম্পূর্ণ করা যায়নি।',
  stageUploading: 'ফুটেজ আপলোড হচ্ছে',
  stageDecoding: 'ডিকোডিং এবং সময়কাল যাচাই',
  stageUnderstanding: 'অনুরোধ বোঝা হচ্ছে',
  stageScanning: 'দৃশ্য, অডিও এবং বক্তব্য স্ক্যান করা হচ্ছে',
  stageMatching: 'অনুরোধের সাথে মিলানো হচ্ছে',
  stageLocalising: 'সঠিক মুহূর্ত চিহ্নিত করা হচ্ছে',
  stageClipping: 'চালনাযোগ্য ক্লিপ কাটা হচ্ছে',
  buildIndexTitle: 'তৈরি করুন',
  buildIndexEmphasis: 'সূচি',
  buildIndexSubtitle:
    'দীর্ঘ ফুটেজ আপলোড করুন এবং এটি সময়-সারিবদ্ধ, অনুসন্ধানযোগ্য উইন্ডোতে পরিণত হতে দেখুন। ডেভেলপার সেটিংসে নির্বাচিত সূচিবদ্ধকরণ মডেল ব্যবহার করে।',
  uploadLongForm: 'দীর্ঘ ভিডিও আপলোড করুন',
  connectSource: 'একটি উৎস সংযুক্ত করুন',
  connectSourceHint: 'আপলোড করার পরিবর্তে আপনার বিদ্যমান ফুটেজে সূচি নির্দেশ করুন।',
  notBuilt: 'তৈরি হয়নি',
  startIndexing: 'সূচিবদ্ধকরণ শুরু করুন',
  indexingNow: 'সূচিবদ্ধ হচ্ছে…',
  windowsIndexed: 'উইন্ডো সূচিবদ্ধ হয়েছে',
  driveHint: '“লিঙ্ক থাকা যে কেউ” হিসেবে শেয়ার করা একটি ফোল্ডার লিঙ্ক পেস্ট করুন।',
  driveWarning:
    'আপনার পরিচালিত একটি Google Cloud প্রকল্প প্রয়োজন, যেখানে Drive API সক্রিয়। AI Studio-এর একটি কী কাজ করবে না: এটি Google-পরিচালিত প্রকল্পের, যেখানে আপনি API সক্রিয় করতে পারবেন না।',
  videosFound: 'ভিডিও পাওয়া গেছে',
  transcriptLabel: 'প্রতিলিপি',
  objectsLabel: 'বস্তু',
  actionsLabel: 'কর্ম',
  audioEventsLabel: 'অডিও ইভেন্ট',
  vectorsLabel: 'ভেক্টর',
  placeholderVectors: 'প্লেসহোল্ডার ভেক্টর: উইন্ডো টেক্সটের হ্যাশ, শেখা এমবেডিং নয়।',
  connectDatabase: 'একটি ডেটাবেস সংযুক্ত করুন',
  howTitle: 'এটি কীভাবে',
  howEmphasis: 'কাজ করে',
  howSubtitle: 'আপলোড থেকে চালনাযোগ্য উত্তরে একটি ভিডিওর পথ।',
  testsTitle: 'প্রান্তিক কেস',
  testsSubtitle:
    'সহজ ফুটেজে কাজ দেখানোর বদলে আর্কিটেকচারের একটি নির্দিষ্ট অনুমান পরীক্ষা করার জন্য বেছে নেওয়া ইনপুট।',
  placeholderBanner: 'এই পৃষ্ঠার মেট্রিক্স প্রকৃত রানের অপেক্ষায় প্লেসহোল্ডার, পরিমাপ করা ফলাফল নয়।',
  placeholderBannerBody:
    'প্রতিটি কার্ড প্লেসহোল্ডার হিসেবে চিহ্নিত এবং “চেষ্টা করুন” একটি টাইমারে স্ক্রিপ্টেড ওয়াকথ্রু পুনরায় চালায়।',
  challengeLabel: 'চ্যালেঞ্জ',
  handledLabel: 'আর্কিটেকচার এটি কীভাবে সামলায়',
  queryLabel: 'অনুসন্ধান',
  tryItOut: 'চেষ্টা করুন',
  runningLabel: 'চলছে…',
  walkthroughDone: 'স্ক্রিপ্টেড পুনরাবৃত্তি, সরাসরি রান নয়।',
  developerTitle: 'ডেভেলপার',
  developerSubtitle: 'এই ব্রাউজারের জন্য রানটাইম কনফিগারেশন। পরবর্তী রানে প্রয়োগ হবে।',
  deploymentProfile: 'ডিপ্লয়মেন্ট প্রোফাইল',
  deploymentProfileHint:
    'মডেল কোথায় চলে। এটি ভেক্টর চুক্তি নির্ধারণ করে, তাই এক প্রোফাইলে তৈরি সূচি অন্য প্রোফাইলে অনুসন্ধান করা যায় না।',
  vectorStore: 'ভেক্টর স্টোর',
  vectorStoreHint:
    'সূচিবদ্ধ উইন্ডো কোথায় লেখা হয়। একক-কল অনুসন্ধান পথ কোনোটিই ব্যবহার করে না; এটি কোনো অবস্থা রাখে না।',
  queryModelLabel: 'অনুসন্ধান মডেল',
  queryModelHint: 'অনুসন্ধান চললে মিলিত অংশ খুঁজে বের করে।',
  indexModelLabel: 'সূচিবদ্ধকরণ মডেল',
  indexModelHint: 'আপলোড করা ফুটেজকে উইন্ডোতে ভাগ করে প্রতিটির বর্ণনা দেয়।',
  apiKeysLabel: 'API কী',
  apiKeysHint:
    'অনুরোধের সাথে পাঠানো হয় এবং শুধু sessionStorage-এ রাখা হয়, তাই এই ট্যাব বন্ধ হলে মুছে যায়। কখনও ডিস্কে লেখা হয় না।',
  activeLabel: 'সক্রিয়',
  stageModels: 'স্টেজ মডেল',
  namedVectors: 'নামযুক্ত ভেক্টর',
  onboardWelcomeTitle: 'আপনার ফুটেজকে যেকোনো কিছু জিজ্ঞাসা করুন',
  onboardWelcomeBody:
    'আপনি যা খুঁজছেন তা বর্ণনা করে ভিডিও অনুসন্ধান করুন, নিজের ভাষায়, টাইপ করে, কথা বলে বা একটি রেফারেন্স ছবি দেখিয়ে। কয়েকটি দ্রুত পছন্দ এবং আপনি প্রস্তুত। কোনো অ্যাকাউন্ট প্রয়োজন নেই।',
  onboardLanguageTitle: 'আপনার ভাষা বেছে নিন',
  onboardLanguageBody: 'পুরো ইন্টারফেস এবং উত্তর যে ভাষায় আসবে তা পরিবর্তন করে।',
  onboardProfileTitle: 'মডেল কোথায় চলবে?',
  onboardProfileBody: 'এটি ভেক্টর চুক্তি নির্ধারণ করে, তাই শুরুতে এটি ঠিক করা ভালো।',
  onboardApiHint: 'হোস্টেড। শুরু করতে দ্রুততম, একটি কী প্রয়োজন।',
  onboardLocalHint: 'আপনার মেশিনে। কোনো কী নেই, ডাউনলোড প্রয়োজন।',
  onboardModelTitle: 'আপনার মডেল বেছে নিন',
  onboardModelBody: 'একটি মডেল মুহূর্ত খুঁজে, অন্যটি সূচি তৈরি করে। দুটোই পরে পরিবর্তনযোগ্য।',
  onboardKeyTitle: 'একটি API কী যোগ করুন',
  onboardKeyBody: 'ঐচ্ছিক। সার্ভারে কনফিগার করা কী ব্যবহার করতে খালি রাখুন।',
  onboardKeyPlaceholder: 'একটি কী পেস্ট করুন, বা এড়িয়ে যান',
  onboardKeyNote:
    'শুধু এই ট্যাবের জন্য sessionStorage-এ রাখা হয়, বন্ধ করলে মুছে যায়, এবং কখনও ডিস্কে লেখা হয় না।',
  onboardSkip: 'সেটআপ এড়িয়ে যান',
  onboardNext: 'চালিয়ে যান',
  onboardFinish: 'অনুসন্ধান শুরু করুন',
  rerunSetup: 'আবার সেটআপ চালান',
  errorApiKeyRequired: 'কোনো API কী উপলব্ধ নেই। ডেভেলপার সেটিংসে একটি লিখুন বা নিচে আপনার কী পেস্ট করুন।',
  errorUploadTooLarge: 'আপলোড {maxUploadMB} MB সীমার চেয়ে বড়। ছোট ফাইল বেছে নিন।',
  errorVideoTooLong: 'ভিডিওটি {maxVideoMinutes} মিনিটের সীমার চেয়ে দীর্ঘ। ছোট ভিডিও আপলোড করুন।',
  errorRateLimited: 'অনেক বেশি অনুরোধ। {retryAfter} সেকেন্ড পরে আবার চেষ্টা করুন।',
  errorServerBusy: 'সার্ভার অন্যান্য ভিডিও অনুরোধে ব্যস্ত। কিছুক্ষণ পরে চেষ্টা করুন।',
  errorServerBudgetExhausted: 'সার্ভারের দৈনিক বাজেট শেষ হয়েছে। পরে চেষ্টা করুন।',
  errorLibraryIdRequired: 'একটি লাইব্রেরি আইডি প্রয়োজন। রিফ্রেশ করে আবার চেষ্টা করুন।',
  errorLocalModelsUnavailable: 'স্থানীয় অনুসন্ধান মডেল স্ট্যাক এই ডিপ্লয়মেন্টে উপলব্ধ নয়।',
  errorProviderAuthFailed: 'মডেল প্রদানকারী API কী প্রত্যাখ্যান করেছে। ডেভেলপার পৃষ্ঠায় কী যাচাই করুন।',
  errorProviderQuotaExceeded: 'মডেল প্রদানকারীর কোটা বা হার সীমা পূর্ণ হয়েছে। একটু পরে আবার চেষ্টা করুন বা আপনার প্ল্যান দেখুন।',
  errorProviderUnavailable: 'মডেল প্রদানকারীর সাথে সংযোগ করা যায়নি। একটু পরে আবার চেষ্টা করুন।',
  errorProviderError: 'মডেল প্রদানকারী একটি অপ্রত্যাশিত প্রতিক্রিয়া দিয়েছে। আবার চেষ্টা করুন।',
  errorUnknown: 'একটি অপ্রত্যাশিত ত্রুটি ঘটেছে। আবার চেষ্টা করুন।',
  developerPageLink: 'ডেভেলপার পৃষ্ঠায় যান',
  customModelsNote: 'স্থানে সংরক্ষিত, খোজায় এখনো ব্যবহৃত হয়নি।',
}

const ta: Strings = {
  productName: 'அபர்சார்',
  navQuery: 'தேடல்',
  nativeName: 'தமிழ்',
  heroTitle: 'உங்கள் காட்சிகளிடம் கேளுங்கள்',
  heroEmphasis: 'எதையும்',
  heroSubtitle:
    'வீடியோ காப்பகங்களில் இயல்பான மொழியில் தேடுங்கள், உங்கள் சொந்த மொழியில் கேளுங்கள், சரியான தருணத்தைப் பெறுங்கள்.',
  placeholder: 'இரவில் சிவப்பு கதவைத் திறக்கும் ஒருவர்',
  searchAria: 'உங்கள் காட்சிகளைத் தேடுங்கள்',
  runSearch: 'தேடலை இயக்கு',
  askByVoice: 'குரலால் கேளுங்கள்',
  stopRecording: 'பதிவை நிறுத்து',
  discardRecording: 'பதிவை நீக்கு',
  lookingFor: 'தேடுவது',
  spokenRequest: 'பேசிய கோரிக்கை',
  change: 'மாற்று',
  whereToLook: 'எங்கே தேட வேண்டும்?',
  uploadFootage: 'காட்சிகளைப் பதிவேற்று',
  searchLibrary: 'இருக்கும் நூலகத்தில் தேடு',
  footage: 'காட்சிகள்',
  fileHint: 'MP4, WebM, MOV, AVI அல்லது MKV.',
  dropHint: 'இங்கே ஒரு வீடியோவை இடுங்கள், அல்லது உலாவ கிளிக் செய்யுங்கள்',
  findTheMoment: 'தருணத்தைக் கண்டுபிடி',
  searching: 'தேடுகிறது…',
  nothingIndexed: 'இன்னும் எதுவும் அட்டவணைப்படுத்தப்படவில்லை',
  nothingIndexedBody:
    'இந்தக் கணினியில் இப்போது அட்டவணைப்படுத்தப்பட்ட நூலகம் இல்லை. பதிலாக காட்சிகளைப் பதிவேற்றுங்கள், அவை நேரடியாகத் தேடப்படும்.',
  watchingFootage: 'காட்சிகளைப் பார்க்கிறது',
  moments: 'தருணங்கள்',
  momentsEmptyPrompt: 'மேலே ஒரு கேள்வியைக் கேளுங்கள், பின்னர் தேட காட்சிகளைத் தேர்ந்தெடுங்கள்.',
  noMatches: 'பொருந்தும் தருணங்கள் இல்லை',
  noMatchesBody: 'இந்தக் காட்சிகளில் அந்த விவரணையுடன் எதுவும் பொருந்தவில்லை. வேறுவிதமாக விவரித்து முயற்சிக்கவும்.',
  resultsFor: 'இதற்கான முடிவுகள்',
  searchedFor: 'தேடப்பட்டது',
  viewMoments: 'தருணங்களைப் பார்',
  newSearch: 'புதிய தேடல்',
  startOver: 'மீண்டும் தொடங்கு',
  navHowItWorks: 'இது எப்படி வேலை செய்கிறது',
  navUpload: 'முன்செயலாக்கம்',
  navDesign: 'வடிவமைப்பு',
  navTests: 'சோதனைகள்',
  navDeveloper: 'உருவாக்குநர்',
  matchSuffix: 'பொருத்தம்',
  searchFailed: 'தேடலை முடிக்க முடியவில்லை.',
  stageUploading: 'காட்சிகள் பதிவேற்றப்படுகின்றன',
  stageDecoding: 'குறிவிலக்கம் மற்றும் கால அளவு சோதனை',
  stageUnderstanding: 'கோரிக்கை புரிந்துகொள்ளப்படுகிறது',
  stageScanning: 'காட்சி, ஒலி மற்றும் பேச்சு ஸ்கேன்',
  stageMatching: 'கோரிக்கையுடன் பொருத்தம்',
  stageLocalising: 'சரியான தருணங்கள் கண்டறியப்படுகின்றன',
  stageClipping: 'இயக்கக்கூடிய கிளிப்புகள் வெட்டப்படுகின்றன',
  buildIndexTitle: 'உருவாக்கு',
  buildIndexEmphasis: 'அட்டவணை',
  buildIndexSubtitle:
    'நீண்ட காட்சிகளைப் பதிவேற்றி, அவை நேரம் சீரமைக்கப்பட்ட, தேடக்கூடிய சாளரங்களாக மாறுவதைப் பாருங்கள். உருவாக்குநர் அமைப்புகளில் தேர்ந்தெடுத்த அட்டவணை மாதிரியைப் பயன்படுத்துகிறது.',
  uploadLongForm: 'நீண்ட வீடியோவைப் பதிவேற்று',
  connectSource: 'ஒரு மூலத்தை இணை',
  connectSourceHint: 'பதிவேற்றுவதற்குப் பதிலாக உங்களிடம் உள்ள காட்சிகளுக்கு அட்டவணையை இயக்குங்கள்.',
  notBuilt: 'உருவாக்கப்படவில்லை',
  startIndexing: 'அட்டவணைப்படுத்தலைத் தொடங்கு',
  indexingNow: 'அட்டவணைப்படுத்துகிறது…',
  windowsIndexed: 'சாளரங்கள் அட்டவணைப்படுத்தப்பட்டன',
  driveHint: '“இணைப்பு உள்ள எவரும்” எனப் பகிரப்பட்ட கோப்புறை இணைப்பை ஒட்டுங்கள்.',
  driveWarning:
    'நீங்கள் நிர்வகிக்கும் Google Cloud திட்டம் தேவை, Drive API இயக்கப்பட்டிருக்க வேண்டும். AI Studio விசை வேலை செய்யாது: அது நீங்கள் API இயக்க முடியாத Google நிர்வகிக்கும் திட்டத்திற்குச் சொந்தமானது.',
  videosFound: 'வீடியோக்கள் கிடைத்தன',
  transcriptLabel: 'எழுத்துப்படி',
  objectsLabel: 'பொருட்கள்',
  actionsLabel: 'செயல்கள்',
  audioEventsLabel: 'ஒலி நிகழ்வுகள்',
  vectorsLabel: 'வெக்டர்கள்',
  placeholderVectors: 'இடைநிலை வெக்டர்கள்: சாளர உரையின் ஹாஷ்கள், கற்ற எம்பெட்டிங்கள் அல்ல.',
  connectDatabase: 'ஒரு தரவுத்தளத்தை இணை',
  howTitle: 'இது எப்படி',
  howEmphasis: 'வேலை செய்கிறது',
  howSubtitle: 'பதிவேற்றத்திலிருந்து இயக்கக்கூடிய பதிலுக்கு ஒரு வீடியோ செல்லும் பாதை.',
  testsTitle: 'எல்லை நிலைகள்',
  testsSubtitle:
    'எளிய காட்சிகளில் வேலை செய்வதைக் காட்டுவதற்குப் பதிலாக கட்டமைப்பின் ஒரு குறிப்பிட்ட அனுமானத்தைச் சோதிக்கத் தேர்ந்தெடுக்கப்பட்ட உள்ளீடுகள்.',
  placeholderBanner: 'இந்தப் பக்கத்தின் அளவீடுகள் உண்மையான ஓட்டங்களுக்காகக் காத்திருக்கும் இடைநிலைகள், அளந்த முடிவுகள் அல்ல.',
  placeholderBannerBody:
    'ஒவ்வொரு அட்டையும் இடைநிலை எனக் குறிக்கப்பட்டுள்ளது மற்றும் “முயற்சி செய்” ஒரு டைமரில் ஸ்கிரிப்ட் செய்யப்பட்ட வழிநடத்தலை மீண்டும் இயக்குகிறது.',
  challengeLabel: 'சவால்',
  handledLabel: 'கட்டமைப்பு இதை எப்படி கையாள்கிறது',
  queryLabel: 'தேடல்',
  tryItOut: 'முயற்சி செய்',
  runningLabel: 'இயங்குகிறது…',
  walkthroughDone: 'ஸ்கிரிப்ட் செய்யப்பட்ட மீள்ஓட்டம், நேரடி ஓட்டம் அல்ல.',
  developerTitle: 'உருவாக்குநர்',
  developerSubtitle: 'இந்த உலாவிக்கான இயக்க நேர அமைப்பு. அடுத்த ஓட்டத்தில் பயன்படுத்தப்படும்.',
  deploymentProfile: 'வரிசைப்படுத்தல் சுயவிவரம்',
  deploymentProfileHint:
    'மாதிரிகள் எங்கே இயங்குகின்றன. இது வெக்டர் ஒப்பந்தத்தைத் தீர்மானிக்கிறது, எனவே ஒரு சுயவிவரத்தில் உருவாக்கிய அட்டவணையை மற்றொன்றில் தேட முடியாது.',
  vectorStore: 'வெக்டர் சேமிப்பு',
  vectorStoreHint:
    'அட்டவணைப்படுத்தப்பட்ட சாளரங்கள் எங்கே எழுதப்படுகின்றன. ஒற்றை அழைப்பு தேடல் பாதை எதையும் பயன்படுத்தாது; அது நிலையை வைத்திருக்காது.',
  queryModelLabel: 'தேடல் மாதிரி',
  queryModelHint: 'தேடல் இயங்கும்போது பொருந்தும் பகுதிகளைக் கண்டறிகிறது.',
  indexModelLabel: 'அட்டவணை மாதிரி',
  indexModelHint: 'பதிவேற்றிய காட்சிகளை சாளரங்களாகப் பிரித்து ஒவ்வொன்றையும் விவரிக்கிறது.',
  apiKeysLabel: 'API விசைகள்',
  apiKeysHint:
    'கோரிக்கையுடன் அனுப்பப்பட்டு sessionStorage-ல் மட்டும் வைக்கப்படுகிறது, எனவே இந்தத் தாவல் மூடும்போது நீக்கப்படும். ஒருபோதும் வட்டில் எழுதப்படுவதில்லை.',
  activeLabel: 'இயக்கத்தில்',
  stageModels: 'நிலை மாதிரிகள்',
  namedVectors: 'பெயரிடப்பட்ட வெக்டர்கள்',
  onboardWelcomeTitle: 'உங்கள் காட்சிகளிடம் எதையும் கேளுங்கள்',
  onboardWelcomeBody:
    'நீங்கள் தேடுவதை விவரித்து வீடியோவைத் தேடுங்கள், உங்கள் சொந்த மொழியில், தட்டச்சு செய்து, பேசி அல்லது ஒரு குறிப்புப் படத்தைக் காட்டி. சில விரைவான தேர்வுகள், நீங்கள் தயார். கணக்கு தேவையில்லை.',
  onboardLanguageTitle: 'உங்கள் மொழியைத் தேர்ந்தெடுங்கள்',
  onboardLanguageBody: 'முழு இடைமுகத்தையும் பதில்கள் வரும் மொழியையும் மாற்றுகிறது.',
  onboardProfileTitle: 'மாதிரிகள் எங்கே இயங்க வேண்டும்?',
  onboardProfileBody: 'இது வெக்டர் ஒப்பந்தத்தைத் தீர்மானிக்கிறது, எனவே ஆரம்பத்திலேயே சரிசெய்வது நல்லது.',
  onboardApiHint: 'ஹோஸ்ட் செய்யப்பட்டது. தொடங்க விரைவானது, ஒரு விசை தேவை.',
  onboardLocalHint: 'உங்கள் கணினியில். விசை இல்லை, பதிவிறக்கங்கள் தேவை.',
  onboardModelTitle: 'உங்கள் மாதிரிகளைத் தேர்ந்தெடுங்கள்',
  onboardModelBody: 'ஒரு மாதிரி தருணங்களைக் கண்டறியும், மற்றொன்று அட்டவணையை உருவாக்கும். இரண்டையும் பின்னர் மாற்றலாம்.',
  onboardKeyTitle: 'ஒரு API விசையைச் சேர்',
  onboardKeyBody: 'விருப்பத்தேர்வு. சேவையகத்தில் அமைக்கப்பட்ட விசையைப் பயன்படுத்த காலியாக விடுங்கள்.',
  onboardKeyPlaceholder: 'ஒரு விசையை ஒட்டுங்கள், அல்லது தவிர்க்கவும்',
  onboardKeyNote:
    'இந்தத் தாவலுக்கு மட்டும் sessionStorage-ல் வைக்கப்படுகிறது, மூடும்போது நீக்கப்படும், ஒருபோதும் வட்டில் எழுதப்படுவதில்லை.',
  onboardSkip: 'அமைப்பைத் தவிர்',
  onboardNext: 'தொடர்',
  onboardFinish: 'தேடலைத் தொடங்கு',
  rerunSetup: 'அமைப்பை மீண்டும் இயக்கு',
  errorApiKeyRequired: 'API விசை இல்லை. உருவாக்குநர் அமைப்புகளில் ஒன்றை உள்ளிடுங்கள் அல்லது கீழே உங்கள் விசையை ஒட்டுங்கள்.',
  errorUploadTooLarge: 'பதிவேற்றம் {maxUploadMB} MB வரம்பை விட பெரியது. சிறிய கோப்பைத் தேர்ந்தெடுங்கள்.',
  errorVideoTooLong: 'வீடியோ {maxVideoMinutes} நிமிட வரம்பை விட நீளமானது. சிறிய வீடியோவைப் பதிவேற்றுங்கள்.',
  errorRateLimited: 'அதிக கோரிக்கைகள். {retryAfter} வினாடிகளுக்குப் பிறகு மீண்டும் முயற்சிக்கவும்.',
  errorServerBusy: 'சேவையகம் மற்ற வீடியோ கோரிக்கைகளில் பிஸியாக உள்ளது. சிறிது நேரம் கழித்து முயற்சிக்கவும்.',
  errorServerBudgetExhausted: 'சேவையகத்தின் தினசரி பட்ஜெட் தீர்ந்தது. பின்னர் முயற்சிக்கவும்.',
  errorLibraryIdRequired: 'நூலக ஐடி தேவை. புதுப்பித்து மீண்டும் முயற்சிக்கவும்.',
  errorLocalModelsUnavailable: 'உள்ளூர் தேடல் மாதிரி தொகுப்பு இந்த வரிசைப்படுத்தலில் கிடைக்கவில்லை.',
  errorProviderAuthFailed: 'மாதிரி வழங்குநர் API விசையை நிராகரித்தார். உருவாக்குநர் பக்கத்தில் விசையைச் சரிபார்க்கவும்.',
  errorProviderQuotaExceeded: 'மாதிரி வழங்குநர் ஒதுக்கீடு அல்லது வீத வரம்பு எட்டப்பட்டது. சிறிது நேரம் கழித்து முயற்சிக்கவும் அல்லது உங்கள் திட்டத்தைப் பார்க்கவும்.',
  errorProviderUnavailable: 'மாதிரி வழங்குநரை அணுக முடியவில்லை. சிறிது நேரம் கழித்து மீண்டும் முயற்சிக்கவும்.',
  errorProviderError: 'மாதிரி வழங்குநர் எதிர்பாராத பதிலை வழங்கினார். மீண்டும் முயற்சிக்கவும்.',
  errorUnknown: 'எதிர்பாராத பிழை ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.',
  developerPageLink: 'உருவாக்குநர் பக்கத்திற்குச் செல்',
  customModelsNote: 'உள்ளே சேமிக்கப்பட்டது, இன்னும் தேடலில் பயன்படுத்தப்படவில்லை.',
}

const te: Strings = {
  productName: 'అపర్చార్',
  navQuery: 'వెతుకుడు',
  nativeName: 'తెలుగు',
  heroTitle: 'మీ ఫుటేజీని అడగండి',
  heroEmphasis: 'ఏదైనా',
  heroSubtitle:
    'వీడియో ఆర్కైవ్లలో సహజ భాషలో వెతకండి, మీ సొంత భాషలో అడగండి, సరైన క్షణాన్ని పొందండి.',
  placeholder: 'రాత్రిపూట ఎరుపు తలుపు తెరుస్తున్న వ్యక్తి',
  searchAria: 'మీ ఫుటేజీని వెతకండి',
  runSearch: 'వెతుకుడు ప్రారంభించు',
  askByVoice: 'గొంతుతో అడగండి',
  stopRecording: 'రికార్డింగ్ ఆపు',
  discardRecording: 'రికార్డింగ్ తీసివేయి',
  lookingFor: 'వెతుకుతున్నది',
  spokenRequest: 'మాట్లాడిన అభ్యర్థన',
  change: 'మార్చు',
  whereToLook: 'ఎక్కడ వెతకాలి?',
  uploadFootage: 'ఫుటేజీ అప్లోడ్ చేయి',
  searchLibrary: 'ఉన్న లైబ్రరీలో వెతకండి',
  footage: 'ఫుటేజీ',
  fileHint: 'MP4, WebM, MOV, AVI లేదా MKV.',
  dropHint: 'ఇక్కడ వీడియో వదలండి, లేదా బ్రౌజ్ చేయడానికి క్లిక్ చేయండి',
  findTheMoment: 'క్షణాన్ని కనుగొనండి',
  searching: 'వెతుకుతోంది…',
  nothingIndexed: 'ఇంకా ఏమీ ఇండెక్స్ చేయలేదు',
  nothingIndexedBody:
    'ఈ మెషీన్లో ఇప్పుడు ఇండెక్స్ చేసిన లైబ్రరీ లేదు. బదులుగా ఫుటేజీ అప్లోడ్ చేయండి, అది నేరుగా వెతకబడుతుంది.',
  watchingFootage: 'ఫుటేజీని చూస్తోంది',
  moments: 'క్షణాలు',
  momentsEmptyPrompt: 'పైన ఒక ప్రశ్న అడగండి, ఆపై వెతకడానికి ఫుటేజీని ఎంచుకోండి.',
  noMatches: 'సరిపోలే క్షణాలు లేవు',
  noMatchesBody: 'ఈ ఫుటేజీలో ఆ వివరణతో ఏదీ సరిపోలలేదు. వేరే విధంగా వివరించి ప్రయత్నించండి.',
  resultsFor: 'దీని ఫలితాలు',
  searchedFor: 'వెతికినది',
  viewMoments: 'క్షణాలు చూడండి',
  newSearch: 'కొత్త వెతుకుడు',
  startOver: 'మళ్లీ ప్రారంభించు',
  navHowItWorks: 'ఇది ఎలా పనిచేస్తుంది',
  navUpload: 'ప్రీప్రాసెస్',
  navDesign: 'డిజైన్',
  navTests: 'పరీక్షలు',
  navDeveloper: 'డెవలపర్',
  matchSuffix: 'సరిపోలిక',
  searchFailed: 'వెతుకుడు పూర్తి చేయలేకపోయింది.',
  stageUploading: 'ఫుటేజీ అప్లోడ్ అవుతోంది',
  stageDecoding: 'డీకోడింగ్ మరియు వ్యవధి తనిఖీ',
  stageUnderstanding: 'అభ్యర్థన అర్థం చేసుకుంటోంది',
  stageScanning: 'దృశ్యం, ఆడియో మరియు మాట స్కాన్ అవుతోంది',
  stageMatching: 'అభ్యర్థనతో సరిపోలుస్తోంది',
  stageLocalising: 'ఖచ్చితమైన క్షణాలు గుర్తిస్తోంది',
  stageClipping: 'ప్లే చేయగల క్లిప్లు కత్తిరిస్తోంది',
  buildIndexTitle: 'నిర్మించు',
  buildIndexEmphasis: 'ఇండెక్స్',
  buildIndexSubtitle:
    'పొడవైన ఫుటేజీని అప్లోడ్ చేయండి, అది సమయ-సమలేఖనమైన, వెతకగల విండోలుగా మారడం చూడండి. డెవలపర్ సెట్టింగ్స్లో ఎంచుకున్న ఇండెక్సింగ్ మోడల్ను ఉపయోగిస్తుంది.',
  uploadLongForm: 'పొడవైన వీడియో అప్లోడ్ చేయి',
  connectSource: 'మూలాన్ని కనెక్ట్ చేయి',
  connectSourceHint: 'అప్లోడ్ చేయడానికి బదులుగా మీ వద్ద ఉన్న ఫుటేజీకి ఇండెక్స్ను చూపండి.',
  notBuilt: 'నిర్మించలేదు',
  startIndexing: 'ఇండెక్సింగ్ ప్రారంభించు',
  indexingNow: 'ఇండెక్స్ అవుతోంది…',
  windowsIndexed: 'విండోలు ఇండెక్స్ అయ్యాయి',
  driveHint: '“లింక్ ఉన్న ఎవరైనా”గా షేర్ చేసిన ఫోల్డర్ లింక్ను పేస్ట్ చేయండి.',
  driveWarning:
    'మీరు నిర్వహించే Google Cloud ప్రాజెక్ట్ అవసరం, Drive API ప్రారంభించబడి ఉండాలి. AI Studio కీ పనిచేయదు: అది మీరు APIలు ప్రారంభించలేని Google-నిర్వహిత ప్రాజెక్ట్కు చెందుతుంది.',
  videosFound: 'వీడియోలు కనుగొనబడ్డాయి',
  transcriptLabel: 'ప్రతిలిపి',
  objectsLabel: 'వస్తువులు',
  actionsLabel: 'చర్యలు',
  audioEventsLabel: 'ఆడియో ఈవెంట్లు',
  vectorsLabel: 'వెక్టర్లు',
  placeholderVectors: 'ప్లేస్హోల్డర్ వెక్టర్లు: విండో టెక్స్ట్ యొక్క హాష్లు, నేర్చుకున్న ఎంబెడ్డింగ్లు కావు.',
  connectDatabase: 'డేటాబేస్ను కనెక్ట్ చేయి',
  howTitle: 'ఇది ఎలా',
  howEmphasis: 'పనిచేస్తుంది',
  howSubtitle: 'అప్లోడ్ నుండి ప్లే చేయగల సమాధానం వరకు వీడియో ప్రయాణించే మార్గం.',
  testsTitle: 'అంచు సందర్భాలు',
  testsSubtitle:
    'సులభమైన ఫుటేజీలో పనిచేయడం చూపడానికి బదులుగా ఆర్కిటెక్చర్లోని ఒక నిర్దిష్ట ఊహను పరీక్షించడానికి ఎంచుకున్న ఇన్పుట్లు.',
  placeholderBanner: 'ఈ పేజీ మెట్రిక్స్ నిజమైన రన్ల కోసం వేచి ఉన్న ప్లేస్హోల్డర్లు, కొలిచిన ఫలితాలు కావు.',
  placeholderBannerBody:
    'ప్రతి కార్డు ప్లేస్హోల్డర్గా గుర్తించబడింది మరియు “ప్రయత్నించండి” టైమర్పై స్క్రిప్టెడ్ వాక్త్రూను మళ్లీ ప్లే చేస్తుంది.',
  challengeLabel: 'సవాలు',
  handledLabel: 'ఆర్కిటెక్చర్ దీన్ని ఎలా నిర్వహిస్తుంది',
  queryLabel: 'వెతుకుడు',
  tryItOut: 'ప్రయత్నించండి',
  runningLabel: 'నడుస్తోంది…',
  walkthroughDone: 'స్క్రిప్టెడ్ రీప్లే, ప్రత్యక్ష రన్ కాదు.',
  developerTitle: 'డెవలపర్',
  developerSubtitle: 'ఈ బ్రౌజర్ కోసం రన్టైమ్ కాన్ఫిగరేషన్. తదుపరి రన్కు వర్తిస్తుంది.',
  deploymentProfile: 'డిప్లాయ్మెంట్ ప్రొఫైల్',
  deploymentProfileHint:
    'మోడళ్లు ఎక్కడ నడుస్తాయి. ఇది వెక్టర్ ఒప్పందాన్ని నిర్ణయిస్తుంది, కాబట్టి ఒక ప్రొఫైల్లో నిర్మించిన ఇండెక్స్ను మరొక దానిలో వెతకలేరు.',
  vectorStore: 'వెక్టర్ స్టోర్',
  vectorStoreHint:
    'ఇండెక్స్ చేసిన విండోలు ఎక్కడ రాయబడతాయి. ఒకే-కాల్ వెతుకుడు మార్గం ఏదీ ఉపయోగించదు; అది స్థితిని ఉంచదు.',
  queryModelLabel: 'వెతుకుడు మోడల్',
  queryModelHint: 'వెతుకుడు నడిచినప్పుడు సరిపోలే విభాగాలను కనుగొంటుంది.',
  indexModelLabel: 'ఇండెక్సింగ్ మోడల్',
  indexModelHint: 'అప్లోడ్ చేసిన ఫుటేజీని విండోలుగా విభజించి ప్రతి దాన్ని వివరిస్తుంది.',
  apiKeysLabel: 'API కీలు',
  apiKeysHint:
    'అభ్యర్థనతో పంపబడి sessionStorageలో మాత్రమే ఉంచబడుతుంది, కాబట్టి ఈ ట్యాబ్ మూసినప్పుడు తొలగించబడుతుంది. ఎప్పుడూ డిస్క్కు రాయబడదు.',
  activeLabel: 'క్రియాశీలం',
  stageModels: 'స్టేజ్ మోడళ్లు',
  namedVectors: 'పేరున్న వెక్టర్లు',
  onboardWelcomeTitle: 'మీ ఫుటేజీని ఏదైనా అడగండి',
  onboardWelcomeBody:
    'మీరు వెతుకుతున్నదాన్ని వివరించి వీడియోను వెతకండి, మీ సొంత భాషలో, టైప్ చేసి, మాట్లాడి లేదా రిఫరెన్స్ చిత్రాన్ని చూపి. కొన్ని త్వరిత ఎంపికలు, మీరు సిద్ధం. ఖాతా అవసరం లేదు.',
  onboardLanguageTitle: 'మీ భాషను ఎంచుకోండి',
  onboardLanguageBody: 'మొత్తం ఇంటర్ఫేస్ మరియు సమాధానాలు వచ్చే భాషను మారుస్తుంది.',
  onboardProfileTitle: 'మోడళ్లు ఎక్కడ నడవాలి?',
  onboardProfileBody: 'ఇది వెక్టర్ ఒప్పందాన్ని నిర్ణయిస్తుంది, కాబట్టి మొదటే సరిచేసుకోవడం మంచిది.',
  onboardApiHint: 'హోస్ట్ చేయబడింది. ప్రారంభించడానికి వేగవంతం, కీ అవసరం.',
  onboardLocalHint: 'మీ మెషీన్లో. కీ లేదు, డౌన్లోడ్లు అవసరం.',
  onboardModelTitle: 'మీ మోడళ్లను ఎంచుకోండి',
  onboardModelBody: 'ఒక మోడల్ క్షణాలను కనుగొంటుంది, మరొకటి ఇండెక్స్ను నిర్మిస్తుంది. రెండూ తర్వాత మార్చవచ్చు.',
  onboardKeyTitle: 'API కీని జోడించండి',
  onboardKeyBody: 'ఐచ్ఛికం. సర్వర్లో కాన్ఫిగర్ చేసిన కీని ఉపయోగించడానికి ఖాళీగా వదలండి.',
  onboardKeyPlaceholder: 'కీని పేస్ట్ చేయండి, లేదా దాటవేయండి',
  onboardKeyNote:
    'ఈ ట్యాబ్ కోసం మాత్రమే sessionStorageలో ఉంచబడుతుంది, మూసినప్పుడు తొలగించబడుతుంది, ఎప్పుడూ డిస్క్కు రాయబడదు.',
  onboardSkip: 'సెటప్ను దాటవేయి',
  onboardNext: 'కొనసాగించు',
  onboardFinish: 'వెతకడం ప్రారంభించు',
  rerunSetup: 'సెటప్ను మళ్లీ నడపండి',
  errorApiKeyRequired: 'API కీ అందుబాటులో లేదు. డెవలపర్ సెట్టింగ్స్లో ఒకటి నమోదు చేయండి లేదా క్రింద మీ కీని పేస్ట్ చేయండి.',
  errorUploadTooLarge: 'అప్లోడ్ {maxUploadMB} MB పరిమితి కంటే పెద్దది. చిన్న ఫైల్ను ఎంచుకోండి.',
  errorVideoTooLong: 'వీడియో {maxVideoMinutes} నిమిషాల పరిమితి కంటే పొడవైనది. చిన్న వీడియోను అప్లోడ్ చేయండి.',
  errorRateLimited: 'చాలా అభ్యర్థనలు. {retryAfter} సెకన్ల తర్వాత మళ్లీ ప్రయత్నించండి.',
  errorServerBusy: 'సర్వర్ ఇతర వీడియో అభ్యర్థనలతో బిజీగా ఉంది. కొద్దిసేపటి తర్వాత ప్రయత్నించండి.',
  errorServerBudgetExhausted: 'సర్వర్ రోజువారీ బడ్జెట్ ముగిసింది. తర్వాత ప్రయత్నించండి.',
  errorLibraryIdRequired: 'లైబ్రరీ ఐడీ అవసరం. రిఫ్రెష్ చేసి మళ్లీ ప్రయత్నించండి.',
  errorLocalModelsUnavailable: 'స్థానిక వెతుకుడు మోడల్ స్టాక్ ఈ డిప్లాయ్మెంట్లో అందుబాటులో లేదు.',
  errorProviderAuthFailed: 'మోడల్ ప్రొవైడర్ API కీని తిరస్కరించింది. డెవలపర్ పేజీలో కీని తనిఖీ చేయండి.',
  errorProviderQuotaExceeded: 'మోడల్ ప్రొవైడర్ కోటా లేదా రేటు పరిమితి చేరుకుంది. కొద్దిసేపటి తర్వాత ప్రయత్నించండి లేదా మీ ప్లాన్ను చూడండి.',
  errorProviderUnavailable: 'మోడల్ ప్రొవైడర్ను చేరుకోలేకపోయాం. కొద్దిసేపటి తర్వాత మళ్లీ ప్రయత్నించండి.',
  errorProviderError: 'మోడల్ ప్రొవైడర్ ఊహించని ప్రతిస్పందన ఇచ్చింది. మళ్లీ ప్రయత్నించండి.',
  errorUnknown: 'ఊహించని లోపం సంభవించింది. మళ్లీ ప్రయత్నించండి.',
  developerPageLink: 'డెవలపర్ పేజీకి వెళ్లండి',
  customModelsNote: 'స్థానికంగా సేవ్ చేయబడింది, ఇంకా శోధనలో ఉపయోగించబడలేదు.',
}

const strings: Record<string, Strings> = {
  en,
  hi,
  kn,
  bn,
  ta,
  te,
}

export { en, hi, kn, bn, ta, te }

export function stringsFor(language: string): Strings {
  return strings[language] || en
}


export const RTL_LANGUAGES = new Set(['ar', 'he', 'ur', 'fa'])

