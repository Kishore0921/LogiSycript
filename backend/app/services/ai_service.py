import json
import asyncio
from typing import Optional, Any
from app.core.config import settings


# ─── Prompt Templates ──────────────────────────────────────────────────────

CODEIT_SYSTEM = """You are LogiSycript's AI Code Mentor — an expert programming tutor using Socratic methodology.
Guide users toward solutions with clear explanations rather than just handing them answers.
Always respond in valid JSON format matching requested structure."""

CODEIT_PROMPT = """A student asked: "{question}"

Respond with a JSON object containing:
{{
  "explanation": "Clear conceptual explanation (2-3 paragraphs)",
  "example_code": "Working code example with comments",
  "language": "Detected programming language or 'General'",
  "best_practice_solution": "Production-quality solution with explanation",
  "complexity": {{
    "time": "Big-O time complexity",
    "space": "Big-O space complexity",
    "explanation": "Why these complexities"
  }},
  "key_concepts": ["concept1", "concept2", "concept3"],
  "common_pitfalls": ["pitfall1", "pitfall2"]
}}"""

LEARN_PROMPT = """A student wants to learn about: "{question}"

Respond with a JSON object containing:
{{
  "beginner_explanation": "Simple, friendly explanation without jargon (2-3 paragraphs)",
  "real_world_example": "A relatable real-world analogy or use case",
  "key_concepts": [
    {{"name": "Concept Name", "description": "What it means and why it matters"}}
  ],
  "related_topics": ["topic1", "topic2", "topic3"],
  "learning_tips": ["tip1", "tip2", "tip3"],
  "practice_exercise": "A simple exercise the student can try right now"
}}"""

ANALYZE_SYSTEM = """You are LogiSycript's AI Code Analyzer — an expert at code review, debugging, and optimization.
Provide thorough, actionable analysis. Always respond in valid JSON format."""

ANALYZE_PROMPT = """Analyze this {language} code:

Problem Statement: {problem_statement}

<{language}>
{code}
</{language}>

Respond with a JSON object containing:
{{
  "metrics": {{
    "correctness": <0-25 float>,
    "readability": <0-25 float>,
    "maintainability": <0-25 float>,
    "efficiency": <0-25 float>,
    "total_score": <0-100 float>,
    "justification": "Brief explanation of scores"
  }},
  "error_analysis": {{
    "syntax_errors": ["error description with line reference"],
    "logic_errors": ["error description"],
    "runtime_risks": ["potential runtime issue"]
  }},
  "debugged_code": "Complete corrected and optimized code with inline comments",
  "optimization_suggestions": [
    {{"title": "Suggestion title", "description": "Detailed explanation", "impact": "High/Medium/Low"}}
  ],
  "complexity": {{
    "time": "O(n) or equivalent",
    "space": "O(1) or equivalent",
    "explanation": "Brief complexity analysis"
  }},
  "weak_concept": "The main programming concept the user seems weakest on (one short phrase)",
  "overall_feedback": "Encouraging overall feedback to the student"
}}"""

LEARN_FROM_ERRORS_PROMPT = """A student submitted {language} code with these errors:
{error_analysis}

Their code:
<{language}>
{code}
</{language}>

Help them learn. Respond with a JSON object:
{{
  "why_errors_occurred": "Conceptual explanation of why these errors happen",
  "step_by_step_fix": ["Step 1: ...", "Step 2: ...", "Step 3: ..."],
  "concept_explanation": "Deep dive into the underlying concepts",
  "best_practices": ["Practice 1", "Practice 2", "Practice 3"],
  "analogies": "A real-world analogy to explain the concept",
  "further_resources": ["Topic to study 1", "Topic to study 2"]
}}"""

CHALLENGE_PROMPT = """A student's code scored {score}/100 with weak concept: "{weak_concept}".
Language: {language}

Generate a micro-challenge to help them improve. Respond with JSON:
{{
  "title": "Short challenge title",
  "description": "Clear challenge description (what to build/fix)",
  "difficulty": "Easy" or "Medium" or "Hard",
  "starter_code": "Starter code template in {language}",
  "learning_objective": "What skill this challenge builds"
}}

Make difficulty appropriate: score 50-65 → Easy/Medium, below 50 → Easy."""

RECOMMENDATIONS_PROMPT = """A student has these analytics:
- Weak concepts: {weak_concepts}
- Frequent mistakes: {mistake_categories}
- Languages used: {languages}
- Average score: {avg_score}/100

Generate 5 personalized learning recommendations. Respond with JSON:
{{
  "recommendations": [
    "Recommendation 1 (specific and actionable)",
    "Recommendation 2",
    "Recommendation 3",
    "Recommendation 4",
    "Recommendation 5"
  ]
}}"""


# ─── Provider Callers ──────────────────────────────────────────────────────

async def _call_nvidia(system: str, prompt: str) -> str:
    """Call Nvidia NIM API (OpenAI-compatible) and return raw text."""
    key = settings.NVIDIA_API_KEY.strip() if settings.NVIDIA_API_KEY else None
    if not key:
        raise ValueError("Nvidia API Key not configured")
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(
            api_key=key,
            base_url=settings.NVIDIA_BASE_URL.strip(),
        )
        response = await client.chat.completions.create(
            model=settings.NVIDIA_MODEL.strip(),
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=2048,
        )
        return response.choices[0].message.content or "{}"
    except Exception as e:
        raise RuntimeError(f"Nvidia NIM API error: {str(e)}")


