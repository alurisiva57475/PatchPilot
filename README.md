# PatchPilot Pro — API Change Intelligence

A Streamlit portfolio application that compares two OpenAPI YAML/JSON specifications and highlights potentially breaking changes.

## Features
- Professional dark dashboard with severity and category charts
- Endpoint additions and removals
- Parameter additions, removals, requiredness and basic schema-type changes
- Request-body requiredness and inline schema comparisons
- Response status-code and inline response-schema comparisons
- Nested property additions/removals, requiredness and type changes
- Rule-based risk score
- JSON and Markdown report downloads
- Sample OpenAPI files and unit tests

## Install and run (Windows PowerShell)
Open this folder in VS Code and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the Local URL printed in the terminal, usually http://localhost:8501.

## Test the sample files
Upload `samples/old_api.yaml` as the older specification and `samples/new_api.yaml` as the newer specification. Click **Compare API versions**.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Upload to GitHub
Create an empty repository named `PatchPilot`. From this folder run:

```powershell
git init
git add .
git commit -m "Upgrade PatchPilot API change intelligence"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/PatchPilot.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Limitations
This is a learning/portfolio MVP, not a complete OpenAPI compatibility validator. It compares common operations, parameters, request bodies, response status codes and inline schemas. It does not resolve `$ref` references, implement every OpenAPI/JSON Schema rule, or prove that a change breaks every client. Findings and risk score are heuristic and must be reviewed manually.
