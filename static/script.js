const titleEl = document.getElementById('challenge-title');
const difficultyEl = document.getElementById('challenge-difficulty');
const categoryEl = document.getElementById('challenge-category');
const instructionsEl = document.getElementById('challenge-instructions');
const sampleInputEl = document.getElementById('sample-input');
const testsListEl = document.getElementById('tests-list');
const codeEditor = document.getElementById('code-editor');
const terminalOutput = document.getElementById('terminal-output');
const runBtn = document.getElementById('run-btn');
const resetBtn = document.getElementById('reset-btn');
const questionSelect = document.getElementById('question-select');
const tabButtons = document.querySelectorAll('.tab-btn');
const contentViews = document.querySelectorAll('.content-view');

let currentChallengeId = 1;
const COMPLETED_STORAGE_KEY = 'prepds1997.completed-challenges';

// --- Auto-indentation helpers for the in-page textarea editor ---
function insertTextAt(textarea, text) {
  const start = textarea.selectionStart;
  const end = textarea.selectionEnd;
  const before = textarea.value.substring(0, start);
  const after = textarea.value.substring(end);
  textarea.value = before + text + after;
  const caret = start + text.length;
  textarea.selectionStart = textarea.selectionEnd = caret;
  textarea.dispatchEvent(new Event('input'));
}

function getLineIndentation(text, pos) {
  // find start of current line
  let i = pos - 1;
  while (i >= 0 && text[i] !== '\n') i -= 1;
  i += 1;
  let indent = '';
  while (i < text.length && (text[i] === ' ' || text[i] === '\t')) {
    indent += text[i];
    i += 1;
  }
  return indent;
}

function handleTabKey(e) {
  // insert 4 spaces when Tab is pressed
  e.preventDefault();
  insertTextAt(e.target, '    ');
}

function handleEnterKey(e) {
  const ta = e.target;
  const start = ta.selectionStart;
  const val = ta.value;
  const currentLineIndent = getLineIndentation(val, start);
  // check if previous character before caret (ignoring trailing spaces) ends with ':'
  let j = start - 1;
  while (j >= 0 && val[j] === ' ') j -= 1;
  const needsExtra = j >= 0 && val[j] === ':';
  e.preventDefault();
  const toInsert = '\n' + currentLineIndent + (needsExtra ? '    ' : '');
  insertTextAt(ta, toInsert);
}

// attach handlers to the code editor element
function attachEditorHandlers() {
  if (!codeEditor) return;
  codeEditor.addEventListener('keydown', (e) => {
    if (e.key === 'Tab') return handleTabKey(e);
    if (e.key === 'Enter') return handleEnterKey(e);
  });
  // make Tab key insert spaces on focus as well
  codeEditor.setAttribute('spellcheck', 'false');
}

attachEditorHandlers();

// --- Lazy-load Monaco editor (loads on first focus) ---
let _monacoLoadPromise = null;
function loadMonacoOnce() {
  if (_monacoLoadPromise) return _monacoLoadPromise;
  _monacoLoadPromise = new Promise((resolve, reject) => {
    const loader = document.createElement('script');
    loader.src = 'https://unpkg.com/monaco-editor@0.34.1/min/vs/loader.js';
    loader.onload = () => {
      // eslint-disable-next-line no-undef
      require.config({ paths: { vs: 'https://unpkg.com/monaco-editor@0.34.1/min/vs' } });
      // eslint-disable-next-line no-undef
      require(['vs/editor/editor.main'], () => {
        try {
          const ta = document.getElementById('code-editor');
          // create container next to textarea
          const container = document.createElement('div');
          container.id = 'monaco-editor-container';
          container.style.height = ta.style.height || '100%';
          container.style.width = '100%';
          ta.parentNode.insertBefore(container, ta);
          // initialize monaco editor
          const editor = monaco.editor.create(container, {
            value: ta.value,
            language: 'python',
            theme: 'vs-dark',
            automaticLayout: true,
            minimap: { enabled: false },
            tabSize: 4
          });
          // hide textarea and attach getter
          ta.style.display = 'none';
          window._monacoEditor = editor;
          resolve(editor);
        } catch (err) {
          reject(err);
        }
      });
    };
    loader.onerror = reject;
    document.head.appendChild(loader);
  });
  return _monacoLoadPromise;
}

// trigger lazy load on first focus
codeEditor.addEventListener('focus', () => {
  if (window._monacoEditor) return;
  loadMonacoOnce().catch((err) => console.error('Monaco load failed', err));
});

// Helper to get current code from either the Monaco editor or the textarea
function getCurrentEditorValue() {
  if (window._monacoEditor) return window._monacoEditor.getValue();
  return codeEditor.value;
}

// Helper to set code into editor(s)
function setCurrentEditorValue(val) {
  if (window._monacoEditor) {
    window._monacoEditor.setValue(val);
  }
  codeEditor.value = val;
}

function setActiveTab(tabName) {
  tabButtons.forEach((btn) => btn.classList.toggle('active', btn.dataset.tab === tabName));
  contentViews.forEach((view) => view.classList.toggle('active', view.id === `${tabName}-view`));
}

function getCompletedChallenges() {
  try {
    const stored = localStorage.getItem(COMPLETED_STORAGE_KEY);
    return stored ? JSON.parse(stored) : [];
  } catch (error) {
    return [];
  }
}

