/**
 * MargaFlow Voice Service
 * Integrates Web Speech Recognition API and Speech Synthesis API
 * Supports Telugu ('te-IN') and English ('en-IN')
 * Built for Wispr Flow x Scaler India Runs on Voice Hackathon 2026
 */

class VoiceService {
  constructor() {
    this.SpeechRecognitionClass = window.SpeechRecognition || window.webkitSpeechRecognition;
    this.hasSpeechRecognition = Boolean(this.SpeechRecognitionClass);
    this.hasSpeechSynthesis = "speechSynthesis" in window;

    this.recognition = null;
    this.currentLanguage = "te"; // 'te' or 'en'
    this.continuousMode = false; // default false for conversational turn-taking, toggleable to true
    this.status = "idle"; // 'idle' | 'listening' | 'processing' | 'speaking' | 'error'
    this.interimTranscript = "";
    this.finalTranscript = "";
    this.isManuallyAborted = false;
    this.hasReceivedSpeech = false;
    this.lastProcessedText = "";

    // Debounce timer: if user speaks and stops, auto-stop after silence threshold
    this.speechEndTimer = null;
    this.speechSilenceThresholdMs = 1400;

    // Available Voices cache
    this.cachedVoices = [];
    this.teluguVoiceAvailable = false;
    this.englishVoiceAvailable = false;

    // Event Callbacks
    this.onStatusChange = null;
    this.onTranscriptUpdate = null;
    this.onError = null;
    this.onVoiceInfoUpdate = null;
    this.onSpeechFinalized = null;
    this.onLifecycleEvent = null;
    this.onDiagnosticEvent = null;

    console.log(`[MargaFlow Voice] Initialized VoiceService. SpeechRecognition: ${this.hasSpeechRecognition}, SpeechSynthesis: ${this.hasSpeechSynthesis}`);

    if (this.hasSpeechSynthesis) {
      this.initSynthesis();
    }
  }

  /**
   * Returns current active speech recognition locale (e.g. 'te-IN' or 'en-IN').
   */
  getLocale() {
    return this.currentLanguage === "te" ? "te-IN" : "en-IN";
  }

  /**
   * Sets continuous recognition mode (true for dictation, false for conversational turn).
   */
  setContinuous(isContinuous) {
    this.continuousMode = Boolean(isContinuous);
    this.logEvent("mode_changed", { continuous: this.continuousMode });
  }

  /**
   * Helper to format log messages with high-resolution timestamps and dispatch diagnostic events.
   */
  logEvent(eventName, details = {}) {
    const timestamp = Date.now();
    const timeStr = `${performance.now().toFixed(1)}ms`;
    const payload = {
      eventName,
      timestamp,
      timeStr,
      details,
      status: this.status,
      locale: this.getLocale(),
      continuous: this.continuousMode,
      accumulatedFinal: this.finalTranscript,
      accumulatedInterim: this.interimTranscript
    };

    console.log(`[MargaFlow Voice Lifecycle @ ${timeStr}] ${eventName}`, details);

    if (this.onLifecycleEvent) {
      try { this.onLifecycleEvent(eventName, details); } catch (_) {}
    }
    try {
      window.dispatchEvent(new CustomEvent("margaflow:voice-event", { detail: payload }));
    } catch (_) {}
  }

  /**
   * Returns accumulated final + interim transcript string.
   */
  getFullTranscript() {
    return (this.finalTranscript + " " + this.interimTranscript).trim();
  }

