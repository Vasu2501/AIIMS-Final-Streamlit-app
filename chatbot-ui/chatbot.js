const chatWindow = document.getElementById('chatWindow');
const chatForm = document.getElementById('chatForm');
const userInput = document.getElementById('userInput');
const suggestions = document.querySelectorAll('.suggestion, .nav-button');

const API_URL = 'http://127.0.0.1:8001/chat';
const sessionId = `web-${Date.now()}`;

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function formatInlineMarkdown(value) {
  let safe = escapeHtml(value);
  safe = safe.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  safe = safe.replace(/\*(.+?)\*/g, '<em>$1</em>');
  safe = safe.replace(/`(.+?)`/g, '<code>$1</code>');
  safe = safe.replace(/\[(.+?)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
  return safe;
}

function formatBotResponse(text) {
  const raw = String(text || '').trim();
  if (!raw) return '<p></p>';

  const lines = raw.split(/\r?\n/);
  let html = '';
  let listBuffer = [];
  let listType = null;
  let tableRows = [];

  const flushList = () => {
    if (!listBuffer.length) return;
    const tag = listType === 'ol' ? 'ol' : 'ul';
    html += `<${tag}>${listBuffer.map((item) => `<li>${formatInlineMarkdown(item)}</li>`).join('')}</${tag}>`;
    listBuffer = [];
    listType = null;
  };

  const flushTable = () => {
    if (tableRows.length < 2) return;

    const [header, ...rows] = tableRows;
    const headerCells = header.map((cell) => `<th>${formatInlineMarkdown(cell)}</th>`).join('');
    const body = rows
      .map((row) => `<tr>${row.map((cell) => `<td>${formatInlineMarkdown(cell)}</td>`).join('')}</tr>`)
      .join('');

    html += `<table><thead><tr>${headerCells}</tr></thead><tbody>${body}</tbody></table>`;
    tableRows = [];
  };

  const processLine = (line) => {
    const trimmed = line.trim();

    if (!trimmed) {
      flushList();
      return;
    }

    if (/^\|.*\|$/.test(trimmed)) {
      flushList();
      const cells = trimmed.split('|').slice(1, -1).map((cell) => cell.trim());
      if (cells.length > 1) {
        tableRows.push(cells);
      }
      return;
    }

    if (tableRows.length > 0 && !/^\|.*\|$/.test(trimmed)) {
      flushTable();
    }

    if (/^###\s+/.test(trimmed)) {
      flushList();
      html += `<h3>${formatInlineMarkdown(trimmed.replace(/^###\s+/, ''))}</h3>`;
      return;
    }

    if (/^##\s+/.test(trimmed)) {
      flushList();
      html += `<h2>${formatInlineMarkdown(trimmed.replace(/^##\s+/, ''))}</h2>`;
      return;
    }

    if (/^#\s+/.test(trimmed)) {
      flushList();
      html += `<h1>${formatInlineMarkdown(trimmed.replace(/^#\s+/, ''))}</h1>`;
      return;
    }

    if (/^[-*]\s+/.test(trimmed)) {
      flushTable();
      if (listType !== 'ul') {
        flushList();
        listType = 'ul';
      }
      listBuffer.push(trimmed.replace(/^[-*]\s+/, ''));
      return;
    }

    if (/^\d+\.\s+/.test(trimmed)) {
      flushTable();
      if (listType !== 'ol') {
        flushList();
        listType = 'ol';
      }
      listBuffer.push(trimmed.replace(/^\d+\.\s+/, ''));
      return;
    }

    flushList();
    html += `<p>${formatInlineMarkdown(trimmed)}</p>`;
  };

  lines.forEach((line) => {
    if (line.trim() === '---') {
      flushList();
      html += '<hr />';
      return;
    }
    processLine(line);
  });

  flushList();
  flushTable();

  return html;
}

function addMessage(text, sender = 'bot') {
  const message = document.createElement('div');
  message.className = `message ${sender}`;

  if (sender === 'bot') {
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.textContent = 'E';
    message.appendChild(avatar);
  }

  const bubble = document.createElement('div');
  bubble.className = 'bubble';

  if (sender === 'bot') {
    bubble.classList.add('formatted');
    bubble.innerHTML = formatBotResponse(text);
  } else {
    const paragraph = document.createElement('p');
    paragraph.textContent = text;
    bubble.appendChild(paragraph);
  }

  message.appendChild(bubble);

  chatWindow.appendChild(message);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function addTypingBubble() {
  const typing = document.createElement('div');
  typing.className = 'message bot';

  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = 'E';

  const bubble = document.createElement('div');
  bubble.className = 'bubble';

  const dots = document.createElement('div');
  dots.className = 'typing';
  dots.innerHTML = '<span></span><span></span><span></span>';

  bubble.appendChild(dots);
  typing.appendChild(avatar);
  typing.appendChild(bubble);
  typing.id = 'typingIndicator';
  chatWindow.appendChild(typing);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function removeTypingBubble() {
  const typing = document.getElementById('typingIndicator');
  if (typing) {
    typing.remove();
  }
}

function setInputValue(text) {
  userInput.value = text;
  userInput.focus();
  userInput.style.height = 'auto';
  userInput.style.height = `${Math.min(userInput.scrollHeight, 140)}px`;
}

async function sendMessage(messageText) {
  const text = messageText.trim();
  if (!text) return;

  addMessage(text, 'user');
  userInput.value = '';
  addTypingBubble();

  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        session_id: sessionId,
        query: text
      })
    });

    const data = await response.json();
    removeTypingBubble();

    if (!response.ok) {
      throw new Error(data.detail || 'Something went wrong.');
    }

    addMessage(data.response || 'I’m here to help you.', 'bot');
  } catch (error) {
    removeTypingBubble();
    addMessage('I had trouble connecting to the support assistant. Please check that the backend is running on port 8001.', 'bot');
    console.error(error);
  }
}

chatForm.addEventListener('submit', (event) => {
  event.preventDefault();
  sendMessage(userInput.value);
});

userInput.addEventListener('input', () => {
  userInput.style.height = 'auto';
  userInput.style.height = `${Math.min(userInput.scrollHeight, 140)}px`;
});

userInput.addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    sendMessage(userInput.value);
  }
});

suggestions.forEach((button) => {
  button.addEventListener('click', () => {
    const prompt = button.dataset.prompt;
    if (prompt) {
      setInputValue(prompt);
      if (button.classList.contains('nav-button')) {
        document.querySelectorAll('.nav-button').forEach((item) => item.classList.remove('is-active'));
        button.classList.add('is-active');
      }
    }
  });
});

window.addEventListener('DOMContentLoaded', () => {
  userInput.focus();
});
