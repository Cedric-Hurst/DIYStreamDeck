import socket
import json
from pcserver.env import load_env_from_file, host_port
from pcserver.protocol import build_response, translate_json_command
from pcserver.handlers import handle_legacy, handle_structured


def start_server():
    load_env_from_file()
    HOST, PORT = host_port()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen(5)
        print(f"PC Command Server listening on port {PORT}")

        while True:
            conn, addr = s.accept()
            print(f"Connected by {addr}")
            with conn:
                buffer = ""
                try:
                    while True:
                        chunk = conn.recv(4096)
                        if not chunk:
                            break
                        buffer += chunk.decode("utf-8", errors="ignore")

                        while "\n" in buffer:
                            line, buffer = buffer.split("\n", 1)
                            line = line.strip("\r\n ")
                            if not line:
                                continue

                            if line.startswith("{"):
                                try:
                                    obj = json.loads(line)
                                    req_id = obj.get("id")
                                    cmd = obj.get("command")
                                    args = obj.get("args") if isinstance(obj.get("args"), dict) else {}
                                    if not isinstance(cmd, str) or not cmd:
                                        resp = build_response(cmd or "", args, "Invalid command", req_id)
                                    else:
                                        legacy = translate_json_command(cmd, args)
                                        if legacy is None:
                                            try:
                                                result = handle_structured(cmd, args)
                                            except Exception as e:
                                                result = f"Error: {e}"
                                        else:
                                            result = handle_legacy(legacy)
                                        resp = build_response(cmd, args, result, req_id)
                                except Exception as e:
                                    resp = (json.dumps({
                                        "status": "error",
                                        "error": f"Malformed JSON: {e}",
                                    }) + "\n").encode("utf-8")
                                conn.sendall(resp)
                                continue

                            # Legacy single-line command mode
                            response = handle_legacy(line)
                            conn.sendall(response.encode("utf-8"))
                except Exception as e:
                    print(f"Error handling connection: {e}")
            print("Connection closed")


if __name__ == "__main__":
    start_server()

