from agent import ask_coffee_ai

def get_chatbot_response(user_message, chat_history=None):
    if isinstance(chat_history, list) and chat_history:
        return ask_coffee_ai(chat_history)
    return ask_coffee_ai([{"role": "user", "content": str(user_message)}])