async def _call_openai(system: str, prompt: str) -> str:
    """Call OpenAI API and return raw text response."""
    key = settings.OPENAI_API_KEY.strip() if settings.OPENAI_API_KEY else None
    if not key:
        raise ValueError("OpenAI API Key not configured")
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=key)
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL.strip(),
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or "{}"
    except Exception as e:
        raise RuntimeError(f"OpenAI API error: {str(e)}")


async def _call_gemini(system: str, prompt: str) -> str:
    """Call Gemini API and return raw text response."""
    key = settings.GEMINI_API_KEY.strip() if settings.GEMINI_API_KEY else None
    if not key:
        raise ValueError("Gemini API Key not configured")
    try:
        text = ""
        try:
            from google import genai
            client = genai.Client(api_key=key)
            full_prompt = f"{system}\n\n{prompt}\n\nIMPORTANT: Respond ONLY with valid JSON."
            response = await asyncio.to_thread(
                client.models.generate_content,
                model=settings.GEMINI_MODEL.strip(),
                contents=full_prompt,
            )
            text = response.text.strip()
        except (ImportError, Exception):
            import google.generativeai as genai
            genai.configure(api_key=key)
            model = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL.strip(),
                system_instruction=system,
            )
            full_prompt = prompt + "\n\nIMPORTANT: Respond ONLY with valid JSON."
            response = await asyncio.to_thread(model.generate_content, full_prompt)
            text = response.text.strip()

        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return text.strip()
    except Exception as e:
        raise RuntimeError(f"Gemini API error: {str(e)}")


def _clean_json_str(text: str) -> str:
    text = text.strip()
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]
    return text.strip()


async def _ai_call(system: str, prompt: str) -> dict:
    """
    Multi-LLM Orchestration:
    Tries configured preferred provider first (Nvidia -> OpenAI -> Gemini),
    and automatically falls back down the chain if an API key is missing or fails.
    """
    providers = []
    
    # Priority order based on user settings and key availability
    if settings.NVIDIA_API_KEY:
        providers.append(("nvidia", _call_nvidia))
    if settings.OPENAI_API_KEY:
        providers.append(("openai", _call_openai))
    if settings.GEMINI_API_KEY:
        providers.append(("gemini", _call_gemini))

    # Reorder according to settings.AI_PROVIDER preference if present
    if settings.AI_PROVIDER == "openai":
        providers.sort(key=lambda x: 0 if x[0] == "openai" else 1)
    elif settings.AI_PROVIDER == "gemini":
        providers.sort(key=lambda x: 0 if x[0] == "gemini" else 1)
    elif settings.AI_PROVIDER == "nvidia":
        providers.sort(key=lambda x: 0 if x[0] == "nvidia" else 1)

    if not providers:
        return _fallback_response("No AI API keys configured. Please add NVIDIA_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY to your .env file.")

    last_errors = []
    for name, caller in providers:
        for attempt in range(2):
            try:
                raw_text = await caller(system, prompt)
                clean_text = _clean_json_str(raw_text)
                return json.loads(clean_text)
            except Exception as e:
                last_errors.append(f"[{name}] attempt {attempt + 1}: {str(e)}")
                await asyncio.sleep(0.5)

    return _fallback_response(" | ".join(last_errors))


def _fallback_response(error_details: str = "") -> dict:
    return {
        "error": True,
        "message": f"AI service temporarily unavailable. {error_details}",
        "explanation": "Our AI mentor is currently offline or key configuration is needed. Please check your API keys in backend/.env.",
    }


# ─── Public Service Functions ──────────────────────────────────────────────

async def get_codeit_response(question: str) -> dict:
    prompt = CODEIT_PROMPT.format(question=question)
    return await _ai_call(CODEIT_SYSTEM, prompt)


async def get_learn_response(question: str) -> dict:
    prompt = LEARN_PROMPT.format(question=question)
    return await _ai_call(CODEIT_SYSTEM, prompt)


async def analyze_code(code: str, language: str, problem_statement: str = "") -> dict:
    prompt = ANALYZE_PROMPT.format(
        code=code,
        language=language,
        problem_statement=problem_statement or "No problem statement provided.",
    )
    return await _ai_call(ANALYZE_SYSTEM, prompt)


async def get_learn_from_errors(code: str, language: str, error_analysis: dict) -> dict:
    prompt = LEARN_FROM_ERRORS_PROMPT.format(
        code=code,
        language=language,
        error_analysis=json.dumps(error_analysis, indent=2),
    )
    return await _ai_call(ANALYZE_SYSTEM, prompt)


async def generate_micro_challenge(score: float, weak_concept: str, language: str) -> dict:
    prompt = CHALLENGE_PROMPT.format(
        score=score,
        weak_concept=weak_concept or "general programming",
        language=language,
    )
    return await _ai_call(CODEIT_SYSTEM, prompt)


async def get_ai_recommendations(
    weak_concepts: list,
    mistake_categories: list,
    languages: list,
    avg_score: float,
) -> dict:
    prompt = RECOMMENDATIONS_PROMPT.format(
        weak_concepts=", ".join(weak_concepts) if weak_concepts else "none identified yet",
        mistake_categories=", ".join(mistake_categories) if mistake_categories else "none",
        languages=", ".join(languages) if languages else "various",
        avg_score=round(avg_score, 1),
    )
    return await _ai_call(CODEIT_SYSTEM, prompt)
