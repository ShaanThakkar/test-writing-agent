"""Test-writing agent.

Writes pytest tests for one function, runs them, and retries if a test is wrong.
Stops and reports if the code itself looks wrong.

Usage:
    python hello.py <file.py> <function>
"""

import subprocess
import sys
from pathlib import Path
from typing import Literal

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

MAX_TRIES = 3

if len(sys.argv) != 3:
    sys.exit("Usage: python hello.py <file.py> <function>")

target = Path(sys.argv[1])
function = sys.argv[2]
module = target.stem  # "calc.py" -> "calc"
source = target.read_text(encoding="utf-8")
test_path = Path(f"test_{module}_{function}.py")


class TestFile(BaseModel):
    behaviors: list[str] = Field(description="Behaviors to test")
    test_code: str = Field(
        description="A complete pytest file with test functions, not the original function"
    )


class Diagnosis(BaseModel):
    reason: str = Field(
        description="What the docstring says the result should be, what the test expected, and what the code returned"
    )
    verdict: Literal["test_is_wrong", "code_is_wrong"] = Field(
        description="Must agree with the reason"
    )


model = init_chat_model("ollama:qwen2.5-coder:3b", temperature=0, num_predict=1500)
test_model = model.with_structured_output(TestFile)
judge = model.with_structured_output(Diagnosis)

prompt = f"""Function to test: {function} (it lives in {module}.py)

{source}

Example of a good test file for a different function:

import pytest
from shop import discount

def test_discount_half():
    assert discount(100, 50) == 50

def test_discount_zero():
    assert discount(80, 0) == 80

Now write a test file like that for {function}.
- Import with: from {module} import {function}
- Write 5 to 8 short test functions, then stop.
- For every limit in the docstring, test the exact limit value and the value just below it.
- Test every error in the docstring with pytest.raises.
- Do not copy or redefine {function}.
- Do not invent behavior.
- The docstring is the truth. If the code disagrees, test the docstring.
"""

messages = [("human", prompt)]

for attempt in range(1, MAX_TRIES + 1):
    tests = test_model.invoke(messages)
    test_path.write_text(tests.test_code, encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--disable-warnings", str(test_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(f"--- Attempt {attempt} ---")
    print(tests.test_code)
    print(result.stdout)

    if result.returncode == 0:
        print("All tests passed")
        break

    diagnosis = judge.invoke(
        f"The docstring is the truth.\n\nCode:\n{source}\n\n"
        f"Tests:\n{tests.test_code}\n\nFailure:\n{result.stdout}\n\n"
        "Is the test wrong, or does the code have a bug?"
    )
    print(diagnosis.verdict, "-", diagnosis.reason)
    if diagnosis.verdict == "code_is_wrong":
        break

    messages.append(("ai", tests.test_code))
    messages.append(("human", f"pytest failed:\n{result.stdout}\nFix the test file."))
else:
    print("Gave up after", MAX_TRIES, "attempts")