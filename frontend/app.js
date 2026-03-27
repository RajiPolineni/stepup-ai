const API_URL = "http://localhost:8000";
let sessionId = null;
let currentPhase = null;

// DOM Elements
const startBtn = document.getElementById('start-btn');
const submitBtn = document.getElementById('submit-btn');
const answerInput = document.getElementById('answer-input');
const chatHistory = document.getElementById('chat-history');
const startScreen = document.getElementById('start-screen');
const classInterface = document.getElementById('class-interface');
const phaseDisplay = document.getElementById('phase-display');

// Player Elements
const lessonPlayer = document.getElementById('lesson-player');
const visualContainer = document.getElementById('lesson-visual');
const narrationText = document.getElementById('lesson-narration');
const progressBar = document.getElementById('progress-bar');
const btnPlayPause = document.getElementById('btn-play-pause');
const btnNext = document.getElementById('btn-next');
const btnPrev = document.getElementById('btn-prev');
const btnSkip = document.getElementById('btn-skip');

// Lesson State
let lessonTimeline = [];
let currentSegmentIndex = 0;
let isPlaying = false;
let segmentTimer = null;

// --- UTILS ---
function addMessage(text, isUser = false) {
    const div = document.createElement('div');
    div.className = `message ${isUser ? 'user-message' : 'ai-message'}`;
    div.innerText = text;
    chatHistory.appendChild(div);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

// --- PLAYER LOGIC ---

// Voice Synthesis Setup
const synth = window.speechSynthesis;
let currentUtterance = null;
let voices = [];

// Load voices immediately
function loadVoices() {
    voices = synth.getVoices();
}
if (speechSynthesis.onvoiceschanged !== undefined) {
    speechSynthesis.onvoiceschanged = loadVoices;
}

// "Wake up" audio context
function wakeUpSpeech() {
    if (synth.speaking) synth.cancel();
    const utterance = new SpeechSynthesisUtterance("");
    utterance.volume = 0;
    synth.speak(utterance);
}

function speakText(text, onEndCallback) {
    // 1. Hard Cancel previous immediate
    if (synth.speaking || synth.pending) {
        synth.cancel();
    }

    // 2. Create new utterance
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.volume = 1;
    utterance.rate = 1.0; // Normal speed for snappiness
    utterance.pitch = 1;

    // 3. Pick Voice (Prefer Google/Microsoft - they are faster)
    if (voices.length === 0) voices = synth.getVoices();
    const preferredVoice = voices.find(v => v.name.includes("Google US English") || v.name.includes("Microsoft Zira"));
    if (preferredVoice) utterance.voice = preferredVoice;

    // 4. Attach Cycle Handling
    utterance.onend = () => {
        if (onEndCallback) onEndCallback();
    };

    // 5. Speak
    currentUtterance = utterance;
    synth.speak(utterance);

    // 6. Chrome Bug Fix: Resume if it gets stuck
    if (synth.paused) synth.resume();
}


function renderVisual(visual) {
    visualContainer.innerHTML = '';

    // Generic TEXT
    if (visual.type === 'text_overlay') {
        visualContainer.innerHTML = `
            <div style="
                width: 100%;
                height: 100%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 1.8em; 
                font-weight: bold; 
                text-align: center;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
                padding: 20px;
                animation: slideUp 0.5s ease-out;
            ">
                ${visual.text}
            </div>`;
    }
    // Generic IMAGE (Real URL)
    else if (visual.type === 'image_url') {
        visualContainer.innerHTML = `
            <div style="
                width: 100%; 
                height: 100%; 
                display: flex; 
                align-items: center; 
                justify-content: center;
                overflow: hidden; /* Prevent spillover */
                border-radius: 8px;
            ">
                <img src="${visual.src}" alt="${visual.alt}" style="
                    max-width: 100%; 
                    max-height: 250px; /* STRICT LIMIT */
                    width: auto;
                    height: auto;
                    object-fit: contain;
                    border-radius: 8px; 
                    box-shadow: 0 4px 10px rgba(0,0,0,0.2);
                    animation: fadeIn 0.5s;
                " onerror="this.src='https://source.unsplash.com/featured/?${visual.alt.split(' ').pop()}'">
            </div>
        `;
    }
    // Fallback for everything else (using a generic placeholder or icon)
    else {
        visualContainer.innerHTML = `<div style="font-size: 4em;">✨</div>`;
    }
}

function playSegment(index) {
    if (index >= lessonTimeline.length) {
        finishLesson();
        return;
    }

    currentSegmentIndex = index;
    const segment = lessonTimeline[index];

    // UI Update
    narrationText.innerText = segment.narration;
    renderVisual(segment.visual);

    // Progress
    const pct = ((index + 1) / lessonTimeline.length) * 100;
    progressBar.style.width = `${pct}%`;

    // Audio & Timing Logic
    if (isPlaying) {
        // Option 1: Rely on TTS Duration (Better for synced experience)
        speakText(segment.narration, () => {
            // When speech ends, almost immediately go next
            if (isPlaying) {
                setTimeout(() => {
                    playSegment(index + 1);
                }, 100); // Super short buffer
            }
        });

        // Note: functionality relies on 'end' event. 
        // We do NOT use fixed duration_sec for auto-advance if using TTS, 
        // but we can use it as a fallback or minimum time.
    }
}

function togglePlay() {
    isPlaying = !isPlaying;
    btnPlayPause.innerText = isPlaying ? "⏸" : "▶";

    if (isPlaying) {
        // RESUME: Restart the current segment completely.
        // This ensures audio starts from the beginning of this text
        // and stays synced with the visual (which is already there).
        playSegment(currentSegmentIndex);
    } else {
        // PAUSE: Stop everything.
        synth.cancel(); // Hard stop audio
        clearTimeout(segmentTimer); // Kill any pending auto-advance
    }
}

function finishLesson() {
    isPlaying = false;
    synth.cancel(); // Stop talking

    // Hide Player
    lessonPlayer.style.display = 'none';
    lessonPlayer.classList.add('hidden');

    // Show Chat
    classInterface.classList.remove('hidden');

    submitAnswerInitial();
}

// Initial "Empty" answer to trigger interaction phase on backend
async function submitAnswerInitial() {
    await submitAnswerInternal("I am ready for practice.");
}


// --- EVENT LISTENERS ---

btnPlayPause.addEventListener('click', togglePlay);

btnNext.addEventListener('click', () => {
    playSegment(currentSegmentIndex + 1);
});

btnPrev.addEventListener('click', () => {
    if (currentSegmentIndex > 0) playSegment(currentSegmentIndex - 1);
});

btnSkip.addEventListener('click', finishLesson);


// --- MAIN FLOW ---

startBtn.addEventListener('click', async () => {
    try {
        startBtn.disabled = true;
        startBtn.innerText = "Generating Lesson...";

        // Wake up audio engine NOW while waiting for API
        wakeUpSpeech();

        const res = await fetch(`${API_URL}/start-class`, { method: 'POST' });
        const data = await res.json();

        sessionId = data.session_id;
        currentPhase = data.phase;

        // Hide Start, Show Player
        startScreen.classList.add('hidden');
        lessonPlayer.classList.remove('hidden');
        lessonPlayer.style.display = 'flex';
        phaseDisplay.classList.remove('hidden');
        phaseDisplay.innerText = `PHASE: VIDEO LESSON`;

        // Init Lesson
        if (data.lesson && data.lesson.timeline) {
            lessonTimeline = data.lesson.timeline;
            currentSegmentIndex = 0;
            isPlaying = true;
            playSegment(0);
        } else {
            // Fallback if no JSON
            alert("Error loading video lesson. Falling back to chat.");
            finishLesson();
        }

    } catch (err) {
        alert("Failed to start class.");
        startBtn.disabled = false;
        startBtn.innerText = "Start Class";
        console.error(err);
    }
});

async function submitAnswerInternal(text) {
    if (!text) return;

    if (classInterface.classList.contains('hidden')) {
        // If chat is hidden, we are in lesson mode or something else
        return;
    }

    if (!sessionId) {
        console.error("No active session ID.");
        alert("Please start the class first.");
        return;
    }

    addMessage(text, true); // User msg
    answerInput.value = '';
    answerInput.disabled = true;
    submitBtn.disabled = true;

    try {
        const res = await fetch(`${API_URL}/submit-answer`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                answer: text
            })
        });

        const data = await res.json();

        if (data.phase) {
            currentPhase = data.phase;
            phaseDisplay.innerText = `PHASE: ${data.phase}`;
        }

        if (data.message) {
            addMessage(data.message);
        }

        if (currentPhase === 'END') {
            answerInput.placeholder = "Class Complete.";
        } else {
            answerInput.disabled = false;
            submitBtn.disabled = false;
            answerInput.focus();
        }

    } catch (err) {
        addMessage("Connection error...", false);
        console.error(err);
        answerInput.disabled = false;
        submitBtn.disabled = false;
    }
}

submitBtn.addEventListener('click', () => submitAnswerInternal(answerInput.value.trim()));

answerInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') submitAnswerInternal(answerInput.value.trim());
});