function renderCompletedStatus() {
  const completed = new Set(getCompletedChallenges());
  Array.from(questionSelect.options).forEach((option) => {
    const id = Number(option.value);
    if (!Number.isNaN(id)) {
      const baseLabel = option.dataset.baseLabel || option.textContent;
      option.dataset.baseLabel = baseLabel;
      option.textContent = completed.has(id) ? `✓ ${baseLabel}` : baseLabel;
    }
  });
}

function saveCompletedChallenge(id) {
  const completed = new Set(getCompletedChallenges());
  completed.add(id);
  localStorage.setItem(COMPLETED_STORAGE_KEY, JSON.stringify([...completed]));
  renderCompletedStatus();
}

function clearTerminal() {
  terminalOutput.textContent = 'Ready. Click Run tests to verify your solution.';
}

tabButtons.forEach((btn) => {
  btn.addEventListener('click', () => setActiveTab(btn.dataset.tab));
});

async function loadChallenge(id = currentChallengeId) {
  const response = await fetch(`/api/challenge?id=${id}`);
  const challenge = await response.json();
  currentChallengeId = challenge.id;
  titleEl.textContent = challenge.title;
  difficultyEl.textContent = `Difficulty: ${challenge.difficulty}`;
  categoryEl.textContent = challenge.category;
  instructionsEl.textContent = challenge.instructions;
  sampleInputEl.textContent = challenge.sample_input;
  testsListEl.innerHTML = challenge.test_cases.map((test) => `<li><strong>${test.name}</strong><br>${test.input_data ? JSON.stringify(test.input_data) : ''}</li>`).join('');
  codeEditor.value = challenge.starter_code;
  clearTerminal();
  if (!questionSelect.querySelector(`option[value="${challenge.id}"]`)) {
    const option = document.createElement('option');
    option.value = challenge.id;
    option.textContent = `${challenge.id}. ${challenge.title}`;
    option.dataset.baseLabel = option.textContent;
    questionSelect.appendChild(option);
  }
  questionSelect.value = challenge.id;
  renderCompletedStatus();
}

questionSelect.addEventListener('change', (event) => {
  loadChallenge(parseInt(event.target.value, 10));
});

runBtn.addEventListener('click', async () => {
  terminalOutput.textContent = 'Running tests...';
  const response = await fetch('/api/run', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code: getCurrentEditorValue(), question_id: currentChallengeId })
  });
  const data = await response.json();
  const summary = data.passed !== undefined ? `\n\nSummary: ${data.passed}/${data.total} tests passed.` : '';
  const output = data.output || 'No output.';

  if (data.passed === data.total && data.total > 0) {
    saveCompletedChallenge(currentChallengeId);
    terminalOutput.textContent = `${output}${summary}\n\nCompleted: this question is now marked as done.`;
  } else {
    terminalOutput.textContent = `${output}${summary}`;
  }
});

resetBtn.addEventListener('click', () => {
  clearTerminal();
  loadChallenge(currentChallengeId);
});

window.addEventListener('DOMContentLoaded', async () => {
  setActiveTab('instructions');
  // Fetch all challenges in a single request and cache them locally to speed up load
  let CHALLENGES_CACHE = {};
  try {
    const resp = await fetch('/api/challenges');
    if (resp.ok) {
      const all = await resp.json();
      all.forEach((ch) => {
        CHALLENGES_CACHE[ch.id] = ch;
        const option = document.createElement('option');
        option.value = ch.id;
        option.textContent = `${ch.id}. ${ch.title}`;
        option.dataset.baseLabel = option.textContent;
        questionSelect.appendChild(option);
      });
    }
  } catch (err) {
    // fallback: request ids 1..50 individually (older behavior)
    for (let id = 1; id <= 50; id += 1) {
      try {
        const response = await fetch(`/api/challenge?id=${id}`);
        const challenge = await response.json();
        CHALLENGES_CACHE[challenge.id] = challenge;
        const option = document.createElement('option');
        option.value = challenge.id;
        option.textContent = `${challenge.id}. ${challenge.title}`;
        option.dataset.baseLabel = option.textContent;
        questionSelect.appendChild(option);
      } catch (e) {
        // ignore
      }
    }
  }

  // override loadChallenge to use CHALLENGES_CACHE
  const _origLoad = loadChallenge;
  window._CHALLENGES_CACHE = CHALLENGES_CACHE;
  window.loadChallenge = async function (id = currentChallengeId) {
    const cached = window._CHALLENGES_CACHE && window._CHALLENGES_CACHE[id];
    if (cached) {
      // reuse existing DOM update logic by copying challenge object locally
          const challenge = cached;
          currentChallengeId = challenge.id;
          titleEl.textContent = challenge.title;
          difficultyEl.textContent = `Difficulty: ${challenge.difficulty}`;
          categoryEl.textContent = challenge.category;
          instructionsEl.textContent = challenge.instructions;
          sampleInputEl.textContent = challenge.sample_input;
          testsListEl.innerHTML = challenge.test_cases.map((test) => `<li><strong>${test.name}</strong><br>${test.input_data ? JSON.stringify(test.input_data) : ''}</li>`).join('');
          setCurrentEditorValue(challenge.starter_code);
      clearTerminal();
      questionSelect.value = challenge.id;
      renderCompletedStatus();
      return;
    }
    // fallback to original loader
    return _origLoad(id);
  };

  renderCompletedStatus();
  loadChallenge(1);
});
