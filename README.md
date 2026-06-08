# Buffer Social Media Automation

An advanced, open-source automation script for publishing and scheduling content across multiple social media platforms simultaneously using the new [Buffer GraphQL API](https://buffer.com/developers/api). 

Designed to be easily integrated into larger AI agent workflows, CI/CD pipelines, or just run locally as a powerful CLI tool.

## ✨ Features

- **Multi-Channel Cross-Posting:** Post to Twitter/X, LinkedIn, Facebook, etc., simultaneously from a single payload.
- **Reliable Image Hosting Built-In:** Automatically uploads local image files to a public URL (`freeimage.host`) before sending to Buffer to prevent timeout errors.
- **Link Previews:** Cleanly mounts rich preview cards for URLs.
- **Advanced Scheduling:** Support for instant posting (`shareNow`), queuing (`addToQueue`), or exact custom timing (`customScheduled`).
- **Twitter/X Threads:** Native support for publishing threaded tweets.
- **Smart Error Handling:** Automatically queries the Buffer API for the exact `rawError` if a post fails (e.g., media size constraints, expired tokens).

## 🚀 Getting Started

### Prerequisites
1. **Python 3.x**
2. Install the required `requests` library:
   ```bash
   pip install requests
   ```
3. A **Buffer Access Token**. You can generate one from the [Buffer Developer Dashboard](https://buffer.com/developers/api).
4. The **Channel IDs** of the social networks you want to post to.

### Configuration

You can either hardcode the credentials inside `buffer_poster.py` or (recommended) set them as environment variables:

```bash
export BUFFER_ACCESS_TOKEN="your_token_here"
export FREEIMAGE_API_KEY="your_optional_freeimage_key" # Defaults to a public key if not set
```

Open `buffer_poster.py` and modify the `--- CONFIGURATION ---` block to set up your post:

```python
# List of Buffer Channel IDs to post to simultaneously
CHANNEL_IDS = [
    "68f018c0669aff...", # e.g. Twitter
    "65e019b1558bee..."  # e.g. LinkedIn
]

POST_TEXT = "This is my automated multi-channel post!"

# Media Options (Provide ONE or leave None)
IMAGE_PATH = "./assets/my_chart.png"
# LINK_URL = "https://example.com"

# Scheduling Options
SCHEDULE_MODE = "shareNow" # or "addToQueue" or "customScheduled"
```

### Usage

Simply execute the script:
```bash
python buffer_poster.py
```

## 🤖 AI Agent Integration
This script was originally designed as a "Skill" for AI CLI Agents (like Claude, Gemini, or custom LLM wrappers). If you are building an agent, you can instruct it to dynamically populate the `CONFIGURATION` variables in this script based on user prompts and execute it headlessly.

## 🤝 Contributing
Feel free to open an issue or submit a PR if you'd like to add features (like video support, Instagram carousels, or additional image hosting providers)!

## 📄 License
MIT License
