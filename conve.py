import tkinter as tk

# Function for chatbot response
def chatbot_response(user_message):
    user_message = user_message.lower()

    if "hello" in user_message or "hi" in user_message:
        return "Hello! How can I help you?"

    elif "how are you" in user_message:
        return "I am doing great! Thanks for asking."

    elif "your name" in user_message:
        return "I am your chatbot."

    elif "python" in user_message:
        return "Python is a popular programming language."

    elif "bye" in user_message:
        return "Goodbye! Have a nice day."

    else:
        return "Sorry, I don't understand that yet."


# Function when Send button is clicked
def send_message():
    user_message = entry.get()

    if user_message.strip() == "":
        return

    # Show user's message
    chat_box.insert(tk.END, "You: " + user_message + "\n")

    # Get chatbot response
    response = chatbot_response(user_message)

    # Show chatbot response
    chat_box.insert(tk.END, "Bot: " + response + "\n\n")

    # Clear input box
    entry.delete(0, tk.END)


# Create window
window = tk.Tk()
window.title("My Chatbot")
window.geometry("500x500")


# Chat display area
chat_box = tk.Text(window, height=20, width=55)
chat_box.pack(pady=10)


# Input box
entry = tk.Entry(window, width=40)
entry.pack(side=tk.LEFT, padx=10)


# Send button
send_button = tk.Button(window, text="Send", command=send_message)
send_button.pack(side=tk.LEFT)


# Welcome message
chat_box.insert(tk.END, "Bot: Hello! I am your chatbot. How can I help you?\n\n")


# Run the application
window.mainloop()