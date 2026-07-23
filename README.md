# AI-Powered Virtual Assistant

## Description
AI-Powered Virtual Assistant is a Flask web application that allows users to register, log in, and chat with an AI assistant. The application stores users, conversations, and messages in SQLite. Assistant responses are generated through the Gemini API when a `GEMINI_API_KEY` environment variable is configured.

## Features
- Homepage with project overview
- User registration and login
- Password hashing using Werkzeug
- SQLite database storage
- Saved conversation history
- Multiple chat conversations
- Delete chat option
- Gemini API integration
- Conversation context support
- Fallback demo response if no AI key is configured
- Polished chat UI with message bubbles
- Loading state when sending a message

## Technologies Used
- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Gemini API

## Local Setup
1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set your Gemini API key as an environment variable.

PowerShell current terminal:

```powershell
$env:GEMINI_API_KEY="your_key_here"
```

PowerShell permanent setting:

```powershell
setx GEMINI_API_KEY "your_key_here"
```

Do not put API keys directly inside the code.

3. Run the project:

```bash
python app.py
```

4. Open the site:

```text
http://127.0.0.1:5000/
```

## Render Deployment
Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
gunicorn app:app
```

Add `GEMINI_API_KEY` in Render's environment variables.

## Notes
This project uses SQLite for local development and demonstration. On free hosting platforms, local SQLite data may reset after redeploys or restarts. A production version would use PostgreSQL or another persistent database.
