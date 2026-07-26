/**
 * JARVIS OS v3.0 — Main Frontend Application Logic
 * Integrates Multi-Step Wizard, Permission Requests, Page Router, WebSocket Neural Sync, Quick Shortcut Pills & Voice Execution
 */

document.addEventListener("DOMContentLoaded", () => {
    let isAssistantVoiceActive = false;

    // 1. Activate Voice Assistant Modules when entering Page 2
    const activateAssistantVoiceModules = () => {
        if (isAssistantVoiceActive) return;
        isAssistantVoiceActive = true;

        console.log("[Jarvis OS v3.0]: Activating Voice Assistant Modules & Neural Sync...");

        // Initialize Audio Controller Canvas Orb
        novaAudio.initOrbCanvas("orbCanvas");

        // Start Auto Wake-Word Listener
        novaAudio.startAutoWakeWord();

        // Connect WebSocket if disconnected
        if (!socket || socket.readyState !== WebSocket.OPEN) {
            connectWebSocket();
        }
    };

    // Deactivate Voice Assistant Modules when returning to Page 1
    const deactivateAssistantVoiceModules = () => {
        isAssistantVoiceActive = false;
        novaAudio.stopSpeaking();
        if (novaAudio.recognition) {
            try { novaAudio.recognition.stop(); } catch(e) {}
        }
    };

    // 2. Multi-Step Wizard & Page Router Configuration
    let userConfig = {
        userName: "Parth",
        assistantName: "Nova",
        voicePersona: "Jarvis",
        micGranted: false
    };


    let currentWizardStep = 1;

    const showPage = (pageId) => {
        document.querySelectorAll(".page-view").forEach(p => p.classList.remove("active"));
        const target = document.getElementById(pageId);
        if (target) target.classList.add("active");
    };

    const showWizardStep = (stepNum) => {
        currentWizardStep = stepNum;
        for (let i = 1; i <= 4; i++) {
            const stepPane = document.getElementById(`setupStep${i}`);
            const stepPill = document.getElementById(`stepPill${i}`);
            if (stepPane) stepPane.style.display = (i === stepNum) ? "block" : "none";
            if (stepPill) {
                stepPill.classList.remove("active", "completed");
                if (i === stepNum) stepPill.classList.add("active");
                else if (i < stepNum) stepPill.classList.add("completed");
            }
        }
        if (stepNum === 4) updateStep4Summary();
    };

    const updateStep4Summary = () => {
        const uName = document.getElementById("inputUserName")?.value.trim() || "Parth";
        const aName = document.getElementById("inputAssistantName")?.value.trim() || "Jarvis";

        const sumUser = document.getElementById("sumUserName");
        const sumAsst = document.getElementById("sumAssistantName");
        const sumPersona = document.getElementById("sumVoicePersona");
        const sumMic = document.getElementById("sumMicStatus");

        if (sumUser) sumUser.innerText = uName;
        if (sumAsst) sumAsst.innerText = aName;
        if (sumPersona) sumPersona.innerText = userConfig.voicePersona;
        if (sumMic) {
            sumMic.innerHTML = userConfig.micGranted ? "GRANTED ✅" : "PENDING (Default Access) ⚠️";
            sumMic.style.color = userConfig.micGranted ? "#00ff88" : "#f59e0b";
        }
    };

    // Persona Option Selection Cards
    document.querySelectorAll(".persona-card-option").forEach(card => {
        card.addEventListener("click", () => {
            document.querySelectorAll(".persona-card-option").forEach(c => c.classList.remove("selected"));
            card.classList.add("selected");
            userConfig.voicePersona = card.getAttribute("data-persona") || "Jarvis";
        });
    });

    // Step Navigation Handlers
    document.getElementById("toStep2Btn")?.addEventListener("click", () => showWizardStep(2));
    document.getElementById("backToStep1Btn")?.addEventListener("click", () => showWizardStep(1));
    document.getElementById("toStep3Btn")?.addEventListener("click", () => showWizardStep(3));
    document.getElementById("backToStep2Btn")?.addEventListener("click", () => showWizardStep(2));
    document.getElementById("toStep4Btn")?.addEventListener("click", () => showWizardStep(4));
    document.getElementById("backToStep3Btn")?.addEventListener("click", () => showWizardStep(3));

    // Step 3: Microphone Permission Request Handler
    const requestMicBtn = document.getElementById("requestMicBtn");
    if (requestMicBtn) {
        requestMicBtn.addEventListener("click", async () => {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                userConfig.micGranted = true;
                const alertEl = document.getElementById("micStatusAlert");
                if (alertEl) {
                    alertEl.innerHTML = "✅ Microphone Permission Granted!";
                    alertEl.style.color = "#00ff88";
                }
                requestMicBtn.classList.remove("primary");
                requestMicBtn.classList.add("success");
                requestMicBtn.innerHTML = '<i class="bi bi-check-circle-fill"></i> PERMITTED';
                // Stop temporary track
                stream.getTracks().forEach(t => t.stop());
            } catch (err) {
                console.warn("[Mic Permission Error]:", err);
                const alertEl = document.getElementById("micStatusAlert");
                if (alertEl) {
                    alertEl.innerHTML = "⚠️ Permission denied or unavailable. Voice input will use default browser STT.";
                    alertEl.style.color = "#ef4444";
                }
            }
        });
    }

    // Step 3: System Access Permission Handler
    const toggleSystemAccessBtn = document.getElementById("toggleSystemAccessBtn");
    if (toggleSystemAccessBtn) {
        toggleSystemAccessBtn.addEventListener("click", () => {
            userConfig.systemAccessGranted = !userConfig.systemAccessGranted;
            const sumSystemAccessStatus = document.getElementById("sumSystemAccessStatus");
            if (userConfig.systemAccessGranted) {
                toggleSystemAccessBtn.className = "hud-btn primary success";
                toggleSystemAccessBtn.style.background = "rgba(0, 255, 136, 0.15)";
                toggleSystemAccessBtn.style.borderColor = "#00ff88";
                toggleSystemAccessBtn.style.color = "#00ff88";
                toggleSystemAccessBtn.innerHTML = '<i class="bi bi-check-circle-fill"></i> ENABLED & GRANTED';
                if (sumSystemAccessStatus) sumSystemAccessStatus.innerHTML = "ENABLED & AUTOMATED ✅";
            } else {
                toggleSystemAccessBtn.className = "hud-btn secondary";
                toggleSystemAccessBtn.style.background = "rgba(239, 68, 68, 0.15)";
                toggleSystemAccessBtn.style.borderColor = "#ef4444";
                toggleSystemAccessBtn.style.color = "#ef4444";
                toggleSystemAccessBtn.innerHTML = '<i class="bi bi-x-circle-fill"></i> DISABLED';
                if (sumSystemAccessStatus) sumSystemAccessStatus.innerHTML = "DISABLED ❌";
            }
        });
    }


    const loadProfileConfig = () => {
        const saved = localStorage.getItem("nova_user_config");
        if (saved) {
            try {
                userConfig = JSON.parse(saved);
                applyProfileConfig();
                showPage("page-assistant");
                activateAssistantVoiceModules();
            } catch (e) {
                deactivateAssistantVoiceModules();
                showPage("page-landing");
                showWizardStep(1);
            }
        } else {
            // First time visit -> Show Setup Landing Page
            deactivateAssistantVoiceModules();
            showPage("page-landing");
            showWizardStep(1);
        }
    };

    const applyProfileConfig = () => {
        const profileNameText = document.getElementById("profileNameText");
        const assistantTitleHeader = document.getElementById("assistantTitleHeader");
        const sysFeedBadge = document.getElementById("sysFeedBadge");
        const sysFeedWelcomeText = document.getElementById("sysFeedWelcomeText");

        if (profileNameText) {
            profileNameText.innerText = `${userConfig.userName.toUpperCase()} & ${userConfig.assistantName.toUpperCase()}`;
        }
        if (assistantTitleHeader) {
            assistantTitleHeader.innerHTML = `NOVA AI <span class="badge-v2">OS v3.5</span>`;
        }
        if (sysFeedBadge) {
            sysFeedBadge.innerText = `NOVA AI`;
        }
        if (sysFeedWelcomeText) {
            sysFeedWelcomeText.innerHTML = `${userConfig.assistantName} Voice Assistant ready for ${userConfig.userName}. Say <em>"Hey ${userConfig.assistantName}"</em>, <em>"Take a screenshot"</em>, <em>"Open notepad"</em>, or <em>"Go to sleep"</em>!`;
        }


        novaAudio.setAssistantWakeWord(userConfig.assistantName);

        // Fill form fields
        const inputUserName = document.getElementById("inputUserName");
        const inputAssistantName = document.getElementById("inputAssistantName");

        if (inputUserName) inputUserName.value = userConfig.userName;
        if (inputAssistantName) inputAssistantName.value = userConfig.assistantName;
    };

    // Return back to Landing & Permissions Page from Assistant Page
    const openLandingBtn = document.getElementById("openLandingBtn");
    if (openLandingBtn) {
        openLandingBtn.addEventListener("click", () => {
            deactivateAssistantVoiceModules();
            showPage("page-landing");
            showWizardStep(1);
        });
    }

    // Launch / Activate Assistant Button on Step 4
    const launchAssistantBtn = document.getElementById("launchAssistantBtn");
    if (launchAssistantBtn) {
        launchAssistantBtn.addEventListener("click", () => {
            const uName = document.getElementById("inputUserName")?.value.trim() || "Parth";
            const aName = document.getElementById("inputAssistantName")?.value.trim() || "Jarvis";

            userConfig.userName = uName;
            userConfig.assistantName = aName;

            localStorage.setItem("nova_user_config", JSON.stringify(userConfig));

            applyProfileConfig();
            showPage("page-assistant");
            activateAssistantVoiceModules();

            novaAudio.playActivationTone();
            novaAudio.flashOrbGlow("#00f3ff", `⚡ ${aName.toUpperCase()} INITIALIZED FOR ${uName.toUpperCase()}!`);
            novaAudio.speak(`Hello ${uName}. I am ${aName}, your personal AI assistant. How can I help you today?`, userConfig.voicePersona);
        });
    }

    loadProfileConfig();


    // 3. WebSocket Connection to FastAPI Engine
    let socket = null;

    // Persistent Session Token for Neon DB Tracking
    let sessionToken = localStorage.getItem("nova_session_token");
    if (!sessionToken) {
        sessionToken = "sess_" + Math.random().toString(36).substring(2, 11) + "_" + Date.now();
        localStorage.setItem("nova_session_token", sessionToken);
    }

    const connectWebSocket = () => {
        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        const wsUrl = `${protocol}//${window.location.host}/ws`;

        socket = new WebSocket(wsUrl);

        socket.onopen = () => {
            console.log("[Jarvis OS]: WebSocket Neural Sync Established.");
        };

        socket.onmessage = (event) => {
            try {
                const payload = JSON.parse(event.data);
                if (payload.type === "hardware_wake_word") {
                    novaAudio.playActivationTone();
                    novaAudio.flashOrbGlow("#00ff88", `🎤 [Hardware Mic]: ${payload.text}`);
                    if (payload.data) {
                        handleCommandResult(payload.data);
                    }
                } else if (payload.type === "command_result") {
                    handleCommandResult(payload.data);
                } else if (payload.type === "stop_speech") {
                    novaAudio.stopSpeaking();
                    novaAudio.flashOrbGlow("#ff0055", "⏹️ SPEECH CANCELLED");
                }
            } catch (e) {
                console.error("WS Parse Error:", e);
            }
        };

        socket.onclose = () => {
            setTimeout(connectWebSocket, 3000);
        };
    };


    let lastCommandQuery = "";
    let lastCommandTime = 0;

    // Send Command via WebSocket / REST API
    const sendCommand = async (query) => {
        if (!query || query.trim().length === 0) return;

        const cleanQuery = query.trim().toLowerCase();
        const now = Date.now();

        // Deduplicate duplicate command triggers within 2500ms
        if (cleanQuery === lastCommandQuery && (now - lastCommandTime < 2500)) {
            console.log("[Nova OS]: Deduplicated duplicate command:", query);
            return;
        }
        lastCommandQuery = cleanQuery;
        lastCommandTime = now;

        const persona = userConfig.voicePersona || "Jarvis";
        appendUserFeed(query);

        const payload = { 
            query, 
            persona: persona, 
            session_token: sessionToken || "default_session", 
            user_name: userConfig.userName || "Parth",
            assistant_name: userConfig.assistantName || "Jarvis"
        };

        if (socket && socket.readyState === WebSocket.OPEN) {
            socket.send(JSON.stringify(payload));
        } else {
            try {
                const res = await fetch("/api/command", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });
                const data = await res.json();
                handleCommandResult(data);
            } catch (e) {
                console.error("API Command error:", e);
            }
        }
    };



    // Command Result Handler & UI Updater
    const handleCommandResult = (data) => {
        const persona = userConfig.voicePersona || "Jarvis";

        // Speak Response
        if (data.response) {
            appendSysFeed(data.response, data.code_output);
            novaAudio.speak(data.response, persona);
        }

        // Action Handlers
        if (data.action === "sleep") {
            const stateLabel = document.getElementById("orbStateLabel");
            if (stateLabel) {
                stateLabel.style.color = "#a855f7";
                stateLabel.innerText = "💤 SLEEP MODE ACTIVE... SAY WAKE WORD TO WAKE UP";
            }
        } else if (data.action === "wake_up") {
            const stateLabel = document.getElementById("orbStateLabel");
            if (stateLabel) {
                stateLabel.style.color = "#00f3ff";
                stateLabel.innerText = "⚡ ONLINE & LISTENING... SAY WAKE WORD OR 'STOP'";
            }
        }
    };


    // Feed UI Helpers
    const appendUserFeed = (text) => {
        const feed = document.getElementById("chatFeed");
        if (!feed) return;
        const item = document.createElement("div");
        item.className = "feed-item user";
        item.innerHTML = `
            <div class="item-meta"><span class="badge user">${(userConfig.userName || "PARTH").toUpperCase()}</span> <span class="time">${new Date().toLocaleTimeString()}</span></div>
            <div class="item-text">${escapeHtml(text)}</div>
        `;
        feed.appendChild(item);
        feed.scrollTop = feed.scrollHeight;
    };

    const appendSysFeed = (text, codeOutput = null) => {
        const feed = document.getElementById("chatFeed");
        if (!feed) return;
        const item = document.createElement("div");
        item.className = "feed-item sys";
        let codeBlock = codeOutput ? `<pre class="code-block"><code>${escapeHtml(codeOutput)}</code></pre>` : "";
        item.innerHTML = `
            <div class="item-meta"><span class="badge sys">${(userConfig.assistantName || "JARVIS").toUpperCase()} AI</span> <span class="time">${new Date().toLocaleTimeString()}</span></div>
            <div class="item-text">${text} ${codeBlock}</div>
        `;
        feed.appendChild(item);
        feed.scrollTop = feed.scrollHeight;
    };

    const escapeHtml = (unsafe) => {
        return (unsafe || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#039;");
    };


    // Quick Tag Shortcut Buttons Listener
    document.querySelectorAll(".quick-tag-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            const cmd = btn.getAttribute("data-cmd");
            if (cmd) {
                const input = document.getElementById("commandInput");
                if (input) input.value = cmd;
                sendCommand(cmd);
            }
        });
    });


    // DOM Event Listeners for Input & Mic
    const sendBtn = document.getElementById("sendBtn");
    const commandInput = document.getElementById("commandInput");
    const micBtn = document.getElementById("micBtn");
    const stopSpeakBtn = document.getElementById("stopSpeakBtn");
    const clearFeedBtn = document.getElementById("clearFeedBtn");

    if (sendBtn && commandInput) {
        sendBtn.addEventListener("click", () => {
            const query = commandInput.value;
            commandInput.value = "";
            sendCommand(query);
        });

        commandInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") {
                const query = commandInput.value;
                commandInput.value = "";
                sendCommand(query);
            }
        });
    }

    if (micBtn) {
        micBtn.addEventListener("click", () => {
            novaAudio.toggleListening();
        });
    }

    if (stopSpeakBtn) {
        stopSpeakBtn.addEventListener("click", () => {
            novaAudio.stopSpeaking();
        });
    }

    if (clearFeedBtn) {
        clearFeedBtn.addEventListener("click", () => {
            const feed = document.getElementById("chatFeed");
            if (feed) feed.innerHTML = "";
        });
    }

    // Attach STT transcript callback to sendCommand (Unified Single Listener)
    novaAudio.onCommandDetected = (cmd) => {
        sendCommand(cmd);
    };
});


