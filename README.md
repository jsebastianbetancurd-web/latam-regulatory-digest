# Latam Regulatory Digest Bot

Automated monitoring, collection, and analysis of multi-country regulatory updates across Latam markets.

## Goal
The primary objective of this project is to automate the monitoring of central banks and financial regulators in Latin America. It centralizes disparate data sources, extracts key regulatory changes using AI, and provides a unified morning brief for markets analysts.

## Architecture
- **Scrapers**: Specialized modules for regional regulators (Banxico, SFC, Banrep, etc.).
- **LLM Layer**: Gemini 2.5 Flash powered extraction and synthesis.
- **Delivery**: Markdown digest generation and email delivery via SMTP.

## Getting Started

### 1. Prerequisites
- Python 3.9+
- Gemini API Key (Optional if using Mock Mode)

### 2. Installation
```bash
pip install -r requirements.txt
```

### 3. Configuration
Copy `.env.example` to `.env` and fill in your details.
```bash
cp .env.example .env
```

To run without an API key, ensure `MOCK_LLM=true` is set in your `.env`.

### 4. Running the Pipeline
```bash
python main.py
```

### 5. Running Tests
```bash
python -m unittest discover tests
```

## Features
- **Automated Ingestion**: Scrapes recent publications from 8+ regional regulators.
- **AI Extraction**: Converts complex regulatory text into structured JSON data.
- **Morning Digest**: Synthesizes multiple publications into a single, desk-ready Markdown report.
- **Mock Mode**: Built-in mock data for scrapers and LLM to allow testing without network or API dependencies.

## Project Structure
- `main.py`: Main entry point and orchestration.
- `scrapers/`: Individual scraping logic for each regulator.
- `llm/`: Prompts and logic for Gemini interaction.
- `utils/`: PDF parsing and other helper functions.
- `delivery/`: Email and notification logic.
- `tests/`: Unit tests for core logic.
