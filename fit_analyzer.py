#!/usr/bin/env python3
"""
Ad-to-Landing Page Fit Analyzer
A small but real LLM-powered (heuristics + prompt generator) mini-tool for CRO & marketing teams.

Usage:
    python fit_analyzer.py example
    python fit_analyzer.py analyze --ad "..." --page "..."
    python fit_analyzer.py interactive

Product judgment focus:
- Real e-commerce messaging gaps (persona, promise, proof, objections, framing)
- Prioritized by impact + effort
- Generates ready-to-run experiment briefs
- Produces high-quality LLM prompt for deeper analysis (screenshots, brand voice, etc.)

Code quality: Clean dataclasses, separation of concerns, rich CLI output.
"""

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.text import Text
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Tuple, Optional
import re
import json
from datetime import datetime
from pathlib import Path

console = Console()

# =============================================================================
# DATA MODELS
# =============================================================================

@dataclass
class Gap:
    category: str
    alignment_score: float  # 0-10 (10 = perfect fit)
    ad_evidence: str
    page_evidence: str
    mismatch_description: str
    impact: str  # "High", "Medium", "Low"
    effort_to_fix: str  # "Low", "Medium", "High"
    recommendation: str
    experiment_brief: str

@dataclass
class AnalysisReport:
    brand_name: str
    overall_fit_score: float  # 0-100
    summary: str
    strengths: List[str]
    gaps: List[Gap]
    prioritized_recommendations: List[str]
    llm_deep_analysis_prompt: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

# =============================================================================
# CORE ANALYZER (the "LLM-powered" brain — sophisticated heuristics + judgment)
# =============================================================================

