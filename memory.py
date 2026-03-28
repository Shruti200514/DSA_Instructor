def update_memory(history, user_input, bot_response, limit=6):
    history.append({"role": "user", "content": user_input})
    history.append({"role": "assistant", "content": bot_response})
    return history[-limit:]