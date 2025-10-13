document.addEventListener("DOMContentLoaded", () => {
    const chatInput = document.getElementById("chatInput");
    const sendBtn = document.getElementById("sendBtn");
    const micBtn = document.getElementById("micBtn");
    const chatMessages = document.getElementById("chatMessages");
    const modeToggle = document.getElementById("modeToggle");

    // 🌗 Toggle Light/Dark Mode
    modeToggle.addEventListener("click", () => {
        document.body.classList.toggle("dark");
        modeToggle.innerHTML = document.body.classList.contains("dark")
            ? '<i class="fas fa-sun"></i>'
            : '<i class="fas fa-moon"></i>';
    });

    // 🗣️ Voice Input (Speech Recognition)
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.lang = "en-US";

        micBtn.addEventListener("click", () => {
            recognition.start();
            micBtn.innerHTML = '<i class="fas fa-circle-notch fa-spin"></i>';
        });

        recognition.onresult = (e) => {
            const transcript = e.results[0][0].transcript;
            chatInput.value = transcript;
            handleSend();
        };

        recognition.onend = () => {
            micBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        };
    } else {
        micBtn.style.display = "none";
    }

    // 📤 Send Message
    sendBtn.addEventListener("click", handleSend);
    chatInput.addEventListener("keypress", e => {
        if (e.key === "Enter") handleSend();
    });

    async function handleSend() {
        const text = chatInput.value.trim();
        if (!text) return;
        addMessage(text, "user");
        chatInput.value = "";

        try {
            const res = await fetch("/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message: text })
            });
            const data = await res.json();
            if (data.error) {
                addMessage(`Error: ${data.error}`, "bot");
            } else {
                addMessage(data.response || "Error getting reply", "bot");
            }
        } catch (error) {
            addMessage("Connection error. Please try again.", "bot");
        }
    }

    // 💬 Add message with Copy + Share
    function addMessage(text, type) {
        const msg = document.createElement("div");
        msg.className = `message ${type}`;
        msg.textContent = text;

        const actions = document.createElement("div");
        actions.className = "message-actions";

        const copyBtn = document.createElement("button");
        copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
        copyBtn.onclick = () => navigator.clipboard.writeText(text);

        const shareBtn = document.createElement("button");
        shareBtn.innerHTML = '<i class="fas fa-share-alt"></i>';
        shareBtn.onclick = () => {
            if (navigator.share) navigator.share({ text });
            else alert("Sharing not supported on this device");
        };

        actions.append(copyBtn, shareBtn);
        msg.appendChild(actions);
        chatMessages.appendChild(msg);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Add welcome message
    addMessage("Hello! I'm FinanceBot, your AI assistant for finance and tax questions. How can I help you today?", "bot");
});

// Global function for quick action cards
function askQuestion(question) {
    const chatInput = document.getElementById("chatInput");
    chatInput.value = question;
    chatInput.focus();
    
    // Trigger the send function
    const event = new KeyboardEvent('keypress', { key: 'Enter' });
    chatInput.dispatchEvent(event);
}