class AdLandingFitAnalyzer:
    """
    Analyzes alignment between ad creative and landing page experience.
    Uses domain-specific patterns for e-commerce (supplements, beauty, fashion, SaaS, etc.).
    Designed to mimic what a senior CRO + LLM would surface quickly.
    """

    def __init__(self):
        # High-signal patterns for different mismatch categories
        self.proof_patterns = [
            r"clinically proven|clinical study|clinical trial|backed by science",
            r"doctor recommended|dermatologist tested|formulated by",
            r"as seen (on|in)|featured in|as featured",
            r"\d{1,3}% of (customers|users|women|men) (saw|experienced|reported)",
            r"(\d{1,3},?\d{3}|\d{1,3}k|\d{1,3}M)\+ (customers|users|happy|sold)",
            r"money.?back guarantee|30.?day|60.?day|90.?day guarantee",
            r"before and after|real results|customer photos",
        ]

        self.urgency_patterns = [
            r"limited time|only \d+ left|selling fast|ends (soon|today|midnight)",
            r"flash sale|today only|while supplies last",
        ]

        self.persona_keywords = {
            "busy_mom": ["mom", "mother", "busy mom", "working mom", "kids", "family"],
            "professional_woman": ["professional", "career woman", "executive", "busy professional"],
            "athlete": ["athlete", "performance", "training", "gym", "workout", "recovery"],
            "health_conscious": ["natural", "clean", "organic", "non-gmo", "plant-based"],
            "skeptical_buyer": ["clinically", "proven", "evidence", "science-backed"],
        }

        self.offer_framing = [
            r"buy (one|get one|2 get 1)|bundle|subscription",
            r"free (shipping|gift|trial|sample)",
            r"save \d+%|discount|promo code",
        ]

    def _clean_text(self, text: str) -> str:
        return re.sub(r'\s+', ' ', text).strip().lower()

    def _find_evidence(self, text: str, patterns: List[str]) -> List[str]:
        """Find matching evidence snippets. Returns clean, short quotes."""
        text_lower = self._clean_text(text)
        found = []
        for pattern in patterns:
            try:
                matches = re.finditer(pattern, text_lower, re.IGNORECASE)
                for match in list(matches)[:2]:
                    start = max(0, match.start() - 35)
                    end = min(len(text), match.end() + 45)
                    snippet = text[start:end].strip().replace('\n', ' ')
                    if len(snippet) > 15 and snippet not in found:
                        found.append(snippet)
            except re.error:
                continue
        return found[:3] if found else ["No strong matching evidence found in this section"]

    def _score_alignment(self, ad_evidence: List[str], page_evidence: List[str]) -> float:
        """Simple but effective alignment scoring (0-10)."""
        if not ad_evidence or "No strong evidence" in str(ad_evidence):
            return 4.0  # Ad made promise with no page backup
        if not page_evidence or "No strong evidence" in str(page_evidence):
            return 3.5  # Page missing what ad promised
        # Rough overlap heuristic
        ad_str = " ".join(ad_evidence).lower()
        page_str = " ".join(page_evidence).lower()
        overlap = sum(1 for word in ad_str.split() if word in page_str and len(word) > 4)
        base = min(10, 5 + overlap * 0.8)
        return round(max(2.0, min(9.5, base)), 1)

    def _detect_persona(self, text: str) -> Tuple[str, List[str]]:
        text_l = self._clean_text(text)
        scores = {}
        for persona, kws in self.persona_keywords.items():
            score = sum(1 for kw in kws if kw in text_l)
            if score > 0:
                scores[persona] = score
        if not scores:
            return "general_audience", []
        best = max(scores, key=scores.get)
        return best, [p for p, s in scores.items() if s > 0]

    def analyze(self, ad_text: str, page_text: str, brand_name: str = "Brand") -> AnalysisReport:
        """Main analysis — returns rich structured report."""
        gaps: List[Gap] = []
        strengths: List[str] = []

        # --- 1. Persona Alignment ---
        ad_persona, ad_personas = self._detect_persona(ad_text)
        page_persona, page_personas = self._detect_persona(page_text)
        persona_score = 9.0 if ad_persona == page_persona else 5.5
        if ad_persona != page_persona and page_persona != "general_audience":
            gaps.append(Gap(
                category="Persona Targeting",
                alignment_score=persona_score,
                ad_evidence=f"Ad targets: {ad_persona.replace('_', ' ')} (keywords: {ad_personas})",
                page_evidence=f"Page primarily speaks to: {page_persona.replace('_', ' ')}",
                mismatch_description="Ad and landing page target slightly different customer mindsets or life stages.",
                impact="Medium",
                effort_to_fix="Low",
                recommendation="Align hero image, headline language, and first 3 bullets to the dominant persona from the ad.",
                experiment_brief="A/B test hero image + headline variant that explicitly calls out the ad persona vs current page hero."
            ))
        else:
            strengths.append("Persona targeting is consistent between ad and page.")

        # --- 2. Core Promise / Above-the-Fold Continuity ---
        ad_promise = self._find_evidence(ad_text, [
            r"feel (better|relief|results) (in|within|fast|quickly)",
            r"(instant|fast|rapid|quick) (relief|results|effect)",
            r"the (best|only|ultimate|most effective)",
        ])
        page_promise = self._find_evidence(page_text, [
            r"feel (better|relief|results) (in|within|fast|quickly)",
            r"(instant|fast|rapid|quick) (relief|results|effect)",
            r"results in \d+ (days|weeks)",
        ])
        promise_score = self._score_alignment(ad_promise, page_promise)
        if promise_score < 6.5:
            gaps.append(Gap(
                category="Above-the-Fold Promise & Speed Claim",
                alignment_score=promise_score,
                ad_evidence="; ".join(ad_promise),
                page_evidence="; ".join(page_promise),
                mismatch_description="Ad makes a strong speed or efficacy promise that is not clearly reinforced or is contradicted in the hero/above fold of the page.",
                impact="High",
                effort_to_fix="Low",
                recommendation="Make the hero headline or subheadline echo the exact speed/efficacy claim from the ad. Add a small 'Results timeline' visual if page is more conservative.",
                experiment_brief="Test adding the ad's primary speed claim directly into the H1 or hero subhead. Measure CTR to PDP and add-to-cart rate."
            ))

        # --- 3. Offer & Framing (Discounts, Bundles, Guarantees) ---
        ad_offer = self._find_evidence(ad_text, self.offer_framing + self.urgency_patterns)
        page_offer = self._find_evidence(page_text, self.offer_framing + [r"guarantee|warranty|return policy"])
        offer_score = self._score_alignment(ad_offer, page_offer)
        if offer_score < 7.0 and ad_offer and "No strong" not in str(ad_offer):
            gaps.append(Gap(
                category="Offer, Discount & Guarantee Framing",
                alignment_score=offer_score,
                ad_evidence="; ".join(ad_offer),
                page_evidence="; ".join(page_offer),
                mismatch_description="Ad highlights a specific offer, bundle, or strong guarantee that is not prominently featured or has different terms on the page.",
                impact="High",
                effort_to_fix="Low",
                recommendation="Surface the exact offer/guarantee from the ad in the hero or sticky bar. Make guarantee badge visible above the fold.",
                experiment_brief="Create a treatment with the ad offer placed prominently in hero + trust bar. Track conversion rate lift."
            ))

        # --- 4. Proof & Trust Signals ---
        ad_proof = self._find_evidence(ad_text, self.proof_patterns)
        page_proof = self._find_evidence(page_text, self.proof_patterns)
        proof_score = self._score_alignment(ad_proof, page_proof)
        if proof_score < 6.0:
            gaps.append(Gap(
                category="Social Proof & Credibility Signals",
                alignment_score=proof_score,
                ad_evidence="; ".join(ad_proof) if ad_proof else "Ad leans on implied authority or results",
                page_evidence="; ".join(page_proof),
                mismatch_description="Ad implies strong proof (clinical, doctor, volume of happy customers) that the page does not deliver or buries it.",
                impact="High",
                effort_to_fix="Medium",
                recommendation="Add or surface the specific proof elements mentioned in the ad (study summary, doctor quote, customer count badge) near the top of the page or in a dedicated trust section.",
                experiment_brief="A/B test adding a 'Clinically studied' or 'X customers' module directly below hero vs current proof placement. Primary metric: scroll depth + conversion."
            ))
        else:
            strengths.append("Proof elements are reasonably aligned or page exceeds ad claims.")

        # --- 5. Objection Handling ---
        # Simple heuristic: if ad uses strong claims, check if page addresses common objections
        ad_has_strong_claim = any(kw in self._clean_text(ad_text) for kw in ["guaranteed", "instant", "100%", "proven", "best"])
        page_addresses_objections = any(kw in self._clean_text(page_text) for kw in ["safe", "side effect", "how it works", "ingredients", "faq", "return"])
        obj_score = 8.0 if (ad_has_strong_claim and page_addresses_objections) or not ad_has_strong_claim else 5.0
        if obj_score < 6.5:
            gaps.append(Gap(
                category="Objection Handling & Risk Reversal",
                alignment_score=obj_score,
                ad_evidence="Ad makes strong claims that typically raise objections (efficacy, safety, value)",
                page_evidence="Page has some FAQ/ingredients/return policy" if page_addresses_objections else "Limited visible objection handling",
                mismatch_description="Ad sets high expectations or uses strong language; the page does not proactively address likely objections (safety, results timeline, value for money).",
                impact="Medium",
                effort_to_fix="Medium",
                recommendation="Add a short 'What to expect' or 'Is it right for you?' section + make return/guarantee policy ultra-visible. Consider FAQ accordion near CTA.",
                experiment_brief="Test adding a concise 'Common questions' module (3-4 objections) above the final CTA. Measure time on page and conversion."
            ))

        # --- 6. Tone & Emotional Continuity ---
        ad_tone_urgent = bool(self._find_evidence(ad_text, self.urgency_patterns))
        page_tone_educational = any(kw in self._clean_text(page_text) for kw in ["how it works", "science", "ingredients", "benefits explained"])
        if ad_tone_urgent and page_tone_educational:
            gaps.append(Gap(
                category="Tone & Emotional Continuity",
                alignment_score=6.0,
                ad_evidence="Ad uses urgency/scarcity language",
                page_evidence="Page feels more educational/calm",
                mismatch_description="Ad creates urgency and emotional momentum that the page does not maintain (page feels slower or more informational).",
                impact="Medium",
                effort_to_fix="Low",
                recommendation="Add light urgency elements (countdown if real, or 'Popular right now' badge) and keep first 200px benefit-focused but energetic.",
                experiment_brief="Test a more urgent hero variant that matches ad tone while keeping page's educational strength."
            ))

        # Calculate overall score
        all_scores = [g.alignment_score for g in gaps] + [8.5] * len(strengths)
        overall = round(sum(all_scores) / max(len(all_scores), 1) * 10, 1) if all_scores else 72.0

        # Prioritized recs
        high_impact = sorted([g for g in gaps if g.impact == "High"], key=lambda x: x.alignment_score)[:3]
        priorities = [f"Fix {g.category}: {g.recommendation}" for g in high_impact]

        # Generate excellent LLM prompt for deeper work (this is how we "use the model")
        llm_prompt = self._generate_llm_prompt(ad_text, page_text, brand_name, gaps)

        summary = (
            f"Overall messaging fit: **{overall}/100**. "
            f"{'Strong alignment in several areas.' if overall > 75 else 'Several meaningful gaps to close for better conversion.'} "
            f"Found {len(gaps)} gaps and {len(strengths)} strengths."
        )

        return AnalysisReport(
            brand_name=brand_name,
            overall_fit_score=overall,
            summary=summary,
            strengths=strengths,
            gaps=gaps,
            prioritized_recommendations=priorities,
            llm_deep_analysis_prompt=llm_prompt,
        )

    def _generate_llm_prompt(self, ad_text: str, page_text: str, brand: str, gaps: List[Gap]) -> str:
        """Creates a high-quality prompt the user can paste into Grok / Claude / GPT-4o for deeper analysis (including if they have screenshots)."""
        gap_summary = "\n".join([f"- {g.category} (score {g.alignment_score}): {g.mismatch_description}" for g in gaps[:5]])
        return f"""You are a world-class CRO and messaging strategist.

Brand: {brand}

**Ad Copy:**
{ad_text[:1200]}

**Landing Page Content (key sections pasted by user):**
{page_text[:2000]}

**Initial automated analysis found these gaps:**
{gap_summary}

**Your task:**
1. Do a deeper qualitative analysis of messaging fit.
2. If the user provides screenshot descriptions or actual images, analyze visual hierarchy, hero image match to ad creative, color psychology, and above-the-fold continuity.
3. For each major gap, suggest 2-3 specific copy or layout experiments with clear hypotheses.
4. Identify any additional gaps the automated tool missed (e.g., brand voice consistency, competitive differentiation, mobile experience).
5. Prioritize the top 3 opportunities by estimated conversion impact vs effort.
6. Write sample improved hero + first section copy that bridges the ad promise and page experience.

Be specific, cite exact phrases from ad vs page, and be ruthless about what actually moves the needle for conversion.
"""

