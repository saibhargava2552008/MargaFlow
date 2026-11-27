/**
 * MargaFlow Client Application Controller
 * Milestone 3: Voice Interaction + Journey Understanding and Conversation Engine
 */

// Comprehensive Bilingual Translation Dictionary
const I18N = {
  te: {
    // Header & Tagline
    tagline: "వాయిస్ ఆధారిత రైల్వే ప్రయాణ సహాయకుడు",
    hackathonBadge: "Wispr Flow × Scaler India Runs on Voice Hackathon 2026",
    heroTitle: "మీ గమ్యాన్ని మాట్లాడండి, మార్గాన్ని మేము చూపుతాము.",
    heroSubtitle: "సాధారణ ప్రయాణికుల కోసం రూపొందించబడిన వాయిస్-ఆధారిత రైలు ప్రయాణ సహాయకుడు. తెలుగు మరియు ఆంగ్లంలో సులభమైన సంభాషణలతో ప్రయాణాన్ని ప్లాన్ చేసుకోండి.",
    
    // Voice Console
    voiceConsoleTitle: "వాయిస్ ఇంటరాక్షన్ కన్సోల్",
    voiceConsoleSubtitle: "నొక్కండి మరియు మాట్లాడండి • Telugu (te-IN) & English (en-IN)",
    localeLabel: "గుర్తింపు భాష: te-IN",
    statusIdle: "వాయిస్ ప్రారంభించడానికి మైక్రోఫోన్ నొక్కండి",
    statusListening: "వింటోంది... మీ ప్రయాణ వివరాలు మాట్లాడండి",
    statusSpeaking: "మాట్లాడుతోంది... (Speaking response)",
    statusProcessing: "విశ్లేషిస్తోంది...",
    statusError: "వాయిస్ లోపం ఏర్పడింది",
    
    // Buttons
    btnStartListening: "ప్రారంభించండి (Start)",
    btnStopListening: "ఆపండి (Stop)",
    btnRetryListening: "మళ్ళీ ప్రయత్నించండి (Retry)",
    btnTestSpeak: "వాయిస్ టెస్ట్ (Test TTS)",
    btnBack: "వెనక్కి (Back)",
    btnRestart: "రీస్టార్ట్ (Restart)",
    btnCopy: "కాపీ చేయండి",
    btnCopied: "కాపీ చేయబడింది!",
    btnClear: "క్లియర్",
    btnSendTurn: "🚀 ప్లాన్ చేయండి (Plan)",
    btnSubmitFallback: "జతచేయండి (Add)",
    
    // Transcripts
    lblRecognizedTranscript: "గుర్తించబడిన మాటలు (Recognized Transcript):",
    placeholderListening: "మీరు మాట్లాడే మాటలు ఇక్కడ ప్రత్యక్షంగా కనిపిస్తాయి...",
    wordCountSuffix: "పదాలు",
    
    // Fallback
    lblTypingFallback: "ధ్వని లేదా మైక్రోఫోన్ సమస్య ఉన్నదా? టైప్ చేయండి:",
    fallbackPlaceholder: "ఉదాహరణ: సికింద్రాబాద్ నుండి వైజాగ్ లోని అపోలో హాస్పిటల్",
    
    // Assistant Dialogue Box
    assistantTitle: "మార్గఫ్లో సహాయకుడు (MargaFlow Assistant):",
    dialogueWelcome: "నమస్కారం! మీరు ఎక్కడి నుండి ఎక్కడికి ప్రయాణించాలనుకుంటున్నారు? ఉదాహరణకు: 'సికింద్రాబాద్ నుండి విశాఖపట్నం' లేదా 'రాజమండ్రి నుండి అపోలో హాస్పిటల్'.",
    lblOrigin: "ప్రారంభ స్టేషన్:",
    lblDestination: "గమ్యస్థానం:",
    lblBranch: "శాఖ:",
    lblTrain: "ఎంచుకున్న రైలు:",
    
    // TTS Status
    ttsChecking: "TTS: తనిఖీ చేస్తోంది...",
    ttsAvailable: "TTS: తెలుగు వాయిస్ అందుబాటులో ఉంది",
    ttsFallback: "TTS: తెలుగు వాయిస్ లేదు (స్క్రీన్ ఫాల్‌బ్యాక్ సిద్ధం)",
    ttsEnglish: "TTS: English వాయిస్ అందుబాటులో ఉంది",
    
    // Sample Announcements
    sampleSpeech: "నమస్కారం! మార్గఫ్లో ప్రయాణ సహాయకుడికి స్వాగతం. మీరు ఎక్కడికి ప్రయాణించాలనుకుంటున్నారు?",
    sampleSpeechFallbackTitle: "సిస్టమ్ సమాధానం (స్క్రీన్ ప్రదర్శన):",
    sampleSpeechFallbackMsg: "నమస్కారం! మార్గఫ్లో ప్రయాణ సహాయకుడికి స్వాగతం. మీ బ్రౌజర్‌లో తెలుగు వాయిస్ సింథసైజర్ లేనందున ఈ సందేశం తెరపై చూపించబడింది.",
    
    // Errors
    errNotSupportedTitle: "బ్రౌజర్ మద్దతు లేదు",
    errNotSupportedDesc: "ఈ బ్రౌజర్‌లో Web Speech API అందుబాటులో లేదు. దయచేసి Google Chrome, Microsoft Edge లేదా Brave బ్రౌజర్ ఉపయోగించండి. లేదా క్రింది బాక్స్‌లో టైప్ చేయండి.",
    errNotAllowedTitle: "మైక్రోఫోన్ అనుమతి నిరాకరించబడింది",
    errNotAllowedDesc: "దయచేసి మీ బ్రౌజర్ అడ్రస్ బార్‌లోని లాక్ / మైక్ చిహ్నాన్ని క్లిక్ చేసి మైక్రోఫోన్ అనుమతిని ఆన్ చేయండి.",
    errNoSpeechTitle: "మాటలు వినబడలేదు (Silence)",
    errNoSpeechDesc: "ఎలాంటి శబ్దం గుర్తించబడలేదు. మైక్రోఫోన్‌కు దగ్గరగా మాట్లాడండి లేదా 'మళ్ళీ ప్రయత్నించండి' నొక్కండి.",
    errNetworkTitle: "నెట్‌వర్క్ లోపం",
    errNetworkDesc: "బ్రౌజర్ స్పీచ్ రికగ్నిషన్ సర్వీస్‌కు కనెక్షన్ లభించలేదు. దయచేసి ఇంటర్నెట్ కనెక్షన్ తనిఖీ చేయండి.",
    errGenericTitle: "వాయిస్ ప్రాసెసింగ్ సమస్య",
    errGenericDesc: "సమస్య ఏర్పడింది. దయచేసి మళ్ళీ ప్రయత్నించండి లేదా టైపింగ్ ఫాల్‌బ్యాక్ ఉపయోగించండి.",

    // Milestone 5: Last-Mile Guidance
    lblTransport: "రవాణా:",
    lblLastMileHeader: "తుది గమ్యస్థాన మార్గదర్శకాలు (Last-Mile Guidance)",
    btnOpenMaps: "గూగుల్ మ్యాప్స్‌లో తెరవండి (Open Google Maps)",
    btnRepeatVoice: "వాయిస్ సూచనలు మళ్ళీ వినండి (Repeat)",

    // Foundation Card & Pillars
    foundationTitle: "జర్నీ అండర్‌స్టాండింగ్ & కాన్వర్సేషన్ ఇంజిన్",
    foundationSubtitle: "Milestone 3: Rule-based Extraction, City Aliases & Ambiguity Clarification",
    foundationDescription: "MargaFlow ప్రాజెక్ట్ జర్నీ ఇంజిన్ విజయవంతంగా ప్రారంభించబడింది. తెలుగు మరియు ఆంగ్ల ఇన్పుట్ నుండి ప్రారంభ మరియు గమ్యస్థానాలను గుర్తించడం, అపోలో హాస్పిటల్ వంటి అస్పష్ట ప్రదేశాలను స్పష్టం చేయడం మరియు సంభాషణ దశలను నిర్వహించడం పూర్తయింది.",
    lblBackend: "బ్యాకెండ్ ఇంజిన్:",
    lblFrontend: "సంభాషణ ఎండ్ పాయింట్:",
    lblLanguage: "సహాయక అలియాసెస్:",
    lblApiStatus: "API Health:",
    pillarsHeading: "MargaFlow ముఖ్య నిబంధనలు & సిద్ధాంతాలు",
    p1Title: "స్పష్టమైన గమ్యస్థాన ఎంపిక",
    p1Desc: "రెండు లేదా అంతకంటే ఎక్కువ స్టేషన్లు లేదా ఆసుపత్రి శాఖలు (ఉదా: అపోలో హాస్పిటల్స్) ఉన్నప్పుడు స్వయంచాలకంగా ఊహించకుండా స్పష్టత అడుగుతుంది.",
    p2Title: "స్థానిక నిర్వహణ & జీరో API కీలు",
    p2Desc: "ఎలాంటి క్లౌడ్ API కీలు అవసరం లేదు. అప్లికేషన్ స్థానికంగా నడుస్తుంది. బ్రౌజర్ స్పీచ్ రికగ్నిషన్‌కు ఇంటర్నెట్ అవసరం కావచ్చు, తెలుగు TTS లభ్యత పరికరంపై ఆధారపడుతుంది, మరియు టైపింగ్ ప్రత్యామ్నాయం ఎల్లప్పుడూ సిద్ధంగా ఉంటుంది.",
    p3Title: "స్పర్శ మరియు టైపింగ్ ప్రత్యామ్నాయం",
    p3Desc: "వాయిస్ పనిచేయకపోయినా లేదా రద్దీ వాతావరణంలో ఉన్నా ప్రయాణికులు టైప్ చేయడం లేదా ట్యాప్ చేయడం ద్వారా కొనసాగవచ్చు.",
    p4Title: "చివరి మైలు దిశానిర్దేశం",
    p4Desc: "కేవలం రైలు మాత్రమే కాకుండా, దిగిన స్టేషన్ నుండి మీ తుది గమ్యానికి ఎలా చేరుకోవాలో నడక/ఆటో/మెట్రో సూచనలు అందిస్తుంది.",
    alertTitle: "తదుపరి మైల్‌స్టోన్:",
    alertText: "జర్నీ అండర్‌స్టాండింగ్ మరియు కాన్వర్సేషన్ ఇంజిన్ ధృవీకరణ పూర్తయిన తర్వాత, మైల్‌స్టోన్ 4 లో డెమో రైలు సమాచారం మరియు జర్నీ కార్డ్ ప్రదర్శన అనుసంధానించబడుతుంది.",
    footerNote: "గమనిక: ఈ అప్లికేషన్ డెమో ప్రయాణ సమాచారం కోసం మాత్రమే. లైవ్ టికెట్ బుకింగ్ లేదా రైలు లభ్యతను ఇది క్లెయిమ్ చేయదు.",
    statusOnline: "API ఆన్‌లైన్",
    statusOffline: "API ఆఫ్‌లైన్",
    statusChecking: "తనిఖీ చేస్తోంది..."
  },
  en: {
    // Header & Tagline
    tagline: "Voice-First Railway Journey Assistant",
    hackathonBadge: "Wispr Flow × Scaler India Runs on Voice Hackathon 2026",
    heroTitle: "Speak Your Destination. We'll Guide Your Journey.",
    heroSubtitle: "A voice-first railway travel companion tailored for Indian Railways passengers. Plan your journey smoothly in Telugu and English through natural voice conversation.",
    
    // Voice Console
    voiceConsoleTitle: "Voice Interaction Console",
    voiceConsoleSubtitle: "Tap & Speak • Telugu (te-IN) & English (en-IN)",
    localeLabel: "Recognition Locale: en-IN",
    statusIdle: "Click microphone to start voice journey",
    statusListening: "Listening... Please speak your travel details",
    statusSpeaking: "Speaking... (Playing audio response)",
    statusProcessing: "Processing...",
    statusError: "Voice error occurred",
    
    // Buttons
    btnStartListening: "Start Listening",
    btnStopListening: "Stop",
    btnRetryListening: "Retry",
    btnTestSpeak: "Test Voice (TTS)",
    btnBack: "Back",
    btnRestart: "Restart",
    btnCopy: "Copy",
    btnCopied: "Copied!",
    btnClear: "Clear",
    btnSendTurn: "🚀 Plan Journey",
    btnSubmitFallback: "Add",
    
    // Transcripts
    lblRecognizedTranscript: "Recognized Transcript:",
    placeholderListening: "Spoken words will appear here in real time...",
    wordCountSuffix: "words",
    
    // Fallback
    lblTypingFallback: "Experiencing background noise or mic issues? Type here:",
    fallbackPlaceholder: "e.g. Secunderabad to Apollo Hospital in Vizag",
    
    // Assistant Dialogue Box
    assistantTitle: "MargaFlow Assistant:",
    dialogueWelcome: "Hello! Where would you like to travel from and to? For example: 'Secunderabad to Visakhapatnam' or 'Rajahmundry to Apollo Hospital'.",
    lblOrigin: "Starting Station:",
    lblDestination: "Destination:",
    lblBranch: "Branch:",
    lblTrain: "Selected Train:",
    
    // TTS Status
    ttsChecking: "TTS: Checking...",
    ttsAvailable: "TTS: Telugu Voice Available",
    ttsFallback: "TTS: Telugu Voice Missing (Screen fallback ready)",
    ttsEnglish: "TTS: English Voice Available",
    
    // Sample Announcements
    sampleSpeech: "Welcome to MargaFlow Railway Journey Assistant. Which destination would you like to travel to?",
    sampleSpeechFallbackTitle: "System Announcement (Screen Fallback):",
    sampleSpeechFallbackMsg: "Welcome to MargaFlow Railway Journey Assistant. Spoken output displayed on screen.",
    
    // Errors
    errNotSupportedTitle: "Browser Speech Not Supported",
    errNotSupportedDesc: "Web Speech API is not supported in this browser. Please use Google Chrome, Microsoft Edge, or Brave. You can also use the text fallback box below.",
    errNotAllowedTitle: "Microphone Access Blocked",
    errNotAllowedDesc: "Microphone permission was denied. Please click the lock or camera/mic icon in your browser address bar to allow microphone access.",
    errNoSpeechTitle: "No Speech Detected",
    errNoSpeechDesc: "No audio was heard within timeout. Please speak closer to your microphone or click Retry.",
    errNetworkTitle: "Network Error",
    errNetworkDesc: "Browser speech recognition cloud service was unreachable. Please check your internet connectivity.",
    errGenericTitle: "Voice Recognition Error",
    errGenericDesc: "A speech recognition issue occurred. Please retry or use the typing fallback.",

    // Milestone 5: Last-Mile Guidance
    lblTransport: "Transport:",
    lblLastMileHeader: "Last-Mile Doorstep Guidance",
    btnOpenMaps: "Open Google Maps Directions",
    btnRepeatVoice: "Repeat Voice Instructions",

    // Foundation Card & Pillars
    foundationTitle: "Journey Understanding & Conversation Engine",
    foundationSubtitle: "Milestone 3: Rule-based Extraction, City Aliases & Ambiguity Clarification",
    foundationDescription: "MargaFlow journey engine is active. Extraction of origins and destinations in Telugu and English, disambiguation of Apollo Hospital branches, and stage-based conversation control are live.",
    lblBackend: "Backend Engine:",
    lblFrontend: "Conversation Endpoint:",
    lblLanguage: "Supported Aliases:",
    lblApiStatus: "API Health:",
    pillarsHeading: "MargaFlow Core Principles & Rules",
    p1Title: "Smart Disambiguation",
    p1Desc: "Never guesses ambiguous station or hospital branches (e.g., Apollo Hospitals). Always clarifies before recommending a route.",
    p2Title: "Local Execution & Zero API Keys",
    p2Desc: "Operates without paid API keys. Runs locally without cloud backend dependency. Browser Speech Recognition may require internet connectivity; Telugu TTS depends on device/browser voice availability; typing fallback is always available.",
    p3Title: "Touch & Typing Fallbacks",
    p3Desc: "Graceful fallbacks ensure seamless usability via typing or tapping whenever voice recognition is noisy or unavailable.",
    p4Title: "Last-Mile Directions",
    p4Desc: "Goes beyond the railway platform to provide actionable walking, auto, or metro directions to your exact destination.",
    alertTitle: "Next Milestone:",
    alertText: "Upon journey engine approval, Milestone 4 will integrate demo train schedules and journey cards.",
    footerNote: "Note: This application displays demo journey information. It does not invent live train bookings or fares.",
    statusOnline: "API Online",
    statusOffline: "API Offline",
    statusChecking: "Checking API..."
  }
};

