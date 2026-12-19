# synkup-deploy-ai-monika-negi
# notice extractor
builds a tool that reads messy campus notices and puts the details into a clean table. for: a campus placement coordinator.
## How to run
1. Clone this repo
2. Install dependencies:
   ```powershell
   pip install pytest pydantic google-genai
   ```
3. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY` (or set `$env:GEMINI_API_KEY="your_key_here"` in PowerShell)
4. Run the test suite:
   ```powershell
   python -m pytest
   ```
5. Run the extractor on a sample notice:
   ```powershell
   python -c "from src.extract import read_notice, extract_notice; print(extract_notice(read_notice('01-inputs/input_1.txt'), '01-inputs/input_1.txt'))"
   ```