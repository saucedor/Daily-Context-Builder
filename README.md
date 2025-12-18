# Daily Context Builder 📋

> **AI-Powered Standup Assistant** - Automatically generate concise standup summaries from your GitHub commits and Calendar events using Claude AI.

Never scramble for standup updates again! This CLI tool fetches your recent development activity and upcoming meetings, then uses Anthropic's Claude to craft a professional 1-minute standup summary.

---

## 🎯 What It Does

Daily Context Builder automatically:
1. **Fetches your GitHub commits** from the last 24 hours (configurable)
2. **Retrieves today's calendar events** from Google Calendar
3. **Generates an AI summary** using Claude that answers:
   - "What did I work on yesterday?"
   - "What am I doing today?"
   - "Any blockers?"

Perfect for daily standups, status reports, or just keeping track of your work!

---

## ✨ Features

- 🤖 **AI-Powered Summaries**: Uses Claude 3.5 Sonnet for intelligent, context-aware summaries
- 🔧 **Flexible Time Windows**: Customize how far back to look for commits
- 📊 **Rich Data Integration**: Combines GitHub activity with calendar schedule
- 🚀 **Simple CLI**: Easy-to-use command-line interface
- 🔒 **Secure**: All API keys stored locally in `.env` file
- 🧪 **Testable**: Built-in test commands for each integration
- 📝 **Fallback Mode**: Works without AI using simple text summaries

---

## 📋 Prerequisites

- **Python 3.10+** installed on your system
- **GitHub account** with a Personal Access Token
- **Anthropic API key** (for Claude AI)
- **Google Calendar** (optional but recommended)

---

## 🚀 Quick Start

### 1. Clone or Download This Project

```bash
cd daily-context-builder
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your favorite editor
notepad .env   # Windows
nano .env      # macOS/Linux
```

Fill in your API keys (see sections below for how to get them):

```env
GITHUB_TOKEN=your_github_token_here
GITHUB_USERNAME=your_github_username
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GOOGLE_CALENDAR_ENABLED=true
```

### 5. Run the Tool!

```bash
python main.py
```

---

## 🔑 Getting API Keys

### GitHub Personal Access Token