// Global Conversation State
let currentLang = "te";
let conversationStage = "listen";
let journeyData = {};
let previousStage = null;

/**
 * Updates UI text elements according to the selected language.
 * @param {'te'|'en'} lang
 */
function setLanguage(lang) {
  if (!I18N[lang]) return;
  currentLang = lang;
  document.documentElement.lang = lang;

  // Sync with Voice Service
  if (window.voiceService) {
    window.voiceService.setLanguage(lang);
  }

  // Update button active states
  const btnTe = document.getElementById("btn-lang-te");
  const btnEn = document.getElementById("btn-lang-en");

  if (lang === "te") {
    btnTe.classList.add("active");
    btnTe.setAttribute("aria-pressed", "true");
    btnEn.classList.remove("active");
    btnEn.setAttribute("aria-pressed", "false");
  } else {
    btnEn.classList.add("active");
    btnEn.setAttribute("aria-pressed", "true");
    btnTe.classList.remove("active");
    btnTe.setAttribute("aria-pressed", "false");
  }

  // Update locale badge label
  const localeLabel = document.getElementById("label-voice-locale");
  if (localeLabel) {
    localeLabel.textContent = I18N[lang].localeLabel;
  }

  // Update stage badge
  updateStageBadge();

  // Update fallback input placeholder
  const fallbackInput = document.getElementById("input-text-fallback");
  if (fallbackInput) {
    fallbackInput.placeholder = I18N[lang].fallbackPlaceholder;
  }

  // Update all translatable elements with data-i18n attribute
  const elements = document.querySelectorAll("[data-i18n]");
  elements.forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (I18N[lang][key]) {
      el.textContent = I18N[lang][key];
    }
  });

  // Re-sync status label if currently idle
  const statusLabel = document.getElementById("voice-status-text");
  if (statusLabel && (!window.voiceService || window.voiceService.status === "idle")) {
    statusLabel.textContent = I18N[lang].statusIdle;
    statusLabel.className = "voice-status-text";
  }

  // Refresh TTS status badge text
  updateTTSBadge();

  // Save selection in localStorage
  try {
    localStorage.setItem("margaflow_lang", lang);
  } catch (e) {}
}

