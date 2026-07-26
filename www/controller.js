/**
 * NOVA OS — Audio & Speech Visualizer Controller
 * Handles Web Audio API VAD, Canvas Audio Orb, SpeechSynthesis TTS, Web Speech STT & Self-Echo Suppression
 */

class NovaAudioController {
    constructor() {
        this.synth = window.speechSynthesis;
        this.recognition = null;
        this.isListening = false;
        this.wakeWordAlwaysOn = true;
        this.isSpeaking = false;
        this.currentSpeechText = "";
        this.canvas = null;
        this.ctx = null;
        this.audioCtx = null;
        this.lastTriggerTime = 0;
        this.lastSpokenText = "";
        
        // Wake words & Stop words
        this.wakeWords = ["nova", "hey nova", "ok nova", "hi nova", "echo", "jarvis", "computer", "wake up nova"];
        this.stopWords = ["stop", "quiet", "silence", "shut up", "pause", "cancel", "hush"];

        this.initSpeechRecognition();
    }

    setAssistantWakeWord(assistantName) {
        if (!assistantName) return;
        const clean = assistantName.toLowerCase().trim();
        this.wakeWords = Array.from(new Set([
            clean,
            "hey " + clean,
            "ok " + clean,
            "hi " + clean,
            "nova",
            "jarvis",
            "computer",
            "wake up"
        ]));
    }


    initSpeechRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = true;
            this.recognition.interimResults = true;
            this.recognition.lang = 'en-US';

            this.recognition.onstart = () => {
                this.isListening = true;
                this.updateUIListening(true);
            };

