# Developer Guide

This repository is a small Flask-based practice app for pandas challenges. It serves a browser UI where users can read instructions, edit a preprocessing/transformation function, and run it against either a base example, built-in test cases, or custom inputs.

## 1. Project overview

### What the app does
- Presents a list of pandas challenges in the browser.
- Lets users edit a solution in the page.
- Runs the user's function against:
  - a base example (the sample input shown in the UI),
  - the built-in test cases for that challenge,
  - optional custom cases entered in the UI.

### Tech stack
- Python 3.12+
- Flask
- pandas
- numpy
- scikit-learn
- plain HTML/CSS/JavaScript for the frontend

## 2. Repository structure

```text
Prepds_1997/
├── app.py                 # Flask app, challenge definitions, and evaluation logic
├── requirements.txt      # Python dependencies
├── test_indent.py         # Basic syntax/indentation smoke test
├── test_app.py            # API-level regression tests for base-case and custom-case runs
├── static/
│   ├── script.js          # Frontend logic for loading challenges and running solutions
│   └── styles.css         # UI styling
├── templates/
│   └── index.html         # Page layout
└── docs/
    └── DEVELOPER_GUIDE.md # This guide
```

## 3. Local setup

1. Open the project folder:
   ```bash
   cd /workspaces/Prepds_1997
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 4. Run the app

Start the Flask server:

```bash
source .venv/bin/activate
python app.py
```

Then open:

```text
http://127.0.0.1:5000/
```

## 5. How the app works

### Backend
The main server logic is in [app.py](../app.py).

Key pieces:
- `build_challenges()` creates the challenge catalog.
- `normalize_input()` converts dict-like data to pandas DataFrames.
- `serialize_challenge()` prepares challenge data for the UI.
- `expected_for_key()` contains expected-output validators used during grading.
- `/api/challenges` returns the list of challenges.
- `/api/challenge` returns one challenge by id.
- `/api/run` executes the user's submitted function and evaluates it.

### Frontend
The UI lives in:
- [templates/index.html](../templates/index.html)
- [static/script.js](../static/script.js)
- [static/styles.css](../static/styles.css)

The page supports:
- loading a challenge,
- editing a solution,
- running only the base case,
- running built-in test cases,
- adding custom JSON-based test inputs.

## 6. Testing

### Basic smoke test
```bash
python test_indent.py
```

### API regression tests
```bash
python -m unittest -q test_app.py
```

## 7. How to add a new challenge

New challenges are defined in [app.py](../app.py) inside `build_challenges()`.

Each challenge entry typically includes:
- `title`
- `difficulty`
- `instructions`
- `starter_code`
- `sample_input`
- `expected_key`
- `test_cases`

### Recommended pattern
Add your challenge to one of these lists:
- `prep_specs` for preprocessing tasks
- `manip_specs` for data manipulation tasks
- `model_specs` for modeling tasks

If your challenge needs a custom expected result, add a validator function near the top of [app.py](../app.py) and register it in `expected_for_key()`.

## 8. How custom test cases work

The app does not use a database for challenge cases. Instead:
- built-in cases are stored directly in [app.py](../app.py),
- custom user cases are entered in the UI and sent to the `/api/run` endpoint as JSON.

This keeps the app simple while still allowing ad-hoc testing.

## 9. Common troubleshooting

### The page does not load
- Make sure Flask is running on port `5000`.
- Confirm the server is reachable with:
  ```bash
  curl http://127.0.0.1:5000/
  ```

### The Run buttons do not appear to work
- Refresh the browser page.
- Check the browser console for JavaScript errors.
- Make sure the solution editor contains valid Python code.

### The backend raises an error
- Review the terminal output from `python app.py`.
- Confirm that your function is named correctly (for example, `preprocess` or `transform`).

## 10. Suggested workflow for new contributors

1. Read this guide.
2. Install dependencies.
3. Run the app locally.
4. Open the challenge page and inspect the starter code.
5. Implement the solution in the editor.
6. Run the base case first.
7. Run the built-in tests and any custom cases.
8. Update or add tests if you change backend behavior.

## 11. Notes for future changes

If you plan to expand the app, the easiest places to extend are:
- [app.py](../app.py) for new challenges and grading logic,
- [static/script.js](../static/script.js) for new UI behavior,
- [templates/index.html](../templates/index.html) for new UI sections,
- [static/styles.css](../static/styles.css) for layout and appearance.