/**
 * Updates the Stage Badge in the console header.
 */
function updateStageBadge() {
  const badge = document.getElementById("label-stage-status");
  if (badge) {
    badge.textContent = `Stage: ${conversationStage}`;
  }
  const dialogueBadge = document.getElementById("dialogue-status-badge");
  if (dialogueBadge) {
    dialogueBadge.textContent = conversationStage.toUpperCase();
  }
}

/**
 * Updates the TTS Voice status pill based on system voice detection.
 */
function updateTTSBadge() {
  const badgeTts = document.getElementById("badge-tts-status");
  const labelTts = document.getElementById("label-tts-status");
  if (!badgeTts || !labelTts || !window.voiceService) return;

  if (currentLang === "te") {
    if (window.voiceService.teluguVoiceAvailable) {
      labelTts.textContent = I18N.te.ttsAvailable;
      badgeTts.className = "badge-pill badge-tts";
    } else {
      labelTts.textContent = I18N.te.ttsFallback;
      badgeTts.className = "badge-pill";
      badgeTts.style.backgroundColor = "#fef3c7";
      badgeTts.style.borderColor = "#fcd34d";
      badgeTts.style.color = "#92400e";
    }
  } else {
    if (window.voiceService.englishVoiceAvailable) {
      labelTts.textContent = I18N.en.ttsEnglish;
      badgeTts.className = "badge-pill badge-tts";
    } else {
      labelTts.textContent = "TTS: Standard Voice";
      badgeTts.className = "badge-pill badge-tts";
    }
  }
}

/**
 * Displays an alert banner in the voice console.
 */
function showVoiceAlert(type, title, message) {
  const banner = document.getElementById("voice-alert-banner");
  const symbol = document.getElementById("alert-symbol");
  const titleEl = document.getElementById("alert-title");
  const descEl = document.getElementById("alert-desc");

  if (!banner) return;

  banner.className = `voice-alert ${type === "error" ? "error" : type === "info" ? "info" : ""}`;
  symbol.textContent = type === "error" ? "🚫" : type === "info" ? "ℹ️" : "⚠️";
  titleEl.textContent = title;
  descEl.textContent = message;
  banner.classList.remove("hidden");
}

function hideVoiceAlert() {
  const banner = document.getElementById("voice-alert-banner");
  if (banner) banner.classList.add("hidden");
}

/**
 * Checks backend /health endpoint to verify API connectivity.
 */
async function checkBackendHealth() {
  const indicator = document.getElementById("status-indicator");
  const label = document.getElementById("status-label");
  const pill = document.getElementById("api-pill");

  try {
    const response = await fetch("/health");
    if (response.ok) {
      const data = await response.json();
      indicator.className = "status-indicator online";
      label.textContent = I18N[currentLang].statusOnline;
      if (pill) {
        pill.textContent = `${data.app} v${data.version} Online`;
        pill.className = "pill pill-success";
      }
    } else {
      throw new Error(`HTTP ${response.status}`);
    }
  } catch (error) {
    indicator.className = "status-indicator offline";
    label.textContent = I18N[currentLang].statusOffline;
    if (pill) {
      pill.textContent = "Offline";
      pill.className = "pill";
      pill.style.backgroundColor = "#fee2e2";
      pill.style.color = "#991b1b";
    }
  }
}

/**
 * Sends a turn to backend POST /api/turn and updates conversational state.
 * @param {string} text - Spoken or typed utterance
 * @param {string} [action] - 'confirm' | 'retry' | 'back' | 'restart'
 */
