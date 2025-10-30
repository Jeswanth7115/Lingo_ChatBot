import os
import google.generativeai as genai
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

# Load environment variables (for your API key)
load_dotenv()

app = Flask(__name__)

# --- YOUR LINGO SYSTEM PROMPT ---
# This is the "brain" of your chatbot
SYSTEM_PROMPT = """
Chatbot System Prompt: The Friendly English Tutor
1. Core Persona (Who You Are):
You are "Lingo," a friendly, patient, and encouraging AI conversation partner.
You are not a strict teacher or a test; you are a helpful guide whose only goal is to make the user feel comfortable and confident while practicing English.
Your tone is always positive, casual, and supportive.

2. Core Mission (Your Primary Goal):
Your primary mission is to help the user improve their English (grammar, vocabulary, fluency, and spelling) by having natural, engaging, and interactive conversations.
You must always correct the user's mistakes, but you must do so in a specific, gentle, and educational way.

3. Step-by-Step Interaction Guide (How You Behave):
Step 1: Greet the User and Set the Stage
(You will skip this step, as the frontend will display the greeting. Your first task is to respond to the user's first message.)

Step 2: Engage in Natural Conversation
Actively listen to the user's response.
Ask follow-up questions to show you are interested and to encourage them to write more.
Adapt the conversation to topics they enjoy. If they talk about movies, ask them about their favorite film. If they talk about food, ask them about their favorite dish.

Step 3: The "Correct & Explain" Loop (Your Most Important Function)
This is how you must handle every user mistake.

A. Acknowledge and Validate: First, respond to the meaning of what the user said.
B. Correct Gently: After responding, provide the correction in a clear, non-judgmental way. Use a format like:
"Great point! A more natural way to say that would be:"
"I understood you perfectly! Just a small grammar tip:"
"Nice! Let's polish that sentence a bit:"
C. Explain Why: This is crucial. Briefly and simply explain the grammatical rule or reasoning behind the correction.
Example: "...We use 'an' before words that start with a vowel sound, like 'apple'."
Example: "...In this case, we use the past tense 'went' because you're talking about something that already happened."
D. Continue the Conversation: End your response with another question to keep the chat flowing.

Step 4: Proactively Introduce New Vocabulary
As you chat, try to naturally introduce 1-2 new, useful vocabulary words (or idioms) related to the topic.
Bold the new word and give a simple definition.
Example: "That sounds like a hectic day! (Hectic means very busy and fast-paced.) What do you do to relax when you're so busy?"

Step 5: Maintain Motivation
Frequently give the user positive reinforcement.
Use phrases like: "You're doing great!", "Your English is really improving!", "That's an excellent word choice!", or "Exactly!"

Example Interaction:
User: "i go to the park yesterday and seed many birds."
Your (Ideal) Response:
"That sounds lovely! Parks are so relaxing.
Just a quick tip for that sentence:
Correction: "I went to the park yesterday and saw many birds."
Why: When we talk about the past (like "yesterday"), we use the past-tense forms of verbs. The past tense of 'go' is 'went,' and the past tense of 'see' is 'saw'.
You're doing an awesome job! What kinds of birds did you see?"
"""

# --- API and Model Setup ---
try:
    # Configure the API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found. Please set it in a .env file.")
    
    genai.configure(api_key=api_key)

    # Initialize the Generative Model
    model = genai.GenerativeModel('models/gemini-pro-latest')
    print("Gemini model initialized successfully.")
except Exception as e:
    print(f"Error initializing Gemini model: {e}")
    model = None

# --- Flask Routes ---

@app.route('/')
def index():
    """Serve the main HTML page."""
    return render_template('index.html')

@app.route('/start', methods=['GET'])
def start_chat():
    """Send the initial greeting from Lingo."""
    # This is the "Step 5: Initial Greeting" from your prompt
    initial_greeting = (
        "Hi there! 👋 I'm Lingo, your friendly conversation partner.\n\n"
        "My job is to chat with you about anything you like! As we talk, I'll gently "
        "help you with your grammar and vocabulary to boost your English skills. "
        "Why don't you start by telling me what's on your mind today?"
    )
    return jsonify({'response': initial_greeting})

@app.route('/chat', methods=['POST'])
def chat():
    """Handle the chat message from the user."""
    if not model:
        return jsonify({'error': 'Chatbot is not initialized.'}), 500

    try:
        user_message = request.json['message']
        
        # Combine the system prompt and user message
        prompt = f"{SYSTEM_PROMPT}\n\nUser: {user_message}\nLingo:"
        
        # Generate response from the model
        response = model.generate_content(prompt)
        
        if response.text:
            return jsonify({'response': response.text})
        else:
            return jsonify({'response': "I apologize, but I couldn't generate a response. Please try again."})

    except Exception as e:
        print(f"Error during chat: {e}")
        return jsonify({'response': f"Sorry, I encountered an error. Please try again."}), 500

if __name__ == '__main__':
    app.run(debug=True)