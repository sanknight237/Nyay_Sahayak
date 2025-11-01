import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from a .env file
load_dotenv()

# --- Configuration ---
app = Flask(__name__)
CORS(app)

# --- Groq API Configuration ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("No GROQ_API_KEY found in environment variables. Please set it in your .env file.")
client = Groq(api_key=GROQ_API_KEY)


# --- NEW: Load System Prompt from External File ---
# This function reads the AI's instructions from prompt.txt
def load_system_prompt():
    """Loads the system prompt from a file named prompt.txt."""
    try:
        with open("prompt.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print("CRITICAL ERROR: prompt.txt not found. The application cannot start without it.")
        # In a real app, you might have a default fallback, but for this project, it's better to fail fast.
        return "You are a helpful assistant. The main prompt file is missing."

# Load the system prompt into a variable when the application starts
SYSTEM_PROMPT = load_system_prompt()


# --- Flask Routes ---
@app.route('/')
def home():
    """ A simple route to check if the server is running. """
    return "<h1>Nyay Sahayak AI Backend (Modular Prompt) is running!</h1>"


@app.route('/api/chat', methods=['POST'])
def chat():
    """ Main API endpoint for chat. """
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({'error': 'No message provided'}), 400

    user_message = data.get('message')
    print(f"Received message: {user_message}")

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": user_message,
                }
            ],
            model="llama-3.3-70b-versatile",
        )
        
        bot_response = chat_completion.choices[0].message.content
        print(f"AI Response: {bot_response}")
        return jsonify({'response': bot_response})

    except Exception as e:
        print(f"An error occurred: {e}")
        error_message = "Sorry, I'm having trouble connecting to my brain right now. Please check the server configuration and API key."
        return jsonify({'error': error_message}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)

