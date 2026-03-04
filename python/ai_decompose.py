import os
import json
import requests
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Configuration: use environment variables so keys are not in source
DEEPSEEK_API_URL = os.getenv("DEEPSEEK_API_URL", "https://api.deepseek.example/v1/generate")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")


def _call_deepseek(prompt: str, timeout: int = 30) -> str:
    """
    Call DeepSeek-R1 (HTTP) and return raw text result.
    Keep the function simple for beginners and do basic error handling.
    """
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "DeepSeek-R1",
        "prompt": prompt,
        "max_tokens": 2048,
        "temperature": 0.1,
    }

    resp = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()

    # Try common keys, adjust if provider returns a different shape
    return data.get("text") or data.get("response") or json.dumps(data)


def decompose_proof_into_steps(proof_text: str, language: str = "natural_language") -> List[str]:
    """
    Decompose a proof (natural language or Lean) into a list of steps using DeepSeek-R1.

    The model is asked to return a JSON array of strings. If parsing fails, fall back
    to line-based extraction. Return a minimal fallback (['rfl']) if nothing usable.
    """
    if language == "natural_language":
        prompt = f"""
You are an expert in mathematical proofs and Lean 4. Convert the following natural-language proof into a JSON array of Lean tactic steps.

Return ONLY a JSON array of strings, for example:
["intro n", "induction n with", "| zero => rfl", "| succ n ih => simp [ih]"]

Proof:
{proof_text}
"""
    else:
        prompt = f"""
You are a Lean 4 expert. Break the following Lean proof into a JSON array of single-step tactics (each step is a valid Lean 4 tactic or small snippet).

Return ONLY a JSON array of strings.

Lean proof:
{proof_text}
"""

    try:
        raw = _call_deepseek(prompt)
    except Exception as e:
        print(f"Error calling DeepSeek-R1: {e}")
        return ["rfl"]

    # Try to parse raw text as JSON array
    try:
        steps = json.loads(raw)
        if isinstance(steps, list) and all(isinstance(s, str) for s in steps):
            return [s.strip() for s in steps if s and s.strip()]
    except json.JSONDecodeError:
        pass

    # Fallback: extract lines that look like steps
    lines = [line.strip().strip('\",') for line in raw.splitlines() if line.strip()]
    steps = [l for l in lines if not (l.startswith('[') or l.startswith(']'))]
    if steps:
        return steps

    # Final fallback
    return ["rfl"]


def generate_lean_theorem_with_steps(theorem_statement: str, steps: List[str]) -> str:
    """
    Build a minimal Lean 4 theorem string from a theorem statement and a list of steps.
    This function is intentionally simple: it places steps under `by` as the proof body.
    """
    if not steps:
        body = "rfl"
    else:
        # Join steps into a readable multi-line proof body
        body = "\n  ".join(step for step in steps)

    lean_code = f"""{theorem_statement} := by
  {body}
"""
    return lean_code


if __name__ == "__main__":
    # Quick manual test (requires DEEPSEEK_API_KEY set in .env)
    test = "Prove that 1 + 1 = 2"
    print("Requesting decomposition (ensure DEEPSEEK_API_KEY set in .env)...")
    steps = decompose_proof_into_steps(test, language="natural_language")
    print("Steps:", steps)
    print("Generated Lean:\n", generate_lean_theorem_with_steps("theorem simple : 1 + 1 = 2", steps))
