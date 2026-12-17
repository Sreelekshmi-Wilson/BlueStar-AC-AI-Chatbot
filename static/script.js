document.addEventListener('DOMContentLoaded', () => {
  lucide.createIcons();

  const form = document.getElementById('chatForm');
  const input = document.getElementById('questionInput');
  const sendButton = document.getElementById('sendButton');
  const messages = document.getElementById('messages');
  const welcome = document.getElementById('welcome');
  const chatScroll = document.getElementById('chatScroll');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');

  const escapeHtml = (value) => value.replace(/[&<>'"]/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;'
  })[char]);

  function scrollToBottom() {
    chatScroll.scrollTop = chatScroll.scrollHeight;
  }

  function setProcessing(processing) {
    sendButton.disabled = processing;
    input.disabled = processing;
  }

  function addUserMessage(text) {
    welcome.style.display = 'none';
    const row = document.createElement('div');
    row.className = 'message-row user';
    row.innerHTML = `<div class="message-content"><div class="message-bubble"></div></div>`;
    row.querySelector('.message-bubble').textContent = text;
    messages.appendChild(row);
    scrollToBottom();
  }

  function addTyping() {
    const row = document.createElement('div');
    row.className = 'message-row assistant typing-row';
    row.innerHTML = `<div class="message-avatar"><i data-lucide="snowflake"></i></div><div class="message-content"><div class="message-bubble typing-bubble"><i></i><i></i><i></i></div></div>`;
    messages.appendChild(row);
    lucide.createIcons();
    scrollToBottom();
    return row;
  }

  function addAssistantMessage(answer, sources = []) {
    const row = document.createElement('div');
    row.className = 'message-row assistant';
    const sourceHtml = sources.length
      ? sources.map((page) => `<button class="source-chip" type="button">Manual · p. ${page}</button>`).join('')
      : '';
    row.innerHTML = `<div class="message-avatar"><i data-lucide="snowflake"></i></div>
      <div class="message-content">
        <div class="message-bubble"></div>
        <div class="message-meta">${sourceHtml}<button class="copy-button" type="button"><i data-lucide="copy"></i><span>Copy</span></button></div>
      </div>`;
    row.querySelector('.message-bubble').innerHTML = marked.parse(answer);
    const copyButton = row.querySelector('.copy-button');
    copyButton.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(answer);
        copyButton.querySelector('span').textContent = 'Copied';
        setTimeout(() => { copyButton.querySelector('span').textContent = 'Copy'; }, 1600);
      } catch (_) {
        copyButton.querySelector('span').textContent = 'Unable to copy';
      }
    });
    messages.appendChild(row);
    lucide.createIcons();
    scrollToBottom();
  }

  async function sendQuestion(question) {
    const text = question.trim();
    if (!text) return;

    addUserMessage(text);
    input.value = '';
    input.style.height = '42px';
    setProcessing(true);
    const typing = addTyping();

    try {
      const response = await fetch('/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({question: text})
      });
      const data = await response.json();
      typing.remove();

      if (!response.ok) throw new Error(data.error || 'The assistant could not complete your request.');
      addAssistantMessage(data.answer, data.sources || []);
    } catch (error) {
      typing.remove();
      addAssistantMessage(`I'm sorry — ${escapeHtml(error.message)} Please try again in a moment.`);
    } finally {
      setProcessing(false);
      input.focus();
    }
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    sendQuestion(input.value);
  });

  input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      sendQuestion(input.value);
    }
  });

  input.addEventListener('input', () => {
    input.style.height = '42px';
    input.style.height = `${Math.min(input.scrollHeight, 90)}px`;
  });

  document.querySelectorAll('[data-prompt]').forEach((button) => {
    button.addEventListener('click', () => sendQuestion(button.dataset.prompt));
  });

  function closeSidebar() {
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
  }

  document.getElementById('openSidebar').addEventListener('click', () => {
    sidebar.classList.add('open');
    overlay.classList.add('open');
  });
  document.getElementById('closeSidebar').addEventListener('click', closeSidebar);
  overlay.addEventListener('click', closeSidebar);

  function clearChat() {
    messages.innerHTML = '';
    welcome.style.display = '';
    input.value = '';
    closeSidebar();
  }

  document.getElementById('newChat').addEventListener('click', clearChat);
  document.getElementById('clearChat').addEventListener('click', clearChat);

  document.addEventListener('keydown', (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      clearChat();
      input.focus();
    }
  });

  input.focus();
});