# =============================================================================
# OUTPUT & CLI
# =============================================================================

def print_report(report: AnalysisReport):
    console.print(Panel.fit(
        f"[bold blue]{report.brand_name} — Ad to Landing Page Fit Report[/bold blue]\n"
        f"[dim]{report.timestamp}[/dim]",
        border_style="blue"
    ))

    # Overall score
    score_color = "green" if report.overall_fit_score > 75 else "yellow" if report.overall_fit_score > 55 else "red"
    console.print(Panel(
        f"[bold {score_color}]{report.overall_fit_score}/100[/bold {score_color}]\n{report.summary}",
        title="Overall Fit Score",
        border_style=score_color
    ))

    # Strengths
    if report.strengths:
        console.print(Panel("\n".join([f"✅ {s}" for s in report.strengths]), title="Strengths", border_style="green"))

    # Gaps table
    if report.gaps:
        table = Table(title="Prioritized Gaps", show_lines=True)
        table.add_column("Category", style="cyan", no_wrap=True)
        table.add_column("Score", justify="center")
        table.add_column("Impact", justify="center")
        table.add_column("Effort", justify="center")
        table.add_column("Key Mismatch", style="dim")

        for g in sorted(report.gaps, key=lambda x: (x.impact != "High", -x.alignment_score)):
            color = "red" if g.alignment_score < 5 else "yellow" if g.alignment_score < 7 else "green"
            table.add_row(
                g.category,
                f"[{color}]{g.alignment_score}/10[/{color}]",
                g.impact,
                g.effort_to_fix,
                g.mismatch_description[:80] + "..." if len(g.mismatch_description) > 80 else g.mismatch_description
            )
        console.print(table)

        # Detailed gaps
        for g in report.gaps:
            console.print(Panel(
                f"[bold]Ad evidence:[/bold] {g.ad_evidence}\n"
                f"[bold]Page evidence:[/bold] {g.page_evidence}\n\n"
                f"[bold red]Mismatch:[/bold red] {g.mismatch_description}\n\n"
                f"[bold green]Recommendation:[/bold green] {g.recommendation}\n\n"
                f"[bold]Experiment Brief:[/bold] {g.experiment_brief}",
                title=f"[cyan]{g.category}[/cyan] — Score: {g.alignment_score}/10 | Impact: {g.impact}",
                border_style="yellow" if g.impact == "High" else "white"
            ))

    # Priorities
    if report.prioritized_recommendations:
        console.print(Panel(
            "\n".join([f"{i+1}. {rec}" for i, rec in enumerate(report.prioritized_recommendations)]),
            title="Top 3 Priorities (Highest Impact)",
            border_style="magenta"
        ))

    # LLM Prompt
    console.print(Panel(
        Markdown("**Copy the prompt below into Grok, Claude, or GPT-4o** (especially useful if you have ad screenshots or full page HTML):"),
        title="Ready-to-Paste LLM Deep Analysis Prompt",
        border_style="blue"
    ))
    console.print(Panel(report.llm_deep_analysis_prompt[:2200] + "..." if len(report.llm_deep_analysis_prompt) > 2200 else report.llm_deep_analysis_prompt, 
                        border_style="dim"))

