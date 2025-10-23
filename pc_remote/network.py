import socket
import time
import os

try:
    # Load .env into environment if available
    from config import load_env  # type: ignore
    load_env()
except Exception:
    pass

SERVER_IP = os.getenv("SERVER_IP", "192.168.86.218")
PORT = int(os.getenv("PORT", "9999"))
PING_INTERVAL = int(os.getenv("PING_INTERVAL", "3"))


def send_command(command, result_label=None):
    """Send a command to the PC server and optionally update a UI label with the result."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((SERVER_IP, PORT))
            s.sendall(command.encode("utf-8"))
            response = s.recv(4096).decode("utf-8")

            if result_label is not None:
                # Ensure UI update is on the Tkinter thread
                try:
                    result_label.after(0, lambda: result_label.config(text=f">> {response}"))
                except Exception:
                    # Fallback if .after isn't available
                    result_label.config(text=f">> {response}")
            return response

    except Exception as e:
        if result_label is not None:
            try:
                result_label.after(0, lambda: result_label.config(text=f"Error: {e}"))
            except Exception:
                result_label.config(text=f"Error: {e}")
        return None


def check_server_status(server_status_label):
    """Continuously ping the server and update a status label in a thread-safe way."""
    while True:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(2)
                s.connect((SERVER_IP, PORT))
                server_status_label.after(0, lambda: server_status_label.config(text="PC Online", foreground="green"))
        except Exception:
            server_status_label.after(0, lambda: server_status_label.config(text="PC Offline", foreground="red"))
        time.sleep(PING_INTERVAL)
