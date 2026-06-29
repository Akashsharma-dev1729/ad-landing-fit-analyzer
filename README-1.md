# Ad-to-Landing Page Fit Analyzer

A focused, production-ready mini-tool that analyzes the **messaging fit** between ad creative and landing page experience.

Built as a practical exercise in product judgment, clean code, and effective use of LLMs.

## What It Does

Given ad copy and key landing page content, it generates a **prioritized gap report** covering:

- Persona alignment
- Above-the-fold promise & speed claims
- Offer, discount & guarantee framing
- Social proof & credibility signals
- Objection handling
- Tone & emotional continuity

For every gap it returns:
- Specific evidence quoted from ad vs page
- Alignment score (0–10)
- Impact + Effort rating
- Clear recommendation
- Ready-to-run **A/B test experiment brief**

It also outputs a high-quality prompt you can paste into Claude, GPT-4o, or Grok for deeper analysis (especially useful with screenshots).

## Why This Approach (Design Decisions)

Most AI-powered audit tools produce generic advice. I wanted something more useful:

- **Heuristics first, LLM second**: The core analysis runs deterministically using domain-specific patterns. This makes it fast, reliable, and explainable. It surfaces real high-impact leaks that experienced CROs look for.
- **Strong experiment briefs**: Every recommendation includes a testable hypothesis — this is what actually moves the needle in real work.
- **LLM as a power-up, not the engine**: The tool generates an excellent context-rich prompt. This is often more effective than forcing everything through an LLM call.
- **Single-file design**: Maximum usability. One file you can understand, run, and modify in minutes.

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the realistic built-in example
python fit_analyzer.py example

# 3. Analyze your own content
python fit_analyzer.py analyze

# 4. Quick interactive mode
python fit_analyzer.py interactive
```

## Example Output (Built-in Supplement Example)

**Overall Fit Score: 61/100**

High-impact gaps detected:
- **Above-the-Fold Promise & Speed Claim** — Ad promises “Clinically Proven Joint Relief in Just 14 Days”, page has no timeline or speed language.
- **Offer & Guarantee Framing** — Ad heavily promotes “Buy 2, Get 1 FREE + 60-day guarantee”, page buries a weaker version.
- Persona and tone continuity issues.

Every gap includes specific evidence, impact rating, and a concrete experiment brief.

## Architecture & Code Quality

- Single, well-structured Python file (`fit_analyzer.py`)
- Uses `dataclasses`, `click`, and `rich` for clean CLI output
- Domain-specific pattern matching for proof, urgency, persona, and offers
- Clear separation between analysis logic and presentation
- Generates excellent context for frontier LLMs

## Limitations (Being Transparent)

- Text input only (no live URL crawling in this version)
- Heuristics are strong but not perfect — this is why it also produces a strong LLM prompt
- Best results when user pastes key sections (hero, benefits, proof, CTA)

## Future Improvements (Easy Next Steps)

- Add URL fetching + HTML parsing
- Support for screenshot descriptions + vision models
- Multi-ad angle clustering
- Export to CSV / Notion
- Web UI version (Streamlit/Gradio)

---

**Built as a focused exercise in product thinking and pragmatic tool-building.**

If you're reviewing this for an interview/role:  
I prioritized real usefulness and clean execution over over-engineering. The tool is immediately runnable and solves a genuine pain point for growth teams. Happy to discuss design trade-offs, how I chose the heuristics, or how I would productionize it further.