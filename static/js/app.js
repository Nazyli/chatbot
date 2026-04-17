const box = document.getElementById("chat-box");


// ======================
// RENDER HISTORY
// ======================
function renderHistory() {

    chatHistory.forEach(item => {

        const cls = item.role === "user" ? "user" : "bot";

        box.innerHTML += `
            <div class="msg ${cls}">
                <div class="bubble">
                    ${item.message}
                    <div class="chat-time">${item.time}</div>
                </div>
            </div>
        `;
    });

    box.scrollTop = box.scrollHeight;
}

renderHistory();


// ======================
// SEND CHAT
// ======================
async function sendChat() {

    const input = document.getElementById("message");
    const msg = input.value.trim();

    if (!msg) return;

    const now = new Date().toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit'
    });

    // tampil user
    box.innerHTML += `
        <div class="msg user">
            <div class="bubble">
                ${msg}
                <div class="chat-time">${now}</div>
            </div>
        </div>
    `;

    input.value = "";

    const botId = "bot_" + Date.now();

    box.innerHTML += `
        <div class="msg bot">
            <div class="bubble">
                <span id="${botId}"></span>
                <div class="chat-time">${now}</div>
            </div>
        </div>
    `;

    box.scrollTop = box.scrollHeight;

    const res = await fetch('/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            message: msg
        })
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder();

    while (true) {

        const { done, value } = await reader.read();

        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split("\n");

        for (let line of lines) {

            if (line.startsWith("data: ")) {

                const jsonText = line.replace("data: ", "").trim();

                if (jsonText) {

                    const data = JSON.parse(jsonText);

                    if (data.token) {
                        document.getElementById(botId).innerHTML += data.token;
                        box.scrollTop = box.scrollHeight;
                    }
                }
            }
        }
    }
}