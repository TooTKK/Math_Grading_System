from typing import Tuple


def score_from_lean(stderr: str, stdout: str = "") -> Tuple[int, str]:
    """
    Score a proof based on Lean output.
    
    Args:
        stderr: Lean error output
        stdout: Lean standard output
    
    Returns:
        (score, feedback) tuple
    """
    
    # No errors means the proof is completely correct
    if not stderr or "error" not in stderr.lower():
        from typing import Tuple, List, Dict


        def score_single_step(stderr: str, stdout: str = "") -> Tuple[bool, str]:
            """
            Determine whether a single Lean step passed verification.

            Returns (is_correct, error_message). If there is no error text, consider the step correct.
            """
            if not stderr or "error" not in stderr.lower():
                return True, ""
            return False, stderr.strip()


        def score_proof_by_steps(step_results: List[Tuple[bool, str]]) -> Dict:
            """
            Compute overall score from a list of per-step results.

            Returns a dictionary with numeric score, counts and step-wise details.
            """
            total_steps = len(step_results)
            correct_steps = sum(1 for is_correct, _ in step_results if is_correct)

            if total_steps == 0:
                return {
                    "score": 0,
                    "correct_steps": 0,
                    "total_steps": 0,
                    "percentage": 0.0,
                    "feedback": "❌ No steps to evaluate",
                    "step_details": []
                }

            percentage = (correct_steps / total_steps) * 100

            if percentage == 100:
                feedback = "✅ Perfect! All steps are correct!"
            elif percentage >= 80:
                feedback = f"✅ Great! {correct_steps}/{total_steps} steps are correct."
            elif percentage >= 60:
                feedback = f"⚠️ Good effort. {correct_steps}/{total_steps} steps are correct."
            elif percentage >= 40:
                feedback = f"❌ Needs improvement. {correct_steps}/{total_steps} steps are correct."
            else:
                feedback = f"❌ Significant issues. Only {correct_steps}/{total_steps} steps are correct."

            step_details = []
            for i, (is_correct, error) in enumerate(step_results, 1):
                step_details.append({
                    "step_number": i,
                    "is_correct": is_correct,
                    "status": "✅ Correct" if is_correct else "❌ Error",
                    "error_message": error
                })

            return {
                "score": int(round(percentage)),
                "correct_steps": correct_steps,
                "total_steps": total_steps,
                "percentage": round(percentage, 2),
                "feedback": feedback,
                "step_details": step_details
            }


        def generate_step_suggestions(step_details: List[Dict]) -> List[str]:
            """
            Create human-readable suggestions based on failed steps.
            """
            suggestions = []
            failed = [s for s in step_details if not s.get("is_correct")]
            if not failed:
                return ["Excellent work! All steps passed verification."]

            for s in failed:
                msg = s.get("error_message", "").lower()
                idx = s.get("step_number")
                if "type mismatch" in msg:
                    suggestions.append(f"Step {idx}: Check types and type annotations.")
                elif "unknown identifier" in msg:
                    suggestions.append(f"Step {idx}: An identifier is not defined; check names and imports.")
                elif "tactic" in msg:
                    suggestions.append(f"Step {idx}: The tactic may be inappropriate here; try a different tactic.")
                else:
                    suggestions.append(f"Step {idx}: Review the logic of this step.")

            return suggestions


        if __name__ == "__main__":
            # Simple test
            test_steps = [
                (True, ""),
                (True, ""),
                (False, "error: type mismatch"),
                (True, ""),
            ]
            result = score_proof_by_steps(test_steps)
            print(f"Score: {result['score']}/100")
            print(f"Correct steps: {result['correct_steps']}/{result['total_steps']}")
            print(f"Feedback: {result['feedback']}")
