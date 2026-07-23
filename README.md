# AI-Powered Virtual Assistant

## Live Demo

https://ai-virtual-assistants.onrender.com/

## Project Description
AI-Powered Virtual Assistant is a web application built with Flask. The goal of the project is to create a simple virtual assistant website where users can create an account, log in, and have conversations with an AI chatbot.

The application stores user accounts, chat conversations, and messages in a SQLite database. The assistant uses the Gemini API to generate responses. The project also keeps recent conversation context, which allows the assistant to answer based on earlier messages in the same chat.

## Main Features

- User registration
- User login and logout
- Password hashing for account security
- AI chatbot responses using the Gemini API
- Saved conversation history
- Multiple chat conversations
- New chat creation
- Delete chat option
- Recent conversation memory
- SQLite database storage
- Render deployment

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Gemini API
- Render
- GitHub

## Local Setup
1) Download or clone project
2) Install required packages

Do this below on bash:

pip install -r requirements.txt
Then set Gemini API key in envirment variable

Do this below for PowerShell:

setx GEMINI_API_KEY "your_key_here"

4) Type "python app.py" on bash
5) Open the website

## Setting it up on RENDER
The project is used by Render as a web service

Below is what you you add to Render settings after linking Github

Build Command:
pip install -r requirements.txt

Start Command:
gunicorn app:app

Enviormental variables:
GEMINI_API_KEY = (Your Gemini API)
SECRET_KEY = Random Generate

*API KEY IS STORED IN ENVIORMENTAL VARIABLES AND WILL NOT SHOW IN GITHUB

## Creator
Noah Mua


