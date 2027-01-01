# synkup-deploy-ai-monika-negi — Notice Extractor

Reads messy campus placement notices (`.txt`) and extracts structured details into clean JSON for a campus placement coordinator.

## How to run

1. **Clone the repository and enter the folder**
   ```powershell
   git clone [https://github.com/monika7scripts/synkup-deploy-ai-monika-negi.git](https://github.com/monika7scripts/synkup-deploy-ai-monika-negi.git)
   cd synkup-deploy-ai-monika-negi
   ```
   *Expected output:* Clones the repo into `synkup-deploy-ai-monika-negi` and switches into it.

2. **Create a virtual environment and install dependencies**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
   *Note (Windows PowerShell):* If `Activate.ps1` is blocked by execution policy, skip activation and run:
   ```powershell
   .\.venv\Scripts\pip.exe install -r requirements.txt
   ```
   *Expected output:* Installs `pytest`, `google-genai`, `python-dotenv`, and their dependencies without errors.

3. **Configure your API key**
   ```powershell
   Copy-Item .env.example .env
   ```
   Open `.env` and replace `your_gemini_api_key_here` with your real `GEMINI_API_KEY` (or set `$env:GEMINI_API_KEY="your_key_here"` in PowerShell). Never commit `.env`.  
   *Expected output:* `.env` exists locally and `git status` does not list it.

4. **Run the offline failure-path test suite**
   ```powershell
   python -m pytest tests/test_failures.py
   ```
   *Expected output:*
   ```text
   10 passed in ~2s
   ```
   *(To run the full suite including live Gemini tests, run `python -m pytest`. Live tests may occasionally hit transient `503 UNAVAILABLE` spikes.)*

5. **Run the extractor on a sample notice**
   ```powershell
   python -c "from src.extract import read_notice, extract_notice; print(extract_notice(read_notice('01-inputs/input_1.txt'), '01-inputs/input_1.txt'))"
   ```
   *Expected output:* Prints a Python dict with extracted fields (`source_file`, `company_name`, `roles`, `location`, `ctc_raw`, etc.) plus `flags` such as `['deadline_missing', 'apply_link_missing']`, and appends a trace line to `run.log`.

## Common setup errors

- **Missing package:**
  ```text
  ModuleNotFoundError: No module named 'google'
  ```
  *Fix:* Run `pip install -r requirements.txt` (or `.\.venv\Scripts\pip.exe install -r requirements.txt`).

- **Missing API key:**
  ```text
  flags=['api_key_missing']
  ```
  *Fix:* Copy `.env.example` to `.env` and add a valid `GEMINI_API_KEY`.

## Handover

- **Who runs the tool:** Campus Placement Coordinator (or designated operator).
- **How often:** Once per batch of new plain-text (`.txt`) placement notices (typically weekly).
- **What it needs:** Python 3.12+, packages from `requirements.txt`, plain `.txt` notices (`<= 100,000` chars), and a valid `GEMINI_API_KEY` in `.env`.
- **How to stop it:** Press `Ctrl + C` in the terminal to stop a running command immediately. To disable the tool completely, remove or revoke `GEMINI_API_KEY` in `.env` / Google AI Studio.
- **Who to ask:** Monika Negi (Builder) for setup, API quota/`503` spikes, or extraction bugs (`https://github.com/monika7scripts/synkup-deploy-ai-monika-negi`).
