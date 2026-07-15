# Prepds_1997

Prepds_1997 is a small Flask web app for practicing pandas data-preprocessing and data-manipulation challenges in the browser.

## Repository structure

```text
Prepds_1997/
├── app.py                # Flask app and challenge definitions
├── requirements.txt     # Python dependencies
├── test_indent.py        # Basic indentation/syntax smoke test
├── static/
│   ├── script.js         # Frontend logic for the challenge UI
│   └── styles.css        # Styling for the app
└── templates/
    └── index.html        # Main webpage layout
```

## Setup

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

## Run the webpage

1. Activate the environment if needed:
   ```bash
   source .venv/bin/activate
   ```
2. Start the Flask app:
   ```bash
   python app.py
   ```
3. Open the app in your browser:
   ```text
   http://127.0.0.1:5000/
   ```

## Optional checks

You can run the small syntax/indentation smoke test with:

```bash
python test_indent.py
```

## Developer documentation

For a more complete guide covering architecture, testing, challenge authoring, and troubleshooting, see [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md).
