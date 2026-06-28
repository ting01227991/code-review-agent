# CodeReview Agent Backend MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a locally runnable FastAPI backend MVP for uploading or fetching diffs, parsing changed files and lines, retrieving built-in review rules, generating mock or LLM-backed review issues, storing tasks, and returning Markdown reports.

**Architecture:** The backend is a small FastAPI application with focused service modules for diff parsing, rule retrieval, LLM/mock review, orchestration, logging, and report writing. Core business modules avoid web framework dependencies so they can be tested without installing FastAPI.

**Tech Stack:** Python, FastAPI, SQLAlchemy, SQLite, httpx, pytest, optional sentence-transformers/Chroma via documented fallback.

---

### Task 1: Test Core Behavior

**Files:**
- Create: `backend/tests/test_diff_parser.py`
- Create: `backend/tests/test_rule_retriever.py`
- Create: `backend/tests/test_mock_review.py`

- [x] Write failing tests for unified diff parsing, rule ranking, and mock review issue generation.
- [x] Run tests and confirm they fail because implementation modules are missing.

### Task 2: Implement Core Services

**Files:**
- Create: `backend/app/schemas/diff.py`
- Create: `backend/app/schemas/review.py`
- Create: `backend/app/services/diff_parser.py`
- Create: `backend/app/services/rule_retriever.py`
- Create: `backend/app/services/llm_client.py`
- Create: `backend/app/services/report_writer.py`

- [ ] Implement minimal code to satisfy the tests.
- [ ] Run focused tests and confirm they pass.

### Task 3: Implement API, Persistence, and Agents

**Files:**
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`
- Create: `backend/app/database.py`
- Create: `backend/app/models/review.py`
- Create: `backend/app/routers/review.py`
- Create: `backend/app/services/review_orchestrator.py`
- Create: `backend/app/services/task_logger.py`
- Create: `backend/app/agents/*.py`
- Create: `backend/app/tools/*.py`

- [ ] Add SQLAlchemy models for ReviewTask, ReviewIssue, and ReviewLog.
- [ ] Add upload, URL review, stream, task list, and task detail endpoints.
- [ ] Add GitHub/GitLab/local diff tools and planner decisions.

### Task 4: Add Built-In Knowledge Base and Docs

**Files:**
- Create: `backend/app/knowledge_base/*.md`
- Create: `backend/requirements.txt`
- Create: `backend/README.md`
- Create: `README.md`
- Create placeholder frontend files matching requested structure.

- [ ] Add rule documents for Python, Java, TypeScript/JavaScript, SQL, API design, exceptions, logging, secure coding, and performance.
- [ ] Document environment variables, install steps, startup, and mock diff demo.

### Task 5: Verify

- [ ] Run focused pytest suite.
- [ ] Run Python compile check over backend modules.
- [ ] Copy verified project to `F:\hyt_vs\code-review-agent` after approval because it is outside the current writable workspace.
