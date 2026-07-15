const titleEl = document.getElementById('challenge-title');
const difficultyEl = document.getElementById('challenge-difficulty');
const categoryEl = document.getElementById('challenge-category');
const instructionsEl = document.getElementById('challenge-instructions');
const sampleInputEl = document.getElementById('sample-input');
const testsListEl = document.getElementById('tests-list');
const codeEditor = document.getElementById('code-editor');
const terminalOutput = document.getElementById('terminal-output');
const runBaseBtn = document.getElementById('run-base-btn');
const runTestsBtn = document.getElementById('run-tests-btn');
const resetBtn = document.getElementById('reset-btn');
const questionSelect = document.getElementById('question-select');
const customTestEditor = document.getElementById('custom-test-editor');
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

// Helper to get the current code from the textarea editor
function getCurrentEditorValue() {
  return codeEditor ? codeEditor.value : '';
}

// Helper to set code into the textarea editor
function setCurrentEditorValue(val) {
  const safeValue = val || '';
  if (codeEditor) {
    codeEditor.value = safeValue;
  }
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
  terminalOutput.textContent = 'Ready. Use Run base case for the sample input or Run tests for the built-in cases and your custom cases.';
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
  testsListEl.innerHTML = challenge.test_cases.map((test) => `<li><strong>${test.name}</strong><br>${test.input_data ? (typeof test.input_data === 'string' ? test.input_data : JSON.stringify(test.input_data)) : ''}</li>`).join('');
  setCurrentEditorValue(challenge.starter_code || '');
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

async function runChallenge(runMode = 'tests') {
  terminalOutput.textContent = runMode === 'base_case' ? 'Running base case...' : 'Running tests...';
  try {
    const customCases = [];
    const customText = customTestEditor ? customTestEditor.value.trim() : '';
    if (customText) {
      try {
        const parsed = JSON.parse(customText);
        if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
          customCases.push({ name: 'custom case', input_data: parsed });
        } else {
          throw new Error('Custom data must be a JSON object like {"col": [1, 2]}');
        }
      } catch (err) {
        terminalOutput.textContent = `Invalid custom test input.\n${err.message}`;
        return;
      }
    }

    const response = await fetch('/api/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code: getCurrentEditorValue(),
        question_id: currentChallengeId,
        run_mode: runMode,
        custom_cases: customCases
      })
    });

    const data = await response.json().catch(() => ({}));
    const summary = data.passed !== undefined ? `\n\nSummary: ${data.passed}/${data.total} tests passed.` : '';
    const output = data.output || 'No output.';

    if (!response.ok) {
      terminalOutput.textContent = `${output}${summary}`;
      return;
    }

    if (data.passed === data.total && data.total > 0) {
      saveCompletedChallenge(currentChallengeId);
      terminalOutput.textContent = `${output}${summary}\n\nCompleted: this question is now marked as done.`;
    } else {
      terminalOutput.textContent = `${output}${summary}`;
    }
  } catch (err) {
    console.error('Run request failed', err);
    terminalOutput.textContent = `Unable to run the tests.\n${err.message || 'Please refresh the page and try again.'}`;
  }
}

runBaseBtn.addEventListener('click', () => runChallenge('base_case'));
runTestsBtn.addEventListener('click', () => runChallenge('tests'));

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
      testsListEl.innerHTML = challenge.test_cases.map((test) => `<li><strong>${test.name}</strong><br>${test.input_data ? (typeof test.input_data === 'string' ? test.input_data : JSON.stringify(test.input_data)) : ''}</li>`).join('');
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
