# Test-Writing Agent

Writes pytest tests for a Python function, runs them, and decides whether a
failure comes from the test or the code. Runs on a free local model.

## How it works
1. Reads the function and its docstring
2. Writes a pytest file
3. Runs it
4. If a test is wrong, fixes it and retries (up to 3 attempts)
5. If the code looks wrong, stops and says so

## Setup
```
ollama pull qwen2.5-coder:3b
pip install -r requirements.txt
```

## Usage
```
python agent.py grade.py letter_grade
```

## Limitations
- Small models can miss edge cases, such as exact limits
- Generated code runs directly on your machine, so only use it on code you trust