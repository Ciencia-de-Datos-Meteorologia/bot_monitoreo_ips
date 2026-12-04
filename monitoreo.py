#!/usr/bin/env python3
import subprocess
import threading
import time
import json
import requests
from collections import defaultdict

# ===== Configuración =====
IP_LIST_FILE = "ips.txt"
STATE_FILE = "/tmp/ip_status.json"
TELEGRAM_TOKEN = "8502670858:AAG3xR7KfAcJRQKcTmfGAnKpME1coO22weE"
TELEGRAM_CHAT_ID = "-4822411114"
CHECK_INTERVAL = 15  # segundos
MIN_STATE_DURATION = 30  # segundos mínimo para considerar el cambio estable

# ===== Variables globales =====
# Diccionario para rastrear el tiempo del último cambio de estado
state_change_time = defaultdict(float)
# Diccionario para rastrear el estado actual temporal
current_state = {}

# ===== Funciones =====
def ping(ip):
    """Retorna True si la IP responde, False si no"""
    result = subprocess.run(
        ["ping", "-c", "1", "-W", "1", ip],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return result.returncode == 0

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print(f"Error enviando Telegram: {e}")

def load_previous_state():
    try:
        with open(STATE_FILE, "r") as f:
            data = json.load(f)
            # Inicializar el tiempo de cambio para cada IP
            for ip in data.keys():
                state_change_time[ip] = time.time()
            return data
    except FileNotFoundError:
        return {}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)

def check_ip(ip, alias, state, lock):
    global state_change_time, current_state
    
    current_status = "UP" if ping(ip) else "DOWN"
    current_time = time.time()
    
    with lock:
        if ip not in state_change_time:
            state_change_time[ip] = current_time
            current_state[ip] = current_status
            return
        
        if current_state.get(ip) != current_status:
            state_change_time[ip] = current_time
            current_state[ip] = current_status
            print(f"{time.strftime('%Y-%m-%d %H:%M:%S')}: {alias} ({ip}) cambió temporalmente a {current_status} (en observación...)")
            return
        
        duration = current_time - state_change_time[ip]
        
        if (duration >= MIN_STATE_DURATION and
            state.get(ip) != current_status):
            
            state[ip] = current_status
            message = (
                f"{time.strftime('%Y-%m-%d %H:%M:%S')}: "
                f"{alias} ({ip}) cambió a {current_status} "
                f"(estable por {int(duration)}s)"
            )
            print(message)
            send_telegram(message)

# ===== Loop principal =====
def main():
    lock = threading.Lock()
    state = load_previous_state()

    while True:
        threads = []
        with open(IP_LIST_FILE) as f:
            for line in f.read().splitlines():
                line = line.strip()
                if not line:
                    continue

                parts = line.split(maxsplit=1)
                ip = parts[0]
                alias = parts[1] if len(parts) > 1 else ip

                t = threading.Thread(
                    target=check_ip,
                    args=(ip, alias, state, lock)
                )
                t.start()
                threads.append(t)

        for t in threads:
            t.join()

        save_state(state)
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
