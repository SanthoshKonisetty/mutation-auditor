## Engineering Tradeoffs & Failure Analysis

- **Why a Custom AST Mutator Instead of `mutmut` Alone?** On Windows, `mutmut` relies on Unix `fork()` semantics. Building a portable, AST-based mutation engine (`mutator.py`) with `try...finally` file restoration ensures deterministic cross-platform execution across ROR, AOR, logical, and boolean operators.
- **Why Hybrid AST + LLM Self-Repair?** Small local models (`qwen2.5-coder:3b`) frequently hallucinate expected math values or assert wrong literals. Deterministically patching simple `assert actual == expected` mismatches via the AST and pruning unfixable tests cuts wasted LLM retries while keeping the target source code strictly locked.
- **Failure Mode Observed (`text_parser.py` — 45.45%):** On string-validation edge cases, the 3B model initially entered a repetition loop, duplicating happy-path assertions inside the survivor strengthener. Adding `repeat_penalty` and removing module-specific prompt hints broke the loop and lifted the score from `0.0%` to `45.45%` (`5/11` mutants killed).

## Roadmap / Future Improvements

- Containerize the `subprocess` execution sandbox inside Docker with CPU/memory limits for untrusted code execution.
- Benchmark stronger open-weights models (e.g., `qwen2.5-coder:7b` / `deepseek-coder`) and evaluate equivalent-mutant filtering.
- Support multi-file repository extraction and class-level mocking fixtures.