  /**
   * Creates and configures a fresh SpeechRecognition instance.
   * Attaches all 11 lifecycle event handlers before returning.
   */
  createRecognitionInstance() {
    if (!this.hasSpeechRecognition) return null;

    // Gracefully clean up any previous recognition instance
    if (this.recognition) {
      try {
        this.recognition.onstart = null;
        this.recognition.onaudiostart = null;
        this.recognition.onsoundstart = null;
        this.recognition.onspeechstart = null;
        this.recognition.onresult = null;
        this.recognition.onspeechend = null;
        this.recognition.onsoundend = null;
        this.recognition.onaudioend = null;
        this.recognition.onnomatch = null;
        this.recognition.onerror = null;
        this.recognition.onend = null;
        this.recognition.abort();
      } catch (e) {
        // Safe ignore
      }
      this.recognition = null;
    }

    const rec = new this.SpeechRecognitionClass();
    rec.continuous = this.continuousMode;
    rec.interimResults = true;
    rec.maxAlternatives = 1;
    rec.lang = this.getLocale();

    this.logEvent("instance_created", {
      className: this.SpeechRecognitionClass.name,
      lang: rec.lang,
      continuous: rec.continuous,
    });

    // 1. onstart: Service connected and listening
    rec.onstart = () => {
      this.logEvent("onstart", { lang: rec.lang, continuous: rec.continuous });
      this.status = "listening";
      this.isManuallyAborted = false;
      if (this.onStatusChange) {
        this.onStatusChange("listening");
      }
    };

    // 2. onaudiostart: Browser has started capturing audio
    rec.onaudiostart = () => {
      this.logEvent("onaudiostart", { info: "Microphone hardware audio capture started" });
    };

    // 3. onsoundstart: Sound activity detected in audio stream
    rec.onsoundstart = () => {
      this.logEvent("onsoundstart", { info: "Sound detected in microphone stream" });
    };

    // 4. onspeechstart: Human speech recognized by VAD
    rec.onspeechstart = () => {
      this.hasReceivedSpeech = true;
      this.clearSpeechEndTimer();
      this.logEvent("onspeechstart", { info: "Human speech recognized by VAD" });
    };

    // 5. onresult: Speech hypothesis received
    rec.onresult = (event) => {
      let interim = "";
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        const item = event.results[i];
        const transcriptChunk = item[0].transcript;
        const confidence = item[0].confidence;

        if (item.isFinal) {
          this.finalTranscript += (this.finalTranscript ? " " : "") + transcriptChunk.trim();
          this.logEvent("onresult", { isFinal: true, chunk: transcriptChunk, confidence, final: this.finalTranscript });
          this.logEvent("onresult [FINAL]", { chunk: transcriptChunk, confidence, final: this.finalTranscript });
        } else {
          interim += transcriptChunk;
          this.logEvent("onresult", { isFinal: false, chunk: transcriptChunk, confidence, interim });
          this.logEvent("onresult [INTERIM]", { chunk: transcriptChunk, confidence });
        }
      }

      this.interimTranscript = interim;
      this.hasReceivedSpeech = true;

      if (this.onTranscriptUpdate) {
        this.onTranscriptUpdate({
          interim: this.interimTranscript,
          final: this.finalTranscript,
        });
      }

      // Schedule auto-stop when speech has been heard and pauses
      this.scheduleSpeechEndAutoSubmit();
    };

    // 6. onspeechend: Speech input stopped
    rec.onspeechend = () => {
      this.logEvent("onspeechend", { info: "Speech input ceased" });
      this.scheduleSpeechEndAutoSubmit(800);
    };

    // 7. onsoundend: Sound stopped
    rec.onsoundend = () => {
      this.logEvent("onsoundend", { info: "Sound dropped below threshold" });
    };

    // 8. onaudioend: Microphone capture ended
    rec.onaudioend = () => {
      this.logEvent("onaudioend", { info: "Microphone capture closed" });
    };

    // 9. onnomatch: No hypothesis match
    rec.onnomatch = (event) => {
      this.logEvent("onnomatch", { event });
    };

    // 10. onerror: Recognition error
    rec.onerror = (event) => {
      const err = event.error;
      const message = event.message || "";
      this.logEvent("onerror", { error: err, message, isManuallyAborted: this.isManuallyAborted });

      if (err === "aborted" && this.isManuallyAborted) {
        this.status = "idle";
        if (this.onStatusChange) this.onStatusChange("idle");
        return;
      }

      const fullText = this.getFullTranscript();
      if (err === "no-speech") {
        if (fullText.length > 0) {
          console.log("[MargaFlow Voice] 'no-speech' received after speech was captured. Finalizing utterance:", fullText);
          this.dispatchFinalizedSpeech(fullText);
          return;
        } else {
          console.warn("[MargaFlow Voice] Silence timeout: No audio detected within timeout window.");
          this.status = "idle";
          if (this.onError) {
            this.onError("no-speech", "No audio was heard within timeout. Please speak closer to your microphone or click Retry.");
          }
          if (this.onStatusChange) this.onStatusChange("idle");
          return;
        }
      }

      this.status = "error";
      if (this.onError) {
        this.onError(err, message || `Speech recognition error: ${err}`);
      }
    };

    // 11. onend: Recognition service disconnected
    rec.onend = () => {
      this.logEvent("onend", { previousStatus: this.status });
      this.clearSpeechEndTimer();

      const fullText = this.getFullTranscript();
      console.log(`[MargaFlow Voice] onend fired. Full accumulated transcript: "${fullText}" (lastProcessed: "${this.lastProcessedText}")`);

      if (fullText.length > 0 && fullText !== this.lastProcessedText) {
        this.dispatchFinalizedSpeech(fullText);
      } else {
        this.status = "idle";
        if (this.onStatusChange) {
          this.onStatusChange("idle");
        }
      }
    };