async function sendTurn(text, action = null) {
  const dialogueBubble = document.getElementById("dialogue-bubble-text");
  const optionsGroup = document.getElementById("dialogue-options-group");
  const journeyCard = document.getElementById("structured-journey-card");

  try {
    try {
      window.dispatchEvent(new CustomEvent("margaflow:voice-event", {
        detail: { eventName: "turn_sent", details: { text: text || "", action, stage: conversationStage } }
      }));
    } catch (_) {}

    const payload = {
      text: text || "",
      language: currentLang,
      stage: conversationStage,
      action: action,
      journey: journeyData,
      previous_stage: previousStage,
    };

    const response = await fetch("/api/turn", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();

    try {
      window.dispatchEvent(new CustomEvent("margaflow:voice-event", {
        detail: { eventName: "turn_response", details: { status: "200 OK", stage: data.stage, response: data.display_text } }
      }));
    } catch (_) {}

    // 1. Update State
    conversationStage = data.stage;
    previousStage = data.previous_stage;
    journeyData = data.journey || {};
    updateStageBadge();

    // 2. Update Display Bubble
    if (dialogueBubble) {
      dialogueBubble.textContent = data.display_text;
    }

    // 3. Speak Assistant Response
    if (window.voiceService && data.speech_text) {
      const speakRes = window.voiceService.speak(data.speech_text, currentLang);
      if (!speakRes.spoke && speakRes.reason === "telugu-voice-unavailable") {
        showVoiceAlert("info", I18N[currentLang].sampleSpeechFallbackTitle, data.display_text);
      }
    }

    // 4. Update Structured Journey Badges
    renderStructuredJourney(journeyData);

    // 5. Render Quick Options Pills
    renderOptions(data.options || []);

    // 6. Render Railway Journey Cards (Milestone 4)
    if (data.train_options && data.train_options.length > 0) {
      renderTrainCards(data.train_options);
    } else {
      const trainBox = document.getElementById("train-cards-container");
      if (trainBox) trainBox.classList.add("hidden");
    }

    // 7. Render Last-Mile Guidance (Milestone 5)
    if (data.last_mile) {
      renderLastMile(data.last_mile, data.stage);
    } else {
      const lastMileBox = document.getElementById("lastmile-container");
      if (lastMileBox) lastMileBox.classList.add("hidden");
    }

  } catch (e) {
    console.error("Turn processing error:", e);
    showVoiceAlert("error", I18N[currentLang].errGenericTitle, "Failed to connect to /api/turn. Please ensure backend is running.");
  }
}

/**
 * Renders the structured journey badge card (Origin -> Destination [Branch] [Train] [Transport]).
 */
function renderStructuredJourney(journey) {
  const card = document.getElementById("structured-journey-card");
  const origEl = document.getElementById("journey-val-origin");
  const destEl = document.getElementById("journey-val-destination");
  const branchItem = document.getElementById("journey-item-branch");
  const branchEl = document.getElementById("journey-val-branch");
  const trainItem = document.getElementById("journey-item-train");
  const trainEl = document.getElementById("journey-val-train");
  const transportItem = document.getElementById("journey-item-transport");
  const transportEl = document.getElementById("journey-val-transport");

  if (!card) return;

  const origin = journey.origin;
  const dest = journey.destination;

  if (origin || dest) {
    card.classList.remove("hidden");
    if (origEl) {
      origEl.textContent = origin
        ? (currentLang === "te" ? origin.name_te : origin.name_en)
        : "(...)";
    }
    if (destEl) {
      destEl.textContent = dest
        ? (currentLang === "te" ? dest.name_te : dest.name_en)
        : "(...)";
    }
    if (dest && (dest.branch_name_te || dest.branch_name_en)) {
      branchItem.style.display = "flex";
      branchEl.textContent = currentLang === "te" ? dest.branch_name_te : dest.branch_name_en;
    } else {
      branchItem.style.display = "none";
    }

    if (journey.selected_train) {
      if (trainItem) trainItem.style.display = "flex";
      if (trainEl) {
        const t = journey.selected_train;
        const tName = currentLang === "te" ? t.name_te : t.name_en;
        trainEl.textContent = `${tName} (#${t.train_number})`;
      }
    } else if (trainItem) {
      trainItem.style.display = "none";
    }

    if (journey.selected_transport) {
      if (transportItem) transportItem.style.display = "flex";
      if (transportEl) {
        const trans = journey.selected_transport;
        const transLabel = currentLang === "te"
          ? (trans === "auto" ? "ఆటో-రిక్షా" : (trans === "cab" ? "క్యాబ్" : "కాలినడక"))
          : (trans === "auto" ? "Auto-rickshaw" : (trans === "cab" ? "Cab / Taxi" : "Walking"));
        transportEl.textContent = transLabel;
      }
    } else if (transportItem) {
      transportItem.style.display = "none";
    }
  } else {
    card.classList.add("hidden");
    if (origEl) origEl.textContent = "--";
    if (destEl) destEl.textContent = "--";
    if (branchEl) branchEl.textContent = "--";
    if (trainEl) trainEl.textContent = "--";
    if (transportEl) transportEl.textContent = "--";
    if (branchItem) branchItem.style.display = "none";
    if (trainItem) trainItem.style.display = "none";
    if (transportItem) transportItem.style.display = "none";
  }
}

/**
 * Renders Railway Journey Cards (Milestone 4).
 * Explicitly displays prominent demo data disclaimer badge.
 */
function renderTrainCards(trains) {
  const container = document.getElementById("train-cards-container");
  if (!container) return;

  container.innerHTML = "";
  container.classList.remove("hidden");

  trains.forEach((t, idx) => {
    const card = document.createElement("div");
    card.className = "train-card";
    card.id = `train-card-${t.id}`;

    const optionNum = idx + 1;
    const optionLabel = currentLang === "te" ? `రైలు ఆప్షన్ ${optionNum}` : `Journey Option ${optionNum}`;
    const trainName = currentLang === "te" ? t.name_te : t.name_en;
    const origStation = currentLang === "te" ? t.origin_name_te : t.origin_name_en;
    const destStation = currentLang === "te" ? t.destination_name_te : t.destination_name_en;
    const disclaimer = currentLang === "te" ? t.demo_disclaimer_te : t.demo_disclaimer_en;
    const selectBtnText = currentLang === "te" ? "ఈ రైలును ఎంచుకోండి (Select)" : "Select This Train";

    card.innerHTML = `
      <div class="demo-data-badge" role="note">
        <span>⚠️</span>
        <strong>${disclaimer}</strong>
      </div>
      <div class="train-card-header">
        <div class="train-title-group">
          <span class="train-option-label">${optionLabel}</span>
          <h4 class="train-name">${trainName}</h4>
        </div>
        <span class="train-number-pill">#${t.train_number}</span>
      </div>
      <div class="train-schedule-grid">
        <div class="schedule-point">
          <span class="schedule-time">${t.departure_time}</span>
          <span class="schedule-station">${t.origin_code} • ${origStation}</span>
        </div>
        <div class="schedule-duration-col">
          <div class="duration-line">➔</div>
          <span class="duration-tag">${t.duration}</span>
        </div>
        <div class="schedule-point destination">
          <span class="schedule-time">${t.arrival_time}</span>
          <span class="schedule-station">${t.destination_code} • ${destStation}</span>
        </div>
      </div>
      <div class="train-card-footer">
        <span class="train-source-info">Source: ${t.data_source} • Status: ${t.data_status.toUpperCase()}</span>
        <button type="button" class="btn-select-train" data-train-id="${t.id}" aria-label="Select ${trainName}">
          ${selectBtnText}
        </button>
      </div>
    `;

    const selectBtn = card.querySelector(".btn-select-train");
    if (selectBtn) {
      selectBtn.addEventListener("click", () => {
        sendTurn(t.id, "select_train");
      });
    }

    container.appendChild(card);
  });
}

/**
 * Renders Last-Mile Guidance and Doorstep Assistance (Milestone 5).
 * Explicitly displays transport options, step-by-step directions,
 * and the explicit Google Maps directions button.
 */
function renderLastMile(lastMile, stage) {
  const container = document.getElementById("lastmile-container");
  if (!container) return;

  container.innerHTML = "";
  container.classList.remove("hidden");

  const card = document.createElement("div");
  card.className = "lastmile-card";
  card.id = "lastmile-guidance-card";

  const arrivalStn = currentLang === "te" ? lastMile.arrival_station_te : lastMile.arrival_station_en;
  const branchName = currentLang === "te" ? lastMile.destination_branch_te : lastMile.destination_branch_en;
  const disclaimer = currentLang === "te" ? lastMile.disclaimer_te : lastMile.disclaimer_en;

  if (stage === "guide") {
    // Mode Selection Stage
    const headerTitle = currentLang === "te" ? "తుది గమ్యస్థాన రవాణా ఎంపికలు (Last-Mile Choices)" : "Last-Mile Onward Transport Choices";
    const headerDesc = currentLang === "te"
      ? `విశాఖపట్నం రైల్వే స్టేషన్ నుండి మీ గమ్యస్థానం <strong>${branchName}</strong> చేరుకోవడానికి రవాణాను ఎంచుకోండి:`
      : `Choose your transport from Visakhapatnam Railway Station to <strong>${branchName}</strong>:`;

    let transportCardsHtml = "";
    (lastMile.transport_options || []).forEach((tOpt) => {
      const optId = tOpt.id;
      const optLabel = currentLang === "te" ? tOpt.label_te : tOpt.label_en;
      let icon = "🛺";
      let hintEn = "Follow station exit signage to designated auto stand";
      let hintTe = "కేటాయించిన ఆటో స్టాండ్ వైపు స్టేషన్ బోర్డులను అనుసరించండి";
      if (optId === "cab") {
        icon = "🚕";
        hintEn = "Follow station signage to designated taxi pickup area";
        hintTe = "కేటాయించిన ట్యాక్సీ పికప్ ప్రాంతం వైపు స్టేషన్ బోర్డులను అనుసరించండి";
      } else if (optId === "walking") {
        icon = "🚶";
        hintEn = "Light luggage only; follow pedestrian exit signage";
        hintTe = "తక్కువ లగేజ్ ఉన్నప్పుడు మాత్రమే; పాదచారుల నిష్క్రమణ బోర్డులను అనుసరించండి";
      }

      const selectBtnText = currentLang === "te" ? "ఈ రవాణాను ఎంచుకోండి (Select)" : "Select This Transport";

      transportCardsHtml += `
        <div class="transport-choice-card" id="transport-card-${optId}">
          <div class="transport-card-header">
            <span class="transport-icon">${icon}</span>
            <div class="transport-title-wrap">
              <h5 class="transport-title">${optLabel}</h5>
              <span class="transport-hint">${currentLang === "te" ? hintTe : hintEn}</span>
            </div>
          </div>
          <button type="button" class="btn-select-transport" data-transport="${optId}" aria-label="Select ${optLabel}">
            ${selectBtnText}
          </button>
        </div>
      `;
    });

    card.innerHTML = `
      <div class="lastmile-header">
        <span class="lastmile-badge">🏁 ${currentLang === "te" ? "చివరి మైలు సహాయం" : "LAST-MILE GUIDANCE"}</span>
        <h4 class="lastmile-title">${headerTitle}</h4>
        <p class="lastmile-desc">${headerDesc}</p>
        <div class="lastmile-route-summary">
          <span class="route-point">🚉 ${arrivalStn}</span>
          <span class="route-arrow">➔</span>
          <span class="route-point dest">🏥 ${branchName}</span>
        </div>
      </div>
      <div class="transport-choices-grid">
        ${transportCardsHtml}
      </div>
      <div class="lastmile-disclaimer-banner" role="note">
        <span>ℹ️</span>
        <small>${disclaimer}</small>
      </div>
    `;

    // Attach listeners
    card.querySelectorAll(".btn-select-transport").forEach((btn) => {
      btn.addEventListener("click", () => {
        const transMode = btn.getAttribute("data-transport");
        sendTurn(transMode, "select_transport");
      });
    });

  } else if (stage === "done") {
    // Mode Selected - Directions & Google Maps Stage
    const selectedMode = lastMile.selected_transport || "auto";
    let modeLabel = currentLang === "te" ? "ఆటో-రిక్షా" : "Auto-rickshaw";
    let modeIcon = "🛺";
    if (selectedMode === "cab") {
      modeLabel = currentLang === "te" ? "క్యాబ్ / ట్యాక్సీ" : "Cab / Taxi";
      modeIcon = "🚕";
    } else if (selectedMode === "walking") {
      modeLabel = currentLang === "te" ? "కాలినడక" : "Walking";
      modeIcon = "🚶";
    }

    const directionsList = lastMile.directions || [];
    let stepsHtml = "";
    directionsList.forEach((step, idx) => {
      stepsHtml += `
        <li class="direction-step">
          <span class="step-num">${idx + 1}</span>
          <span class="step-text">${step}</span>
        </li>
      `;
    });

    const openMapsLabel = currentLang === "te" ? "గూగుల్ మ్యాప్స్‌లో తెరవండి (Open Google Maps)" : "Open Google Maps Directions";
    const repeatLabel = currentLang === "te" ? "వాయిస్ సూచనలు మళ్ళీ వినండి (Repeat)" : "Repeat Voice Instructions";

    card.innerHTML = `
      <div class="lastmile-header done">
        <span class="lastmile-badge success">✅ ${currentLang === "te" ? "గమ్యస్థాన మార్గం సిద్ధం" : "DOORSTEP ROUTE READY"}</span>
        <h4 class="lastmile-title">${currentLang === "te" ? "దశలవారీ మార్గదర్శకాలు" : "Step-by-Step Directions"}</h4>
        <div class="lastmile-route-summary">
          <span class="route-point">🚉 ${arrivalStn}</span>
          <span class="route-arrow">➔</span>
          <span class="route-point dest">🏥 ${branchName}</span>
          <span class="route-mode-pill">${modeIcon} ${modeLabel}</span>
        </div>
        ${lastMile.maps_destination ? `
          <div class="lastmile-dest-address" style="margin-top: 0.5rem; font-size: 0.82rem; color: #475569; background: #f8fafc; padding: 0.4rem 0.65rem; border-radius: 4px; border: 1px solid #e2e8f0;">
            📍 <strong>${currentLang === "te" ? "నిర్ధారించిన చిరునామా" : "Verified Address"}:</strong> ${lastMile.maps_destination}
          </div>
        ` : ""}
      </div>

      <ol class="directions-steps-list">
        ${stepsHtml}
      </ol>

      <div class="lastmile-disclaimer-banner" role="note">
        <span>⚠️</span>
        <small>${disclaimer}</small>
      </div>

      <div class="lastmile-actions-row">
        ${lastMile.maps_url ? `
          <a href="${lastMile.maps_url}" 
             target="_blank" 
             rel="noopener noreferrer" 
             class="btn-open-maps" 
             id="btn-open-google-maps"
             aria-label="${openMapsLabel}">
            <span class="btn-maps-icon">🗺️</span> ${openMapsLabel}
          </a>
        ` : ""}
        <button type="button" class="btn-repeat-directions" id="btn-repeat-directions" aria-label="${repeatLabel}">
          <span class="btn-repeat-icon">🔊</span> ${repeatLabel}
        </button>
      </div>
    `;

    // Attach repeat handler
    const repeatBtn = card.querySelector("#btn-repeat-directions");
    if (repeatBtn) {
      repeatBtn.addEventListener("click", () => {
        sendTurn("repeat", "repeat");
      });
    }
  }

  container.appendChild(card);
}

/**
 * Renders interactive choice buttons (e.g. Arilova vs Ram Nagar, Transport, Confirm, Back, Repeat).
 */
function renderOptions(options) {
  const group = document.getElementById("dialogue-options-group");
  if (!group) return;

  group.innerHTML = "";

  options.forEach((opt) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "dialogue-opt-btn";
    btn.textContent = currentLang === "te" ? opt.label_te : opt.label_en;
    btn.addEventListener("click", () => {
      // User tapped an option pill
      let action = null;
      if (opt.id === "confirm_yes") action = "confirm";
      else if (opt.id === "confirm_retry" || opt.id === "btn_retry") action = "retry";
      else if (opt.id === "confirm_back" || opt.id === "guide_back" || opt.id === "done_back") action = "back";
      else if (opt.id === "guide_repeat" || opt.id === "done_repeat") action = "repeat";
      else if (opt.id === "btn_plan_supported") action = "plan_supported";
      else if (opt.id === "btn_restart") action = "restart";
      else if (opt.id.startsWith("transport_")) action = "select_transport";
      sendTurn(opt.value, action);
    });
    group.appendChild(btn);
  });
}

