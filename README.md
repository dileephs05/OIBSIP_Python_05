# Advanced Python Chat Application

A feature-rich real-time chat application built with Python and Tkinter. Supports user authentication, multiple chat rooms, multimedia sharing, message history, emoji support, notifications, and end-to-end encryption.

## Features

- Graphical User Interface (GUI) with Tkinter
- Real-time messaging using sockets
- User registration and login with JWT authentication
- Multiple chat rooms
- Multimedia sharing (images, files)
- Message history with SQLite
- Notification for new messages
- Emoji support in messages
- End-to-end encryption for secure messaging

## Requirements

- Python 3.8+
- Listed in `requirements.txt` (see above)

## Setup Instructions

1. **Clone the repository:**
    ```
    git clone https://github.com/yourusername/chat-application.git
    cd chat-application
    ```

2. **Install dependencies:**
    ```
    pip install -r requirements.txt
    ```

3. **Run the Server:**
    ```
    python server.py
    ```

4. **Run the Client:**
    ```
    python client.py
    ```

## Usage

- Register or log in with your credentials.
- Join the default room or create your own chat room.
- Start messaging, share multimedia, and use emojis.

## Customization

- **Add more chat rooms** by updating the server and client logic.
- **Change database:** Modify `database.py` for MySQL/PostgreSQL.
- **UI improvements:** Style the Tkinter components with themes or use PyQt for an advanced look.

## Security

- Passwords are hashed before storage.
- All data transmissions are encrypted (when encryption enabled).

## License

MIT

---

*For full implementation details, please refer to the source code and extended documentation inside the repository.*