import httpx
from typing import Dict, Optional
from app.core.config import settings

JUDGE0_LANGUAGE_IDS: Dict[str, int] = {
    "python": 71,
    "javascript": 63,
    "typescript": 74,
    "java": 62,
    "c++": 54,
    "cpp": 54,
    "c": 50,
    "go": 60,
    "rust": 73,
}


def get_supported_languages() -> list[str]:
    return ["Python", "JavaScript", "TypeScript", "Java", "C++", "C", "Go", "Rust"]


def is_execution_configured() -> bool:
    mode = (settings.CODE_EXECUTOR or "disabled").lower()
    if mode == "judge0":
        return bool(settings.JUDGE0_API_KEY and settings.JUDGE0_API_KEY != "your-rapidapi-key")
    return False


async def execute_code(
    code: str,
    language: str,
    stdin: str = "",
) -> Dict:
    """
    Execute user code only through an isolated external execution service (Judge0 CE).
    Never executes arbitrary user code inside the FastAPI process.
    """
    mode = (settings.CODE_EXECUTOR or "disabled").lower()
    if mode != "judge0" or not is_execution_configured():
        return {
            "executed": False,
            "executor": mode,
            "stdout": "",
            "stderr": "",
            "exit_code": None,
            "runtime_ms": None,
            "memory_kb": None,
            "timed_out": False,
            "message": "Isolated code execution is not configured. Static AI analysis is unaffected.",
        }

    lang_id = JUDGE0_LANGUAGE_IDS.get(language.strip().lower())
    if not lang_id:
        return {
            "executed": False,
            "executor": "judge0",
            "stdout": "",
            "stderr": f"Unsupported execution language: {language}",
            "exit_code": None,
            "runtime_ms": None,
            "memory_kb": None,
            "timed_out": False,
            "message": f"Language '{language}' is not supported by Judge0 executor.",
        }

    headers = {
        "X-RapidAPI-Key": settings.JUDGE0_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {
        "source_code": code,
        "language_id": lang_id,
        "stdin": stdin,
        "cpu_time_limit": settings.EXECUTION_TIMEOUT_SECONDS,
        "memory_limit": settings.EXECUTION_MEMORY_MB * 1024,
    }

    try:
        async with httpx.AsyncClient(timeout=settings.EXECUTION_TIMEOUT_SECONDS + 10) as client:
            resp = await client.post(
                f"{settings.JUDGE0_API_URL.rstrip('/')}/submissions?base64_encoded=false&wait=true",
                json=payload,
                headers=headers,
            )
            if resp.status_code >= 400:
                return {
                    "executed": False,
                    "executor": "judge0",
                    "stdout": "",
                    "stderr": f"Execution service HTTP {resp.status_code}",
                    "exit_code": None,
                    "runtime_ms": None,
                    "memory_kb": None,
                    "timed_out": False,
                    "message": "Execution service returned an error.",
                }
            data = resp.json()
            status_id = data.get("status", {}).get("id")
            timed_out = status_id == 5  # Time Limit Exceeded in Judge0
            runtime_s = float(data.get("time") or 0)
            return {
                "executed": True,
                "executor": "judge0",
                "stdout": data.get("stdout") or "",
                "stderr": data.get("stderr") or data.get("compile_output") or "",
                "exit_code": 0 if status_id == 3 else 1,
                "runtime_ms": round(runtime_s * 1000, 2),
                "memory_kb": float(data.get("memory") or 0),
                "timed_out": timed_out,
                "status_description": data.get("status", {}).get("description", ""),
            }
    except Exception as exc:
        return {
            "executed": False,
            "executor": "judge0",
            "stdout": "",
            "stderr": str(exc),
            "exit_code": None,
            "runtime_ms": None,
            "memory_kb": None,
            "timed_out": False,
            "message": "Execution request failed.",
        }
