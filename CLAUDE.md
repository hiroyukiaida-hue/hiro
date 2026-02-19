# CLAUDE.md

This file provides guidance to AI assistants (Claude and others) working in this repository.

## Repository Overview

**Repository:** `hiroyukiaida-hue/hiro`

This repository is currently in its initial state with no committed code. This CLAUDE.md serves as the foundational documentation to be updated as the project grows.

## Repository State

- No source files exist yet — the project is being initialized.
- Update this file as the codebase evolves to reflect the actual structure, stack, and conventions.

## Development Workflow

### Branch Strategy

- All feature branches must follow the pattern: `claude/<description>-<session-id>`
- Never push directly to `main` or `master`
- Always create a pull request for code review before merging

### Git Operations

```bash
# Create and switch to a feature branch
git checkout -b claude/<description>-<session-id>

# Stage specific files (avoid staging unintended files)
git add <file1> <file2>

# Commit with a descriptive message
git commit -m "Brief description of what and why"

# Push with upstream tracking
git push -u origin <branch-name>
```

### Commit Message Conventions

- Use imperative mood: "Add feature" not "Added feature"
- Keep the first line under 72 characters
- Focus on **why**, not just **what**
- Examples:
  - `Add user authentication with JWT`
  - `Fix race condition in cache invalidation`
  - `Refactor database connection pooling for reliability`

## Code Conventions

### General Principles

- **Minimal changes:** Only modify what is necessary for the task at hand
- **No over-engineering:** Do not add abstractions, helpers, or utilities for one-time use
- **No premature optimization:** Write clear code first; optimize only when needed
- **Delete dead code:** Remove unused variables, imports, and functions entirely
- **No backwards-compatibility hacks:** If something is removed, delete it completely

### Security

- Never commit secrets, credentials, API keys, or `.env` files
- Validate all user input at system boundaries
- Avoid SQL injection, XSS, command injection, and other OWASP Top 10 vulnerabilities
- Use parameterized queries for all database operations

### File Organization

- Group related files by feature/domain, not by file type
- Keep files small and focused on a single responsibility
- Prefer flat structures over deeply nested directories

## AI Assistant Guidelines

### Before Making Changes

1. **Read files before editing** — never propose changes to code you have not read
2. **Understand the existing pattern** — follow conventions already established in the codebase
3. **Scope changes narrowly** — only change what the task requires

### What to Avoid

- Adding comments or docstrings to code you did not change
- Introducing new dependencies without clear justification
- Creating new files when editing an existing one would suffice
- Adding error handling for impossible scenarios
- Refactoring code unrelated to the current task
- Using feature flags when a direct code change is cleaner

### Testing

- Run existing tests before and after making changes
- Do not mark a task complete if tests are failing
- Add tests for new behavior; do not remove existing passing tests

### When to Ask

Ask the user for clarification when:
- The task is ambiguous and there are meaningfully different approaches
- A change would affect a large portion of the codebase
- Security implications are unclear

## Setting Up This Project

As the project is initialized, update the sections below:

### Prerequisites

```
# To be documented once the stack is decided
```

### Installation

```bash
# To be documented once dependencies are established
```

### Running the Project

```bash
# To be documented once build/run scripts exist
```

### Running Tests

```bash
# To be documented once a test framework is chosen
```

### Linting and Formatting

```bash
# To be documented once linting tools are configured
```

## Project Structure

```
hiro/
└── CLAUDE.md       # This file — update as the project grows
```

Update this section when source files and directories are added.

## Updating This File

Keep CLAUDE.md current as the project evolves:

- Add new conventions when patterns are established
- Document the tech stack and key dependencies
- Update the project structure diagram when directories change
- Record any non-obvious architectural decisions and their rationale