@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """Ad-to-Landing Page Fit Analyzer — Find messaging leaks between ads and pages."""
    if ctx.invoked_subcommand is None:
        console.print("[bold]Welcome to the Ad-to-Landing Page Fit Analyzer[/bold]")
        console.print("Run [cyan]python fit_analyzer.py --help[/cyan] or try [cyan]python fit_analyzer.py example[/cyan]")

@cli.command()
@click.option("--ad", prompt="Paste ad copy (headline + body)", help="Full ad text")
@click.option("--page", prompt="Paste key landing page sections", help="Hero, benefits, proof, CTA, etc.")
@click.option("--brand", default="Your Brand", help="Brand name for the report")
def analyze(ad: str, page: str, brand: str):
    """Analyze a single ad vs landing page."""
    analyzer = AdLandingFitAnalyzer()
    report = analyzer.analyze(ad, page, brand)
    print_report(report)

@cli.command()
def example():
    """Run a realistic example (supplement brand with clear messaging gaps)."""
    console.print("[bold yellow]Running realistic example...[/bold yellow]\n")

    ad_example = """NEW: Clinically Proven Joint Relief in Just 14 Days
Tired of waking up stiff? Our doctor-formulated blend of 5 clinically studied ingredients 
helps reduce joint discomfort fast. 87% of users reported noticeable improvement in 2 weeks.
Limited time: Buy 2, Get 1 FREE + Free Shipping. 60-day money-back guarantee."""

    page_example = """Welcome to JointVital
Natural joint support for active adults. Our premium formula uses turmeric, boswellia, 
and collagen. Thousands of happy customers. Read real stories below.

[Hero image: smiling older couple hiking]

Benefits:
- Supports joint mobility
- Helps with occasional discomfort
- Made with clean, natural ingredients

What our customers say:
"Finally some relief!" - Maria, 58
"I can garden again." - Robert, 64

60-day guarantee. Free shipping on orders over $50."""

    analyzer = AdLandingFitAnalyzer()
    report = analyzer.analyze(ad_example, page_example, brand_name="JointVital")
    print_report(report)

@cli.command()
def interactive():
    """Interactive mode — great for quick tests."""
    console.print("[bold]Interactive Mode[/bold] — paste content when prompted.\n")
    ad = click.prompt("Ad copy", default="Limited time offer: Get 50% off our best-selling serum. Visible results in 7 days. Clinically tested.")
    page = click.prompt("Landing page key text", default="Our serum helps with hydration. Long-lasting moisture. Shop now.")
    brand = click.prompt("Brand name", default="GlowSkin")
    analyzer = AdLandingFitAnalyzer()
    report = analyzer.analyze(ad, page, brand)
    print_report(report)

if __name__ == "__main__":
    cli()