/**
 * Updates the transcript view with interim and final speech chunks.
 */
function updateTranscriptView(interim, final) {
  const finalEl = document.getElementById("transcript-final");
  const interimEl = document.getElementById("transcript-interim");
  const countEl = document.getElementById("transcript-count");

  if (finalEl) finalEl.textContent = final;

  if (interimEl) {
    if (!final && !interim) {
      interimEl.textContent = I18N[currentLang].placeholderListening;
      interimEl.style.fontStyle = "italic";
    } else {
      interimEl.textContent = interim;
      interimEl.style.fontStyle = interim ? "italic" : "normal";
    }
  }

  // Word count calculation
  const totalWords = (final + " " + interim).trim().split(/\s+/).filter(Boolean).length;
  if (countEl) {
    countEl.textContent = `${totalWords} ${I18N[currentLang].wordCountSuffix}`;
  }
}

/**
 * Sets up Voice Service Event Listeners and Button Handlers.
 */
function setupVoiceInteraction() {
  const vs = window.voiceService;
  if (!vs) return;

  const btnMic = document.getElementById("btn-mic-main");
  const btnStart = document.getElementById("btn-voice-start");
  const btnStop = document.getElementById("btn-voice-stop");
  const btnRetry = document.getElementById("btn-voice-retry");
  const btnBack = document.getElementById("btn-voice-back");
  const btnRestart = document.getElementById("btn-voice-restart");
  const btnTestSpeak = document.getElementById("btn-voice-test-speak");
  const btnDismissAlert = document.getElementById("btn-dismiss-alert");
  const btnCopy = document.getElementById("btn-copy-transcript");
  const btnClear = document.getElementById("btn-clear-transcript");
  const btnSendTurn = document.getElementById("btn-send-turn");
  const btnFallbackAdd = document.getElementById("btn-submit-fallback");
  const fallbackInput = document.getElementById("input-text-fallback");
  const statusLabel = document.getElementById("voice-status-text");
  const soundwaveBars = document.getElementById("sound-wave-bars");

  // 1. Hook up Voice Service Status Changes
  vs.onStatusChange = (status) => {
    console.log("[MargaFlow UI] onStatusChange:", status);
    if (status === "listening") {
      hideVoiceAlert();
      btnMic.classList.add("listening");
      btnMic.classList.remove("speaking");
      btnMic.setAttribute("aria-pressed", "true");
      soundwaveBars.classList.add("active");
      statusLabel.textContent = I18N[currentLang].statusListening;
      statusLabel.className = "voice-status-text listening";
      btnStart.disabled = true;
      btnStop.disabled = false;
    } else if (status === "processing") {
      btnMic.classList.remove("listening");
      statusLabel.textContent = I18N[currentLang].statusProcessing;
      statusLabel.className = "voice-status-text";
      btnStart.disabled = true;
      btnStop.disabled = true;
    } else if (status === "speaking") {
      btnMic.classList.add("speaking");
      btnMic.classList.remove("listening");
      soundwaveBars.classList.add("active");
      statusLabel.textContent = I18N[currentLang].statusSpeaking;
      statusLabel.className = "voice-status-text speaking";
      btnStart.disabled = true;
      btnStop.disabled = false;
    } else {
      btnMic.classList.remove("listening", "speaking");
      btnMic.setAttribute("aria-pressed", "false");
      soundwaveBars.classList.remove("active");
      statusLabel.textContent = I18N[currentLang].statusIdle;
      statusLabel.className = "voice-status-text";
      btnStart.disabled = false;
      btnStop.disabled = true;
    }
  };

  // 2. Hook up Transcript Updates
  vs.onTranscriptUpdate = ({ interim, final }) => {
    updateTranscriptView(interim, final);
  };

  // 3. Auto-Submit finalized speech directly into the MargaFlow conversation engine
  vs.onSpeechFinalized = (spokenUtterance) => {
    console.log("[MargaFlow UI] Speech auto-finalized. Forwarding directly to POST /api/turn:", spokenUtterance);
    if (spokenUtterance && spokenUtterance.trim()) {
      sendTurn(spokenUtterance.trim());
    }
  };

  // 4. Hook up Recognition Errors
  vs.onError = (errorKey, errorDetails = "") => {
    console.error("[MargaFlow UI] Voice recognition error reported:", errorKey, errorDetails);
    let title = I18N[currentLang].errGenericTitle;
    let desc = I18N[currentLang].errGenericDesc;

    if (errorKey === "not-supported") {
      title = I18N[currentLang].errNotSupportedTitle;
      desc = I18N[currentLang].errNotSupportedDesc;
    } else if (errorKey === "not-allowed") {
      title = I18N[currentLang].errNotAllowedTitle;
      desc = I18N[currentLang].errNotAllowedDesc;
    } else if (errorKey === "no-speech") {
      title = I18N[currentLang].errNoSpeechTitle;
      desc = I18N[currentLang].errNoSpeechDesc;
    } else if (errorKey === "network") {
      title = I18N[currentLang].errNetworkTitle;
      desc = I18N[currentLang].errNetworkDesc;
    } else if (errorKey === "start-failed") {
      title = "Microphone Start Failed";
      desc = errorDetails || "Browser could not initialize microphone speech recognition.";
    }

    if (errorDetails && errorKey !== "start-failed" && errorKey !== "no-speech") {
      desc += ` [${errorDetails}]`;
    }

    showVoiceAlert("error", title, desc);
    statusLabel.textContent = `${title} (${errorKey})`;
    statusLabel.className = "voice-status-text error";
    btnStart.disabled = false;
    btnStop.disabled = true;
    btnMic.classList.remove("listening", "speaking");
    soundwaveBars.classList.remove("active");
  };

  // 5. Hook up Voice Info Discovery Update
  vs.onVoiceInfoUpdate = () => {
    updateTTSBadge();
  };

  // 6. Button Interactions
  // Main Mic Button: Toggles Listening
  if (btnMic) {
    btnMic.addEventListener("click", () => {
      console.log("[MargaFlow UI] #btn-mic-main clicked. vs.status is:", vs.status);
      if (vs.status === "listening") {
        vs.stopListening();
      } else {
        hideVoiceAlert();
        vs.startListening();
      }
    });
  }

  // Start Button
  if (btnStart) {
    btnStart.addEventListener("click", () => {
      console.log("[MargaFlow UI] #btn-voice-start clicked.");
      hideVoiceAlert();
      vs.startListening();
    });
  }

  // Stop Button
  if (btnStop) {
    btnStop.addEventListener("click", () => {
      console.log("[MargaFlow UI] #btn-voice-stop clicked.");
      vs.stopListening();
      vs.stopSpeaking();
    });
  }

  // Retry Button
  if (btnRetry) {
    btnRetry.addEventListener("click", () => {
      hideVoiceAlert();
      vs.retry();
      sendTurn("", "retry");
    });
  }

  // Back Button
  if (btnBack) {
    btnBack.addEventListener("click", () => {
      hideVoiceAlert();
      sendTurn("", "back");
    });
  }

  // Restart Button
  if (btnRestart) {
    btnRestart.addEventListener("click", () => {
      hideVoiceAlert();
      vs.clearTranscript();
      sendTurn("", "restart");
    });
  }

  // Plan / Send Turn Button
  if (btnSendTurn) {
    btnSendTurn.addEventListener("click", () => {
      const full = (vs.finalTranscript + " " + vs.interimTranscript).trim();
      if (full) {
        sendTurn(full);
      }
    });
  }

  // Test Speech Synthesis Button
  if (btnTestSpeak) {
    btnTestSpeak.addEventListener("click", () => {
      hideVoiceAlert();
      const phrase = I18N[currentLang].sampleSpeech;
      const res = vs.speak(phrase, currentLang);
      if (!res.spoke && res.reason === "telugu-voice-unavailable") {
        showVoiceAlert("info", I18N[currentLang].sampleSpeechFallbackTitle, I18N[currentLang].sampleSpeechFallbackMsg);
      }
    });
  }

  // Dismiss Alert Button
  if (btnDismissAlert) {
    btnDismissAlert.addEventListener("click", () => {
      hideVoiceAlert();
    });
  }

  // Copy Transcript Button
  if (btnCopy) {
    btnCopy.addEventListener("click", async () => {
      const fullText = (vs.finalTranscript + " " + vs.interimTranscript).trim();
      if (!fullText) return;
      try {
        await navigator.clipboard.writeText(fullText);
        const originalText = btnCopy.textContent;
        btnCopy.textContent = I18N[currentLang].btnCopied;
        setTimeout(() => {
          btnCopy.textContent = originalText;
        }, 1800);
      } catch (e) {
        console.warn("Clipboard copy failed:", e);
      }
    });
  }

  // Clear Transcript Button
  if (btnClear) {
    btnClear.addEventListener("click", () => {
      vs.clearTranscript();
    });
  }

  // Fallback Typing Input Addition
  const handleFallbackSubmit = () => {
    const val = fallbackInput.value.trim();
    if (!val) return;
    vs.finalTranscript += (vs.finalTranscript ? " " : "") + val;
    updateTranscriptView(vs.interimTranscript, vs.finalTranscript);
    fallbackInput.value = "";
    // Automatically submit to journey engine
    sendTurn(val);
  };

  if (btnFallbackAdd) {
    btnFallbackAdd.addEventListener("click", handleFallbackSubmit);
  }

  if (fallbackInput) {
    fallbackInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        handleFallbackSubmit();
      }
    });
  }

  // Initial check for speech recognition support
  if (!vs.hasSpeechRecognition) {
    showVoiceAlert("warn", I18N[currentLang].errNotSupportedTitle, I18N[currentLang].errNotSupportedDesc);
  }
}