    return rec;
  }

  /**
   * Schedules automatic stop/submission when speech pauses.
   */
  scheduleSpeechEndAutoSubmit(delayMs = this.speechSilenceThresholdMs) {
    this.clearSpeechEndTimer();
    const currentText = this.getFullTranscript();
    if (!currentText || currentText === this.lastProcessedText) return;

    this.speechEndTimer = setTimeout(() => {
      console.log("[MargaFlow Voice] Silence threshold reached after speech. Auto-stopping recognition to finalize:", currentText);
      this.stopListening();
    }, delayMs);
  }

  clearSpeechEndTimer() {
    if (this.speechEndTimer) {
      clearTimeout(this.speechEndTimer);
      this.speechEndTimer = null;
    }
  }

  /**
   * Dispatches finalized speech utterance to consumer (UI / conversation engine).
   */
  dispatchFinalizedSpeech(fullText) {
    if (!fullText || fullText === this.lastProcessedText) return;

    this.lastProcessedText = fullText;
    console.log("[MargaFlow Voice] Dispatching finalized speech utterance:", fullText);
    this.logEvent("speech_finalized", { utterance: fullText });

    this.status = "processing";
    if (this.onStatusChange) {
      this.onStatusChange("processing");
    }

    if (this.onSpeechFinalized) {
      this.onSpeechFinalized(fullText);
    }
  }

  /**
   * Initializes speech synthesis and discovers system voices.
   */
  initSynthesis() {
    const loadVoices = () => {
      this.cachedVoices = window.speechSynthesis.getVoices();
      
      const teVoice = this.cachedVoices.find(
        (v) => v.lang === "te-IN" || v.lang.toLowerCase().startsWith("te")
      );
      this.teluguVoiceAvailable = Boolean(teVoice);

      const enVoice = this.cachedVoices.find(
        (v) => v.lang === "en-IN" || v.lang.toLowerCase().startsWith("en")
      );
      this.englishVoiceAvailable = Boolean(enVoice);

      console.log(`[MargaFlow Voice] SpeechSynthesis voices loaded: total=${this.cachedVoices.length}, Telugu available=${this.teluguVoiceAvailable} (${teVoice ? teVoice.name : "none"}), English available=${this.englishVoiceAvailable} (${enVoice ? enVoice.name : "none"})`);

      if (this.onVoiceInfoUpdate) {
        this.onVoiceInfoUpdate({
          teluguVoiceAvailable: this.teluguVoiceAvailable,
          teluguVoiceName: teVoice ? teVoice.name : null,
          englishVoiceAvailable: this.englishVoiceAvailable,
          englishVoiceName: enVoice ? enVoice.name : null,
        });
      }
    };

    loadVoices();
    if (window.speechSynthesis.onvoiceschanged !== undefined) {
      window.speechSynthesis.onvoiceschanged = loadVoices;
    }
  }

  /**
   * Sets app language and updates locale.
   * @param {'te'|'en'} lang
   */
  setLanguage(lang) {
    this.currentLanguage = lang;
    console.log(`[MargaFlow Voice] Language set to "${lang}" (Target locale: ${lang === "te" ? "te-IN" : "en-IN"})`);
  }

  /**
   * Starts Speech Recognition session with fresh engine instance.
   * Exposes synchronous startup exceptions immediately.
   */
  startListening() {
    console.log("[MargaFlow Voice] startListening() requested. Current status:", this.status);
    this.logEvent("mic_clicked", { status: this.status, locale: this.getLocale() });

    if (!this.hasSpeechRecognition) {
      const err = "Web Speech API is not supported in this browser. Please use Chrome, Edge, or Brave.";
      console.error("[MargaFlow Voice]", err);
      if (this.onError) this.onError("not-supported", err);
      return;
    }

    if (this.status === "listening") {
      console.log("[MargaFlow Voice] Already listening, user clicked to stop/finalize.");
      this.stopListening();
      return;
    }

    try {
      this.isManuallyAborted = false;
      this.clearSpeechEndTimer();
      this.clearTranscript();
      this.lastProcessedText = "";

      // Immediately flip status to listening for zero-latency UI responsiveness
      this.status = "listening";
      if (this.onStatusChange) {
        this.onStatusChange("listening");
      }

      this.recognition = this.createRecognitionInstance();
      const targetLocale = this.getLocale();
      console.log(`[MargaFlow Voice] Calling recognition.start() with locale: ${targetLocale}...`);
      this.logEvent("start_called", { locale: targetLocale, continuous: this.continuousMode });

      this.recognition.start();
      console.log("[MargaFlow Voice] recognition.start() successfully executed without synchronous error.");
      this.logEvent("start_success", { info: "recognition.start() executed successfully" });
    } catch (syncErr) {
      console.error("[MargaFlow Voice] Synchronous exception caught from recognition.start():", syncErr);
      this.status = "error";
      this.logEvent("start_failed", { error: syncErr.name, message: syncErr.message });
      if (this.onError) {
        this.onError("start-failed", `${syncErr.name}: ${syncErr.message}`);
      }
      if (this.onStatusChange) {
        this.onStatusChange("error");
      }
    }
  }

  /**
   * Stops Speech Recognition gracefully and flushes buffered audio to produce final transcript.
   */
  stopListening() {
    this.clearSpeechEndTimer();

    if (this.status === "listening") {
      this.status = "processing";
      if (this.onStatusChange) {
        this.onStatusChange("processing");
      }
    }

    if (this.recognition) {
      try {
        console.log("[MargaFlow Voice] Stopping speech recognition gracefully (flushing pending audio)...");
        this.recognition.stop();
      } catch (e) {
        console.warn("[MargaFlow Voice] Exception while stopping recognition:", e);
        this.status = "idle";
        if (this.onStatusChange) this.onStatusChange("idle");
      }
    } else {
      this.status = "idle";
      if (this.onStatusChange) this.onStatusChange("idle");
    }
  }

  /**
   * Aborts Speech Recognition immediately without processing remaining audio.
   */
  abort() {
    this.isManuallyAborted = true;
    this.clearSpeechEndTimer();
    if (this.recognition) {
      try {
        this.recognition.abort();
      } catch (e) {}
    }
    this.status = "idle";
    if (this.onStatusChange) {
      this.onStatusChange("idle");
    }
  }

  /**
   * Clears transcripts and retries listening.
   */
  retry() {
    console.log("[MargaFlow Voice] Retrying voice session...");
    this.clearTranscript();
    this.stopListening();
    setTimeout(() => {
      this.startListening();
    }, 200);
  }

  /**
   * Resets transcript buffers.
   */
  clearTranscript() {
    this.interimTranscript = "";
    this.finalTranscript = "";
    this.hasReceivedSpeech = false;
    this.lastProcessedText = "";
    this.clearSpeechEndTimer();
    if (this.onTranscriptUpdate) {
      this.onTranscriptUpdate({ interim: "", final: "" });
    }
  }

  /**
   * Speaks text using Speech Synthesis with fallback logic.
   *
   * @param {string} text - Message to speak
   * @param {'te'|'en'} [lang] - Language code
   * @param {Function} [onEnd] - Callback when speech ends
   * @returns {{ spoke: boolean, reason?: string }}
   */
  speak(text, lang = this.currentLanguage, onEnd = null) {
    if (!this.hasSpeechSynthesis) {
      return { spoke: false, reason: "synthesis-unsupported" };
    }

    window.speechSynthesis.cancel();
    const targetLangCode = lang === "te" ? "te-IN" : "en-IN";

    if (!this.cachedVoices || this.cachedVoices.length === 0) {
      this.cachedVoices = window.speechSynthesis.getVoices();
    }

    let selectedVoice = null;
    if (lang === "te") {
      selectedVoice = this.cachedVoices.find(
        (v) => v.lang === "te-IN" || v.lang.toLowerCase().startsWith("te")
      );
      if (!selectedVoice) {
        return {
          spoke: false,
          reason: "telugu-voice-unavailable",
          text: text,
        };
      }
    } else {
      selectedVoice =
        this.cachedVoices.find((v) => v.lang === "en-IN") ||
        this.cachedVoices.find((v) => v.lang.toLowerCase().startsWith("en")) ||
        null;
    }

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = targetLangCode;
    if (selectedVoice) {
      utterance.voice = selectedVoice;
    }
    utterance.rate = 0.95;
    utterance.pitch = 1.0;

    this.status = "speaking";
    if (this.onStatusChange) this.onStatusChange("speaking");

    utterance.onend = () => {
      this.status = "idle";
      if (this.onStatusChange) this.onStatusChange("idle");
      if (onEnd) onEnd();
    };

    utterance.onerror = (e) => {
      console.warn("[MargaFlow Voice] Speech synthesis error:", e);
      this.status = "idle";
      if (this.onStatusChange) this.onStatusChange("idle");
      if (onEnd) onEnd();
    };

    window.speechSynthesis.speak(utterance);
    return { spoke: true, voiceName: selectedVoice ? selectedVoice.name : "Default" };
  }

  /**
   * Stops any currently playing speech.
   */
  stopSpeaking() {
    if (this.hasSpeechSynthesis) {
      window.speechSynthesis.cancel();
      if (this.status === "speaking") {
        this.status = "idle";
        if (this.onStatusChange) this.onStatusChange("idle");
      }
    }
  }
}

// Export singleton instance to window for global access
window.voiceService = new VoiceService();
