document.getElementById('chat-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const input = document.getElementById('user-input');
    const question = input.value.trim();
    if (!question) return;

    addMessage(question, 'user');

    input.value = '';
    input.disabled = true;

    try {
        const response = await fetch('/qa', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question })
        });

        const data = await response.json();
        const answer = data.answer;

        addMessage(answer, 'bot');
    } catch (err) {
        console.error('Error:', err);
        addMessage('Sorry, something went wrong.', 'bot');
    } finally {
        input.disabled = false;
        input.focus();
    }
});

function addMessage(text, sender) {
    const messagesDiv = document.getElementById('messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    messageDiv.textContent = text;
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}
