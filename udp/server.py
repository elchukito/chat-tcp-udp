import socket
import threading
import os
import time
import json
from datetime import datetime
from pathlib import Path
 
users = {}
print_enabled = False

LOG_FILE = Path('udp/log_chat.json')
log_lock = threading.Lock()


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def current_timestamp():
    return datetime.now().isoformat(timespec='seconds')


def read_logs():
    if not LOG_FILE.exists():
        return []

    try:
        with LOG_FILE.open('r', encoding='utf-8') as file:
            data = json.load(file)
            if isinstance(data, list):
                return data
            return []
    except json.JSONDecodeError:
        return []


def save_log_chat(event, addr=None, name=None, message=None, details=None):
    entry = {
        "timestamp": current_timestamp(),
        "event": event
    }

    if addr is not None:
        entry["source"] = {
            "host": addr[0],
            "port": addr[1]
        }

    if name is not None:
        entry["name"] = name

    if message is not None:
        entry["message"] = message

    if details is not None:
        entry["details"] = details

    with log_lock:
        logs = read_logs()
        logs.append(entry)

        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with LOG_FILE.open('w', encoding='utf-8') as file:
            json.dump(logs, file, ensure_ascii=False, indent=2)


def load_messages():
    return read_logs()


def print_chat_logs():
    logs = load_messages()

    if not logs:
        print('<<nenhum log encontrado>>')
        return

    for i, log in enumerate(logs, start=1):
        timestamp = log.get("timestamp", "sem timestamp")
        event = log.get("event", "sem evento")
        source = log.get("source", {})
        host = source.get("host", "desconhecido")
        port = source.get("port", "desconhecido")
        name = log.get("name", "desconhecido")
        message = log.get("message")

        print(f'[{i}] {timestamp}')
        print(f'    event : {event}')
        print(f'    source: {host}:{port}')
        print(f'    name  : {name}')
        if message is not None:
            print(f'    msg   : {message}')
        print('-' * 50)


def print_chat_history():
    logs = load_messages()

    for i, log in enumerate(logs, start=1):
        event = log.get("event", "sem evento")
        name = log.get("name", "desconhecido")
        message = log.get("message")

        if event == 'client_join':
            print(f'[{name}] <<joined chat>>')
        elif event == 'client_exit':
            print(f'[{name}] <<exit chat>>')
        elif event == 'message':
            print(f'[{name}]: {message}')
        else:
            pass

# def save_message(name, message):
#   file = open('udp/logChat.txt', 'a', encoding='utf-8')
#   file.write(f'{name}!#{message}\n')
#   file.flush()

def listen(server_socket):
    while True:
        data, addr = server_socket.recvfrom(1024)

        name, message = data.decode('utf-8').split('!#', 1)

        if message == '/EXIT':
            users.pop(addr)

            save_log_chat("client_exit", addr, name, message)

            if print_enabled:
                print(f'[{name}] <<saiu do chat>>')
        elif message == '/JOIN':
            users[addr] = name

            save_log_chat("client_join", addr, name, message)

            if print_enabled:
                print(f'[{name}] <<se juntou ao chat>>')
        else:
            save_log_chat("message", addr, name, message)

            if print_enabled:
                print(f'[{name}] diz: {message}')

def start_server(host, port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind((host, port))

    print(f'Server Started at {host}:{port}')

    save_log_chat("server_start")

    t = threading.Thread(target=listen, args=(server_socket,))
    t.daemon = True
    t.start()

if __name__ == '__main__':
    # HOST = 'ip da rede'
    HOST = 'localhost'
    PORT = 8000

    start_server(HOST, PORT)

    while True:
        clear_screen()
        print('(1) open chat')
        print('(2) list users')
        print('(3) exit')
        print('(4) chat logs')
        op = input("server> ")

        clear_screen()
        if op == '1':
            print_chat_history()
            while True:
                print_enabled = True
                if input('[SERVER] say: >>press "Enter" to exit the chat<<\n') == '':
                    print_enabled = False
                    break

        elif op == '2':
            # deixar bonito e poder sair
            for addr, name in users.items():
                print(f'{name}\n')
            input('\nPressione Enter para voltar...')

        elif op == '3':
            save_log_chat("server_shutdown")
            print('Disconnect from server', end='', flush=True)
            for i in range(3):
                print('.', end='', flush=True)
                time.sleep(1)
            print('\ndisconnected from server')
            print('<<Thank you for choosing our aplication!>>')
            break

        elif op == '4':
            print_chat_logs()
            input('\nPressione Enter para voltar...')

        else:
            print('<<invalid option!>>')
            input('\nPress ENTER to continue...')