            this.recognition.onresult = (event) => {
                const now = Date.now();
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    const rawTranscript = event.results[i][0].transcript.trim();
                    const transcriptLower = rawTranscript.toLowerCase();
                    const isFinal = event.results[i].isFinal;

                    // 1. INSTANT STOP / INTERRUPT COMMAND
                    const matchedStop = this.stopWords.find(w => transcriptLower.includes(w));
                    if (matchedStop) {
                        console.log("⚡ STOP COMMAND DETECTED!");
                        this.stopSpeaking();
                        this.flashOrbGlow("#ff0055", "⏹️ SPEECH CANCELLED");
                        return;
                    }

                    // 2. SELF-ECHO SUPPRESSION (PREVENT NOVA FROM HEARING ITS OWN VOICE AND REPEATING)
                    if (this.isSpeaking || (now - this.lastTriggerTime < 2000)) {
                        if (this.currentSpeechText) {
                            const cleanSynth = this.currentSpeechText.toLowerCase();
                            if (cleanSynth.includes(transcriptLower) || transcriptLower.includes(cleanSynth.substring(0, 15))) {
                                // Ignore speaker output echo
                                return;
                            }
                        }
                    }

                    // Prevent repeating duplicate identical phrase
                    if (transcriptLower === this.lastSpokenText) return;

                    console.log(`[Nova STT ${isFinal ? 'FINAL' : 'INTERIM'}]:`, rawTranscript);

                    // Check for wake word
                    const matchedWakeWord = this.wakeWords.find(w => transcriptLower.includes(w));

                    if (matchedWakeWord && (now - this.lastTriggerTime > 1500)) {
                        this.lastTriggerTime = now;
                        this.lastSpokenText = transcriptLower;
                        this.playActivationTone();
                        this.flashOrbGlow("#00f3ff", "⚡ WAKE WORD DETECTED!");

                        let query = rawTranscript;
                        const regex = new RegExp(`^(hey|ok|hi)?\\s*${matchedWakeWord}\\b[\\,s]*`, 'i');
                        query = rawTranscript.replace(regex, '').trim();

                        if (!query || query.length < 2) {
                            this.speak("Yes, Parth? I am online and listening.", "Jarvis");
                        } else {
                            if (this.onCommandDetected) this.onCommandDetected(query);
                        }
                        return;
                    } else if (isFinal && !matchedWakeWord && rawTranscript.length > 2 && (now - this.lastTriggerTime > 1500)) {
                        this.lastTriggerTime = now;
                        this.lastSpokenText = transcriptLower;
                        if (this.onCommandDetected) this.onCommandDetected(rawTranscript);
                    }


                }
            };

            this.recognition.onerror = (err) => {
                if (err.error === 'not-allowed') {
                    console.warn("[Nova Mic Error]: Microphone permission denied.");
                    this.showMicPermissionAlert();
                } else if (err.error !== 'no-speech') {
                    console.warn("[Nova STT Note]:", err.error);
                }
            };

            this.recognition.onend = () => {
                if (this.wakeWordAlwaysOn || this.isListening) {
                    try { 
                        setTimeout(() => {
                            if (this.recognition && (this.wakeWordAlwaysOn || this.isListening)) {
                                this.recognition.start(); 
                            }
                        }, 300);
                    } catch (e) {}
                } else {
                    this.updateUIListening(false);
                }
            };
        } else {
            console.warn("Web Speech API not supported in browser.");
        }
    }

    showMicPermissionAlert() {
        const stateLabel = document.getElementById("orbStateLabel");
        if (stateLabel) {
            stateLabel.style.color = "#ff0055";
            stateLabel.innerText = "⚠️ MIC PERMISSION NEEDED — CLICK URL BAR LOCK ICON TO ALLOW";
        }
    }

    startAutoWakeWord() {
        if (!this.recognition) return;
        this.wakeWordAlwaysOn = true;
        try {
            this.recognition.start();
            this.isListening = true;
            this.updateUIListening(true);
        } catch (e) {
            // Already listening
        }
    }

    toggleListening() {
        if (!this.recognition) return;
        if (this.isListening) {
            this.isListening = false;
            this.wakeWordAlwaysOn = false;
            try { this.recognition.stop(); } catch(e){}
            this.updateUIListening(false);
        } else {
            this.startAutoWakeWord();
        }
    }

    updateUIListening(listening) {
        const micBtn = document.getElementById("micBtn");
        const stateLabel = document.getElementById("orbStateLabel");
        const vadStatus = document.getElementById("vadStatus");

        if (listening) {
            if (micBtn) micBtn.classList.add("active");
            if (stateLabel) stateLabel.innerText = "WAKE WORD ACTIVE... SAY 'NOVA' OR 'STOP'";
            if (vadStatus) vadStatus.innerText = "ECHO SUPPRESSION: ACTIVE";
        } else {
            if (micBtn) micBtn.classList.remove("active");
            if (stateLabel) stateLabel.innerText = "STANDBY... CLICK MIC TO ACTIVATE";
            if (vadStatus) vadStatus.innerText = "WAKE WORD: PAUSED";
        }
    }

    playActivationTone() {
        try {
            const AudioCtx = window.AudioContext || window.webkitAudioContext;
            if (!AudioCtx) return;
            const ctx = new AudioCtx();
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();

            osc.type = "sine";
            osc.frequency.setValueAtTime(587.33, ctx.currentTime);
            osc.frequency.exponentialRampToValueAtTime(880, ctx.currentTime + 0.15);

            gain.gain.setValueAtTime(0.15, ctx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.15);

            osc.connect(gain);
            gain.connect(ctx.destination);

            osc.start();
            osc.stop(ctx.currentTime + 0.15);
        } catch (e) {}
    }

    flashOrbGlow(color = "#00f3ff", text = "⚡ WAKE WORD DETECTED!") {
        const stateLabel = document.getElementById("orbStateLabel");
        if (stateLabel) {
            stateLabel.style.color = color;
            stateLabel.innerText = text;
            setTimeout(() => {
                stateLabel.style.color = "#00f3ff";
                stateLabel.innerText = "WAKE WORD ACTIVE... SAY 'NOVA' OR 'STOP'";
            }, 2000);
        }
    }

    speak(text, persona = "Jarvis") {
        if (!this.synth) return;

        this.synth.cancel();

        if (!text || text.trim().length === 0) return;

        this.currentSpeechText = text;
        const speechText = text.length > 300 ? text.substring(0, 300) + "..." : text;
        const utterance = new SpeechSynthesisUtterance(speechText);
        this.currentUtterance = utterance;

        if (persona === "Jarvis") {
            utterance.pitch = 0.95;
            utterance.rate = 1.05;
        } else if (persona === "Cyberpunk") {
            utterance.pitch = 0.8;
            utterance.rate = 1.1;
        } else if (persona === "Meditation") {
            utterance.pitch = 1.1;
            utterance.rate = 0.85;
        } else {
            utterance.pitch = 1.0;
            utterance.rate = 1.0;
        }

        utterance.onstart = () => {
            this.isSpeaking = true;
            const stopBtn = document.getElementById("stopSpeakBtn");
            const stateLabel = document.getElementById("orbStateLabel");
            if (stopBtn) stopBtn.hidden = false;
            if (stateLabel) stateLabel.innerText = `NOVA SPEAKING [SAY 'STOP' TO CANCEL]`;
        };

        utterance.onend = () => {
            this.isSpeaking = false;
            this.currentSpeechText = "";
            const stopBtn = document.getElementById("stopSpeakBtn");
            const stateLabel = document.getElementById("orbStateLabel");
            if (stopBtn) stopBtn.hidden = true;
            if (stateLabel) stateLabel.innerText = "WAKE WORD ACTIVE... SAY 'NOVA' OR 'STOP'";
        };

        utterance.onerror = (err) => {
            console.warn("[TTS Speech Synth Note]:", err);
            this.isSpeaking = false;
            this.currentSpeechText = "";
        };

        this.synth.speak(utterance);
    }

    stopSpeaking() {
        if (this.synth) {
            this.synth.cancel();
            this.isSpeaking = false;
            this.currentSpeechText = "";
            const stopBtn = document.getElementById("stopSpeakBtn");
            if (stopBtn) stopBtn.hidden = true;

            const stateLabel = document.getElementById("orbStateLabel");
            if (stateLabel) {
                stateLabel.style.color = "#ff0055";
                stateLabel.innerText = "⏹️ SPEECH CANCELLED. LISTENING...";
            }
        }
    }

    initOrbCanvas(canvasId) {
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) return;
        this.ctx = this.canvas.getContext("2d");

        let angle = 0;

        const renderOrb = () => {
            requestAnimationFrame(renderOrb);
            const w = this.canvas.width;
            const h = this.canvas.height;
            this.ctx.clearRect(0, 0, w, h);

            const centerX = w / 2;
            const centerY = h / 2;
            const baseRadius = 80 + (this.isSpeaking ? Math.sin(angle * 4) * 25 : (this.isListening ? Math.sin(angle * 2) * 15 : Math.sin(angle) * 5));

            angle += 0.05;

            // Outer Pulsing Neon Rings
            for (let i = 3; i >= 1; i--) {
                this.ctx.beginPath();
                this.ctx.arc(centerX, centerY, baseRadius + i * 25 + Math.sin(angle + i) * 10, 0, Math.PI * 2);
                this.ctx.strokeStyle = i === 1 ? "rgba(0, 243, 255, 0.4)" : (i === 2 ? "rgba(157, 0, 255, 0.3)" : "rgba(255, 0, 85, 0.2)");
                this.ctx.lineWidth = 2;
                this.ctx.shadowBlur = 15;
                this.ctx.shadowColor = "#00f3ff";
                this.ctx.stroke();
            }

            // Core Glow Gradient Orb
            const grad = this.ctx.createRadialGradient(centerX, centerY, 10, centerX, centerY, baseRadius);
            grad.addColorStop(0, "rgba(255, 255, 255, 0.95)");
            grad.addColorStop(0.3, this.isSpeaking ? "rgba(255, 0, 127, 0.85)" : "rgba(0, 243, 255, 0.85)");
            grad.addColorStop(0.7, "rgba(168, 85, 247, 0.6)");
            grad.addColorStop(1, "transparent");

            this.ctx.beginPath();
            this.ctx.arc(centerX, centerY, baseRadius, 0, Math.PI * 2);
            this.ctx.fillStyle = grad;
            this.ctx.fill();

            // Dynamic Radial Frequency Spikes (Quantum Core Reactive Soundwaves)
            const spikeCount = 36;
            for (let s = 0; s < spikeCount; s++) {
                const spikeAngle = (s / spikeCount) * Math.PI * 2 + angle * 0.5;
                const spikeHeight = 12 + Math.sin(angle * 6 + s) * (this.isSpeaking ? 22 : 8);
                const x1 = centerX + Math.cos(spikeAngle) * baseRadius;
                const y1 = centerY + Math.sin(spikeAngle) * baseRadius;
                const x2 = centerX + Math.cos(spikeAngle) * (baseRadius + spikeHeight);
                const y2 = centerY + Math.sin(spikeAngle) * (baseRadius + spikeHeight);

                this.ctx.beginPath();
                this.ctx.moveTo(x1, y1);
                this.ctx.lineTo(x2, y2);
                this.ctx.strokeStyle = s % 2 === 0 ? "rgba(0, 243, 255, 0.7)" : "rgba(168, 85, 247, 0.7)";
                this.ctx.lineWidth = 2;
                this.ctx.shadowBlur = 8;
                this.ctx.shadowColor = "#00f3ff";
                this.ctx.stroke();
            }

            // Orbital Holographic Quantum Particles
            for (let p = 0; p < 16; p++) {
                const partAngle = angle * 1.2 + p * (Math.PI / 8);
                const radiusDist = baseRadius + 45 + Math.sin(angle * 2 + p) * 15;
                const px = centerX + Math.cos(partAngle) * radiusDist;
                const py = centerY + Math.sin(partAngle) * radiusDist;

                this.ctx.beginPath();
                this.ctx.arc(px, py, 3.5, 0, Math.PI * 2);
                this.ctx.fillStyle = p % 2 === 0 ? "#00f3ff" : "#00ff88";
                this.ctx.shadowBlur = 12;
                this.ctx.shadowColor = "#00f3ff";
                this.ctx.fill();
            }

            // Horizontal Scanning Laser Line Sweep across Core
            const scanY = centerY + Math.sin(angle * 2) * (baseRadius + 20);
            this.ctx.beginPath();
            this.ctx.moveTo(centerX - baseRadius - 20, scanY);
            this.ctx.lineTo(centerX + baseRadius + 20, scanY);
            this.ctx.strokeStyle = "rgba(0, 243, 255, 0.5)";
            this.ctx.lineWidth = 1.5;
            this.ctx.shadowBlur = 10;
            this.ctx.shadowColor = "#00f3ff";
            this.ctx.stroke();
        };


        renderOrb();
    }
}

const novaAudio = new NovaAudioController();