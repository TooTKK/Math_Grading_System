#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Math Grading System - Main Program
User input -> Lean verification -> Auto grading
"""

from run_lean import run_lean, save_lean_file
from score import score_single_step, score_proof_by_steps, generate_step_suggestions
from ai_decompose import decompose_proof_into_steps, generate_lean_theorem_with_steps
import json
from datetime import datetime


def get_user_input() -> str:
    """
    Get multi-line proof input from the user. Type 'END' on a new line to finish.
    """
    print("Enter your proof (type 'END' on a new line to finish):")
    lines = []
    while True:
        try:
            line = input()
            if line.strip().upper() == "END":
                break
            lines.append(line)
        except KeyboardInterrupt:
            print("\nInput cancelled.")
            return ""
    return "\n".join(lines)


def grade_proof_by_steps(proof_text: str, theorem_statement: str = None,
                        language: str = "natural_language", save_files: bool = True) -> dict:
    """
    Decompose proof into steps using AI, run each step in Lean, and compute step-based score.
    """
    if not proof_text.strip():
        return {"success": False, "error": "Empty input", "score": 0}

    # 1) Decompose into steps
    try:
        steps = decompose_proof_into_steps(proof_text, language=language)
    except Exception as e:
        return {"success": False, "error": f"Decomposition failed: {e}"}

    if not steps:
        return {"success": False, "error": "No steps produced by AI", "score": 0}

    # 2) For each step, create a tiny Lean file and run Lean
    step_results = []
    if not theorem_statement:
        theorem_statement = "theorem proof : True"

    for i, step in enumerate(steps, 1):
        # Build a minimal Lean theorem that contains only this step
        lean_code = generate_lean_theorem_with_steps(theorem_statement, [step])
        stdout, stderr, return_code = run_lean(lean_code, file_name=f"step_{i}.lean")
        is_correct, err = score_single_step(stderr, stdout)
        step_results.append((is_correct, err))
        # Optionally save the generated Lean for inspection
        if save_files:
            save_lean_file(lean_code, f"../lean/step_{i}_attempt.lean")

    # 3) Aggregate results
    scoring = score_proof_by_steps(step_results)
    suggestions = generate_step_suggestions(scoring["step_details"]) if scoring.get("step_details") else []

    report = {
        "success": True,
        "timestamp": datetime.now().isoformat(),
        "total_steps": scoring.get("total_steps"),
        "correct_steps": scoring.get("correct_steps"),
        "score": scoring.get("score"),
        "percentage": scoring.get("percentage"),
        "feedback": scoring.get("feedback"),
        "step_details": scoring.get("step_details"),
        "suggestions": suggestions,
        "original_proof": proof_text
    }
    return report


def display_result(result: dict) -> None:
    """
    Print a human-readable grading report.
    """
    if not result.get("success"):
        print(f"Error: {result.get('error')}")
        return

    print("\n" + "=" * 60)
    print("GRADING REPORT")
    print("=" * 60)
    print(f"Score: {result.get('score')}/100")
    print(f"Correct steps: {result.get('correct_steps')}/{result.get('total_steps')}")
    print(f"Feedback: {result.get('feedback')}")

    print("\nStep details:")
    for sd in result.get('step_details', []):
        print(f"  Step {sd['step_number']}: {sd['status']}")
        if sd.get('error_message'):
            print(f"    Error: {sd['error_message'][:120]}")

    print("\nSuggestions:")
    for s in result.get('suggestions', []):
        print(f" - {s}")

    print("\n" + "=" * 60 + "\n")


def interactive_mode() -> None:
    print("Interactive mode. Enter proofs to grade. Type QUIT to exit.")
    while True:
        print("\nWhat language is the proof? (1=natural language, 2=Lean code)")
        choice = input("Choice: ").strip()
        if choice == '1':
            lang = 'natural_language'
            print("Enter the proof in natural language. Finish with END on its own line.")
        elif choice == '2':
            lang = 'lean'
            print("Enter the Lean proof. Finish with END on its own line.")
        else:
            print("Invalid choice.")
            continue

        proof = get_user_input()
        if not proof.strip():
            print("Empty proof. Returning to menu.")
            continue

        report = grade_proof_by_steps(proof, language=lang, save_files=True)
        display_result(report)

        if input("Continue? (y/n): ").strip().lower() != 'y':
            break


def demo_mode() -> None:
    """
    Demo mode: run preset test cases.
    """
    print("\n" + "="*60)
    print("🎬 Demo Mode - Running preset test cases")
    print("="*60)
    
    test_cases = [
        {
            "name": "Correct proof",
            "code": """theorem simple_math : 1 + 1 = 2 := by
  norm_num"""
        },
        {
            "name": "Incomplete proof",
            "code": """theorem incomplete : 2 + 2 = 4 := by
  sorry"""
        },
        {
            "name": "Wrong proof",
            "code": """theorem wrong : 1 + 1 = 3 := by
  norm_num"""
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n📝 Test case {i}: {test['name']}")
        print("-" * 40)
        
        result = grade_proof_by_steps(
            proof_text=test['code'],
            theorem_statement=None,
            language='lean',
            save_files=True
        )
        display_result(result)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        demo_mode()
    else:
        interactive_mode()
