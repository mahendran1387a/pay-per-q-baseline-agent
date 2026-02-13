# PayPerQ Security Baseline Agent

A multi-agent security baseline generator built with the **Google Agent Development Kit (ADK)** and powered by **PPQ.ai** (`claude-opus-4.5`).

## 🚀 Features

- **Primary Orchestrator**: Handles user interaction and validates requirements.
- **Baseline Processor**: Deep security analysis using CIS, NIST, ISO 27001, and Zero Trust principles.
- **Detailed Output**: Provides Rationale and Implementation Guide for every control.
- **Multi-Format Reports**: Automatically generates **CSV**, **PDF**, and **Word** reports.

## 🛠 Setup

1. Clone the repo.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project root and inside `security_baseline_agent/` with your PPQ.ai API key:
   ```env
   OPENAI_API_KEY=ppq_your_key_here
   ```

## 🏃 Running

Start the ADK Web UI:
```bash
adk web .
```
Access the UI at `http://127.0.0.1:8000` and select `security_baseline_agent`.

## 📂 Exports

Generated reports are saved in the `exports/` directory.

---
Built with Google ADK + PPQ.ai
