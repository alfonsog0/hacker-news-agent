# hacker-news-agent

Automated agent that scans Hacker News daily, filters for tech-relevant stories, and creates AI-powered summaries for product and engineering teams.

## Features

- **Daily Automation**: Runs automatically via scheduler with zero manual intervention
- **Smart Filtering**: Identifies tech stories using keyword matching and topic classification  
- **AI Summarization**: Uses Google AI to generate actionable insights with rule-based fallback
- **Email Delivery**: Professional HTML digest sent daily via SMTP
- **Robust Content Extraction**: Handles dead URLs and rate limits with intelligent fallbacks
- **Concurrent Processing**: Fast parallel story analysis and summarization

## Quick Start

```bash
# Setup environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure (copy and customize)
cp .env.example .env
# Add your GOOGLE_API_KEY from https://aistudio.google.com

# Run once manually
python agent.py

# Start daily automation
python scheduler.py
```

## Configuration

Set these in your `.env` file:

```bash
# Core settings
TOP_N=12
SEND_EMAIL=true

# LLM integration  
LLM_PROVIDER=google
GOOGLE_API_KEY=your_api_key_here

# Email delivery (optional)
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
RECIPIENT_EMAILS=team@company.com
```

## Sample Output

Creates daily digest with:
- Top tech stories ranked by relevance and engagement
- AI-generated summaries explaining impact for engineering teams
- Source attribution and topic classification
- Professional formatting for email delivery

## Architecture

- `agent.py` - Main orchestrator with concurrent processing
- `scheduler.py` - Daily automation and error handling
- `email_sender.py` - HTML email delivery via SMTP
- `fetch.py` - Robust article content extraction  
- `llm.py` - AI summarization with Google AI integration
- `hn_client.py` - Hacker News API client with comment fallback
- `filter.py` - Tech story classification and topic tagging
- `rank.py` - Story importance scoring algorithm