1. Go to [GitHub Settings > Developer Settings > Personal Access Tokens](https://github.com/settings/tokens)
2. Click **"Generate new token (classic)"**
3. Give it a descriptive name (e.g., "Daily Context Builder")
4. Select scopes:
   - ✅ `repo` (for private repos) **OR**
   - ✅ `public_repo` (for public repos only)
5. Click **"Generate token"**
6. **Copy the token immediately** (you won't see it again!)
7. Paste into `.env` file as `GITHUB_TOKEN`

### Anthropic Claude API Key

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to **API Keys** section
4. Click **"Create Key"**
5. Copy the API key
6. Paste into `.env` file as `ANTHROPIC_API_KEY`

**Note**: Anthropic API is paid, but offers $5 in free credits for new users. Claude Sonnet costs ~$0.003 per request for this use case.

### Google Calendar API (Optional)

This is more involved but worthwhile:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable **Google Calendar API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Google Calendar API"
   - Click "Enable"
4. Create credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop app" as application type
   - Download the JSON file
   - Rename it to `credentials.json`
   - Place it in the project root directory
5. First run will open a browser for authorization
6. Token will be saved to `token.json` for future use

**Tip**: If you skip Google Calendar, the tool will use mock calendar data.

---

## 💻 Usage

### Basic Usage

```bash
# Generate standup summary (last 24 hours)
python main.py
```

### Advanced Options

```bash
# Look back 48 hours instead of 24
python main.py --hours 48

# Skip AI, show only raw data
python main.py --no-ai

# Show detailed logs during execution
python main.py --verbose

# Display current configuration
python main.py --config
```

### Testing Individual Components

```bash
# Test GitHub integration only
python main.py --test-github

# Test Calendar integration only
python main.py --test-calendar
```

### Example Output

```
======================================================================
  📋 DAILY CONTEXT BUILDER - AI Standup Assistant
======================================================================

──────────────────────────────────────────────────────────────────────
  📡 Step 1/3: Fetching GitHub Commits
──────────────────────────────────────────────────────────────────────

✓ Authenticated as: your_username
🔍 Searching commits since 2025-12-16 10:00:00 UTC...
✓ Scanned 12 repositories
✓ Found 5 commits in the last 24 hours

──────────────────────────────────────────────────────────────────────
  📅 Step 2/3: Fetching Calendar Events
──────────────────────────────────────────────────────────────────────

🔍 Fetching events for today (2025-12-17)...
✓ Found 3 event(s) for today

──────────────────────────────────────────────────────────────────────
  🤖 Step 3/3: Generating Standup Summary
──────────────────────────────────────────────────────────────────────

🤖 Generating standup summary with Claude AI...

✓ Summary generated successfully

──────────────────────────────────────────────────────────────────────
  ✨ YOUR STANDUP SUMMARY
──────────────────────────────────────────────────────────────────────

**Yesterday/Recent Work:**
I worked on improving the authentication flow in the user-service repository,
fixing a critical OAuth token handling bug. I also updated the API documentation
to reflect new endpoint changes in the backend service.

**Today's Plan:**
This morning I have our daily standup at 9 AM, followed by focused development
time. I'll be attending sprint planning at 2 PM and a code review session at 3 PM.
My main focus today is completing the payment integration feature.

**Blockers:**
None at the moment.

======================================================================

💡 Tip: Copy the summary above for your standup meeting!
⏰ Generated at: 2025-12-17 09:00:00
```

---

## 📁 Project Structure

```
daily-context-builder/
├── .env                      # Your API keys (DO NOT COMMIT)
├── .env.example              # Template for .env file
├── .gitignore                # Git ignore rules
├── requirements.txt          # Python dependencies
├── config.py                 # Configuration and environment variable management
├── github_integration.py     # GitHub API integration
├── calendar_integration.py   # Google Calendar API integration
├── llm_summarizer.py        # Claude AI summarization logic
├── main.py                   # Main CLI entry point
├── README.md                 # This file
└── credentials.json          # Google OAuth credentials (optional, not in git)
```

---

## 🛠️ Development

### Running Tests

Each module can be tested independently:

```bash
# Test GitHub integration
python github_integration.py

# Test Calendar integration
python calendar_integration.py

# Test LLM summarizer
python llm_summarizer.py
```

### Code Style

- Clean, well-commented Python code
- Type hints for better IDE support
- Comprehensive error handling
- Modular design for easy extension

---

## 🔧 Troubleshooting

### "Configuration Error - Missing required environment variables"

**Solution**: Make sure you've created a `.env` file and filled in all required keys. Copy from `.env.example` and replace placeholder values.

### "GitHub authentication failed"

**Causes**:
- Invalid or expired GitHub token
- Missing required scopes on the token

**Solution**: Generate a new Personal Access Token with the correct scopes.

### "Google Calendar API error"

**Causes**:
- Missing `credentials.json` file
- API not enabled in Google Cloud Console
- Invalid OAuth token

**Solution**: 
1. Re-download credentials from Google Cloud Console
2. Delete `token.json` and re-authenticate
3. Ensure Calendar API is enabled

### "Anthropic API error"

**Causes**:
- Invalid API key
- Insufficient credits
- Rate limiting

**Solution**: Check your API key and account status at console.anthropic.com

---

## 🌟 Features Roadmap

Future enhancements planned:

- [ ] **Jira Integration**: Include ticket updates
- [ ] **Slack Integration**: Post summary directly to Slack
- [ ] **Multi-day summaries**: Weekly recaps
- [ ] **Team mode**: Aggregate summaries for entire team
- [ ] **Custom prompts**: Personalize AI summary style
- [ ] **Export formats**: Markdown, PDF, HTML output
- [ ] **Scheduled runs**: Cron/Task Scheduler automation

---

## 📄 License

MIT License - feel free to use and modify for your needs!

---

## 🤝 Contributing

This is a personal productivity tool, but contributions are welcome! 

Ideas for improvement:
- Add more integrations (GitLab, Bitbucket, etc.)
- Support for other LLM providers (OpenAI, etc.)
- Better error messages and recovery
- Unit tests

---

## 💬 Questions or Issues?

If you run into problems:

1. Check the troubleshooting section above
2. Run with `--verbose` flag for detailed logs
3. Test each integration separately using `--test-github` or `--test-calendar`
4. Verify all API keys are correctly set in `.env`

---

## ⚡ Quick Reference

```bash
# Installation
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys

# Usage
python main.py                    # Basic usage
python main.py --hours 48         # Custom time window
python main.py --no-ai            # Raw data only
python main.py --verbose          # Detailed output
python main.py --config           # Show configuration
python main.py --test-github      # Test GitHub
python main.py --test-calendar    # Test Calendar
```

---

**Built with ❤️ for developers who hate context-switching**

*Save time, reduce standup anxiety, and never forget what you worked on yesterday!*
