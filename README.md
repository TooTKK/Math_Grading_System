# Math Grading System

An automated mathematical proof grading system based on Lean.

## 🎯 Features

- User inputs mathematical proofs (Lean code)
- Automatic verification of proof correctness
- Automatic grading based on verification results
- Detailed feedback and improvement suggestions
- Support for saving and history tracking

## 📁 Project Structure

```
Math_Grading_System/
├── lean/                 # Lean proof files
│   ├── standard/        # Standard solutions
│   ├── generated/       # AI-generated proofs
│   └── students/        # Student submissions
├── python/              # Python core code
│   ├── main.py         # Main program entry
│   ├── run_lean.py     # Lean executor
│   ├── score.py        # Grading module
│   └── requirements.txt # Dependencies
└── README.md           # Project documentation
```

## 🚀 Quick Start

### 1. Install Lean

```bash
# On macOS using Homebrew
brew install elan-init

# Or visit: https://lean-lang.org/
```

### 2. Run the System

#### Interactive Mode (User Input)
```bash
cd python
python main.py
```

#### Demo Mode (Preset Tests)
```bash
cd python
python main.py demo
```

### 3. Input a Proof

The system will prompt you to enter Lean code, for example:

```lean
theorem simple : 1 + 1 = 2 := by
  norm_num
```

Type `END` to finish input.

## 📊 Grading Rules

| Score | Meaning |
|-------|---------|
| 100   | Proof is completely correct |
| 60    | Proof is incomplete (contains sorry) |
| 40    | Logic error (type mismatch) |
| 30    | Reference error (definition not found) |
| 20    | Other verification failure |
| 0     | Unable to verify |

## 🔧 Core Modules

### `run_lean.py`
- `run_lean(lean_code)` - Execute Lean code and return output
- `save_lean_file(lean_code, output_path)` - Save Lean file

### `score.py`
- `score_from_lean(stderr, stdout)` - Score based on Lean output
- `generate_feedback(score, feedback, lean_code)` - Generate detailed feedback

### `main.py`
- `interactive_mode()` - Interactive mode
- `demo_mode()` - Demo mode
- `grade_proof(lean_code)` - Complete grading pipeline

## 🎨 Usage Example

```python
from run_lean import run_lean
from score import score_from_lean, generate_feedback

# User input proof
lean_code = """
theorem test : 2 + 2 = 4 := by
  norm_num
"""

# Run Lean
stdout, stderr, code = run_lean(lean_code)

# Score
score, feedback = score_from_lean(stderr, stdout)

# Generate detailed feedback
result = generate_feedback(score, feedback, lean_code)

print(f"Score: {result['score']}")
print(f"Feedback: {result['feedback']}")
print(f"Suggestions: {result['suggestions']}")
```

## 📝 Future Plans

- [ ] Integrate AI (OpenAI/Claude) to generate Lean code
- [ ] Add web interface (Flask/FastAPI)
- [ ] Support multi-step grading
- [ ] Student grade management system
- [ ] Database storage (SQLite/PostgreSQL)
- [ ] REST API

## 📚 References

- [Lean Official Documentation](https://lean-lang.org/)
- [Lean 4 Tutorial](https://lean-lang.org/learn/)
- [Mathlib (Math Library)](https://docs.mathlib.community/)

## 👤 Author

Jiuru - UIUC Math + CS 2026

## 📄 License

MIT License
