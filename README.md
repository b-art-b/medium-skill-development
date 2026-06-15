# Skills Hub — Production Tooling (Git + CI/CD)

This folder contains the production tooling for the Skills Hub:
CI/CD pipeline, quality tests, and Git integration setup.

## Running Tests Locally

```bash
pip install pytest
pytest tests/ -v
```

## CI/CD Flow

1. Developer creates branch, adds/edits skill
2. Opens PR → CI validates metadata + scripts
3. Team reviews → merges to main
4. CI deploys only changed skills to `@SKILLS_HUB.PUBLIC.SKILL_STAGE`

Full blog post: 