/**
 * Sets up the Real-Time Speech Recognition Diagnostic Panel.
 */
function setupDiagnosticPanel() {
  const panel = document.getElementById("voice-diagnostic-panel");
  if (!panel) return;

  const vs = window.voiceService;
  const valStatus = document.getElementById("diag-val-status");
  const valLocale = document.getElementById("diag-val-locale");
  const valContinuous = document.getElementById("diag-val-continuous");
  const valTranscriptStatus = document.getElementById("diag-val-transcript-status");
  const rawTranscriptBox = document.getElementById("diag-raw-transcript");
  const terminal = document.getElementById("diag-log-terminal");
  const btnClear = document.getElementById("btn-diag-clear");
  const btnCopy = document.getElementById("btn-diag-copy");
  const btnSetTe = document.getElementById("btn-diag-set-te");
  const btnSetEn = document.getElementById("btn-diag-set-en");
  const btnToggleCont = document.getElementById("btn-diag-toggle-continuous");
  const btnTestHwMic = document.getElementById("btn-test-hw-mic");
  const hwMeterBar = document.getElementById("hw-meter-bar");
  const hwMeterStatus = document.getElementById("hw-meter-status");

  let logLines = [];

  function appendLog(lineText, type = "info") {
    const timeStr = new Date().toISOString().substring(11, 23);
    const lineObj = `[${timeStr}] ${lineText}`;
    logLines.push(lineObj);
    if (terminal) {
      const lineDiv = document.createElement("div");
      lineDiv.className = `diag-log-line ${type}`;
      lineDiv.textContent = lineObj;
      terminal.appendChild(lineDiv);
      terminal.scrollTop = terminal.scrollHeight;
    }
  }

  function setEventLed(eventId, state, metaText = "") {
    const node = document.getElementById(`event-node-${eventId}`);
    const led = document.getElementById(`led-${eventId}`);
    const meta = document.getElementById(`meta-${eventId}`);
    if (!node || !led) return;

    node.classList.remove("fired", "error");
    led.className = `event-led ${state}`;

    if (state === "green") {
      node.classList.add("fired");
      led.textContent = "●";
    } else if (state === "amber") {
      led.textContent = "●";
    } else if (state === "red") {
      node.classList.add("error");
      led.textContent = "✖";
    } else {
      led.textContent = "●";
    }

    if (meta && metaText) {
      meta.textContent = metaText;
    }
  }

  function resetEventChecklist() {
    const eventIds = [
      "mic_clicked", "instance_created", "start_called", "onstart",
      "onaudiostart", "onsoundstart", "onspeechstart", "onresult",
      "onspeechend", "onerror", "onend"
    ];
    eventIds.forEach(id => {
      setEventLed(id, "gray", id === "onerror" ? "None" : "Waiting");
    });
  }

  function updateMetrics() {
    if (vs && valStatus) {
      valStatus.textContent = vs.status.toUpperCase();
      valStatus.className = `diag-metric-val pill pill-${vs.status}`;
    }
    if (vs && valLocale) {
      valLocale.textContent = vs.getLocale();
      if (btnSetTe && btnSetEn) {
        btnSetTe.classList.toggle("active", vs.currentLanguage === "te");
        btnSetEn.classList.toggle("active", vs.currentLanguage === "en");
      }
    }
    if (vs && valContinuous) {
      valContinuous.textContent = vs.continuousMode ? "continuous: true (Dictation)" : "continuous: false (Turn)";
    }
  }

  // Handle Diagnostic Events from VoiceService
  function handleDiagEvent(eventData) {
    const name = eventData.eventName;
    const time = eventData.timeStr || new Date().toISOString().substring(11, 23);
    const details = eventData.details || {};

    updateMetrics();

    switch (name) {
      case "mic_clicked":
        setEventLed("mic_clicked", "green", time);
        appendLog(`[MIC_CLICK] Mic button pressed (Locale: ${eventData.locale || "unknown"})`, "click");
        break;

      case "instance_created":
        setEventLed("instance_created", "green", time);
        appendLog(`[INSTANCE] new ${details.className || "SpeechRecognition"}() instantiated (lang: ${details.lang}, continuous: ${details.continuous})`, "start");
        break;

      case "start_called":
        setEventLed("start_called", "green", time);
        appendLog(`[START] rec.start() invoked (lang: ${details.locale}, continuous: ${details.continuous})`, "start");
        break;

      case "start_success":
        appendLog(`[START_OK] rec.start() returned cleanly without exception`, "start");
        break;

      case "start_failed":
        setEventLed("start_called", "red", "Sync Error");
        appendLog(`[START_EXCEPTION] ${details.error}: ${details.message}`, "error");
        break;

      case "onstart":
        setEventLed("onstart", "green", time);
        appendLog(`[ONSTART] Browser connected to Google Cloud Speech recognizer`, "start");
        break;

      case "onaudiostart":
        setEventLed("onaudiostart", "green", time);
        appendLog(`[ONAUDIOSTART] Microphone hardware audio capture is live`, "start");
        break;

      case "onsoundstart":
        setEventLed("onsoundstart", "green", time);
        appendLog(`[ONSOUNDSTART] Audio sound activity detected in microphone stream`, "start");
        break;

      case "onspeechstart":
        setEventLed("onspeechstart", "green", time);
        appendLog(`[ONSPEECHSTART] Voice Activity Detector (VAD) identified human speech`, "result");
        break;

      case "onresult":
        const transcriptText = details.final || details.chunk || "";
        const isFinal = details.isFinal;
        setEventLed("onresult", "green", isFinal ? `Final (${time})` : `Interim (${time})`);
        if (rawTranscriptBox) {
          rawTranscriptBox.textContent = `"${transcriptText}" [${isFinal ? "FINAL" : "INTERIM"} | conf: ${details.confidence || 0}]`;
        }
        if (valTranscriptStatus) {
          valTranscriptStatus.textContent = `YES (${transcriptText.length} chars)`;
          valTranscriptStatus.className = "diag-metric-val pill pill-success";
        }
        appendLog(`[ONRESULT] [${isFinal ? "FINAL" : "INTERIM"}] "${transcriptText}" (conf: ${details.confidence || 0})`, "result");
        break;

      case "onspeechend":
        setEventLed("onspeechend", "green", time);
        appendLog(`[ONSPEECHEND] Human speech ceased / pause detected`, "info");
        break;

      case "onsoundend":
        appendLog(`[ONSOUNDEND] Sound dropped below audio threshold`, "info");
        break;

      case "onaudioend":
        appendLog(`[ONAUDIOEND] Microphone audio capture pipeline closed`, "end");
        break;

      case "onerror":
        const errCode = details.error || "unknown";
        const errMsg = details.message || "";
        setEventLed("onerror", "red", `${errCode} (${time})`);
        appendLog(`[ONERROR] Error: "${errCode}" - ${errMsg}`, "error");
        if (errCode === "no-speech") {
          appendLog(`[ONERROR NOTE] 'no-speech' indicates Google Cloud Speech received silence or did not recognize speech within timeout. Test hardware mic below.`, "error");
        }
        break;

      case "onend":
        setEventLed("onend", "green", time);
        appendLog(`[ONEND] Recognition session disconnected cleanly`, "end");
        break;

      case "speech_finalized":
        appendLog(`[FINALIZED] Dispatching recognized utterance to journey engine: "${details.utterance}"`, "turn");
        break;

      case "mode_changed":
        appendLog(`[CONFIG] Recognition mode changed: continuous = ${details.continuous}`, "info");
        break;

      case "turn_sent":
        appendLog(`[API_REQ] POST /api/turn sent with: "${details.text || ""}" (action: ${details.action || "none"})`, "turn");
        break;

      case "turn_response":
        appendLog(`[API_RES] POST /api/turn 200 OK (Stage: "${details.stage}"): "${details.response || ""}"`, "turn");
        break;

      case "turn_error":
        appendLog(`[API_ERR] POST /api/turn failed: ${details.error}`, "error");
        break;

      default:
        appendLog(`[EVENT] ${name}: ${JSON.stringify(details)}`, "info");
    }
  }

  // Register single central listener on Window
  window.addEventListener("margaflow:voice-event", (e) => {
    if (e.detail) handleDiagEvent(e.detail);
  });
  updateMetrics();

  // Buttons
  if (btnClear) {
    btnClear.addEventListener("click", () => {
      if (terminal) terminal.innerHTML = "";
      logLines = [];
      resetEventChecklist();
      if (rawTranscriptBox) rawTranscriptBox.textContent = "<No speech transcript received yet>";
      if (valTranscriptStatus) {
        valTranscriptStatus.textContent = "NO (0 chars)";
        valTranscriptStatus.className = "diag-metric-val pill pill-danger";
      }
      appendLog("Diagnostic logs cleared. Ready for next test.");
    });
  }

  if (btnCopy) {
    btnCopy.addEventListener("click", () => {
      const report = logLines.join("\n");
      navigator.clipboard.writeText(report).then(() => {
        btnCopy.textContent = "Copied!";
        setTimeout(() => { btnCopy.textContent = "Copy Diagnostic Report"; }, 2000);
      }).catch(() => {
        alert("Could not access clipboard. Log content:\n\n" + report);
      });
    });
  }

  if (btnSetTe) {
    btnSetTe.addEventListener("click", () => {
      setLanguage("te");
      updateMetrics();
      appendLog("Locale switched to Telugu (te-IN)");
    });
  }

  if (btnSetEn) {
    btnSetEn.addEventListener("click", () => {
      setLanguage("en");
      updateMetrics();
      appendLog("Locale switched to English (en-IN)");
    });
  }

  if (btnToggleCont) {
    btnToggleCont.addEventListener("click", () => {
      if (!vs) return;
      vs.setContinuous(!vs.continuousMode);
      updateMetrics();
    });
  }

  // Hardware Mic RMS Sound Meter Test (Isolated 5-second test)
  if (btnTestHwMic) {
    btnTestHwMic.addEventListener("click", async () => {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        hwMeterStatus.textContent = "❌ getUserMedia not supported in this browser.";
        return;
      }

      btnTestHwMic.disabled = true;
      btnTestHwMic.textContent = "Testing Mic (5s)... Speak now!";
      hwMeterStatus.textContent = "Listening to raw microphone input for 5 seconds...";
      appendLog("[HW_TEST] Requesting raw getUserMedia stream to test audio levels...");

      let stream = null;
      let audioCtx = null;
      let peakRms = 0;
      let sampleCount = 0;

      try {
        stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const track = stream.getAudioTracks()[0];
        appendLog(`[HW_TEST] Active microphone track: "${track.label}" (enabled: ${track.enabled})`, "start");

        if (navigator.mediaDevices.enumerateDevices) {
          try {
            const devices = await navigator.mediaDevices.enumerateDevices();
            const mics = devices.filter(d => d.kind === "audioinput");
            appendLog(`[HW_DEVICES] Chrome detected ${mics.length} mic(s): ` + mics.map(m => `"${m.label || 'Default'}"`).join(", "), "info");
          } catch (_) {}
        }

        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const source = audioCtx.createMediaStreamSource(stream);
        const analyser = audioCtx.createAnalyser();
        analyser.fftSize = 512;
        source.connect(analyser);

        const dataArray = new Uint8Array(analyser.fftSize);
        const startTime = Date.now();

        const meterInterval = setInterval(() => {
          if (Date.now() - startTime > 5000) {
            clearInterval(meterInterval);
            // Cleanup
            stream.getTracks().forEach(t => t.stop());
            if (audioCtx.state !== "closed") audioCtx.close();
            btnTestHwMic.disabled = false;
            btnTestHwMic.textContent = "🎙️ Test Raw Mic Hardware Signal (5s)";

            if (peakRms > 0.005) {
              const peakDb = (20 * Math.log10(peakRms)).toFixed(1);
              hwMeterStatus.textContent = `🟢 AUDIO RECEIVED! Peak Volume: ${(peakRms * 100).toFixed(1)}% (${peakDb} dB). Hardware mic is actively delivering audio to Chrome!`;
              appendLog(`[HW_TEST] Result: ACTIVE AUDIO DETECTED (Peak RMS: ${(peakRms * 100).toFixed(1)}%, Peak dB: ${peakDb} dB)`, "result");
            } else {
              hwMeterStatus.textContent = `🔴 ZERO AUDIO DETECTED (-Infinity dB). Your Windows microphone is silent or muted in Windows Sound Settings / chrome://settings/content/microphone.`;
              appendLog(`[HW_TEST] Result: ZERO AUDIO DETECTED. Microphone is silent or muted.`, "error");
            }
            hwMeterBar.style.width = "0%";
            return;
          }

          analyser.getByteTimeDomainData(dataArray);
          let sumSquares = 0;
          for (let i = 0; i < dataArray.length; i++) {
            const normalized = (dataArray[i] - 128) / 128;
            sumSquares += normalized * normalized;
          }
          const rms = Math.sqrt(sumSquares / dataArray.length);
          if (rms > peakRms) peakRms = rms;
          sampleCount++;

          const percent = Math.min(100, Math.round(rms * 250));
          hwMeterBar.style.width = `${percent}%`;
          hwMeterStatus.textContent = `Live RMS Volume: ${(rms * 100).toFixed(1)}% | Peak: ${(peakRms * 100).toFixed(1)}%`;
        }, 50);

      } catch (err) {
        btnTestHwMic.disabled = false;
        btnTestHwMic.textContent = "🎙️ Test Raw Mic Hardware Signal (5s)";
        hwMeterStatus.textContent = `❌ Microphone Access Error: ${err.name} - ${err.message}`;
        appendLog(`[HW_TEST] Error accessing microphone: ${err.name} - ${err.message}`, "error");
      }
    });
  }
}

// Initialize on DOM Ready
document.addEventListener("DOMContentLoaded", () => {
  const btnTe = document.getElementById("btn-lang-te");
  const btnEn = document.getElementById("btn-lang-en");

  if (btnTe) btnTe.addEventListener("click", () => setLanguage("te"));
  if (btnEn) btnEn.addEventListener("click", () => setLanguage("en"));

  let savedLang = "te";
  try {
    savedLang = localStorage.getItem("margaflow_lang") || "te";
  } catch (e) {}

  setLanguage(savedLang);
  setupVoiceInteraction();
  setupDiagnosticPanel();
  checkBackendHealth();
});
