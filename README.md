# Monitor de Disponibilidad de Direcciones IP

Script desarrollado en Python para supervisar continuamente la disponibilidad de dispositivos y servidores dentro de una red mediante solicitudes ICMP (*ping*).

El sistema permite monitorear múltiples direcciones IP de forma concurrente, identificar cambios en su estado de conectividad (UP/DOWN) y enviar notificaciones automáticas mediante un bot de Telegram cuando se confirma una modificación estable en la disponibilidad de un dispositivo.

El programa está diseñado para ejecutarse como un servicio de Linux utilizando `systemd`, permitiendo que el monitoreo funcione continuamente en segundo plano.

## Estructura de archivos

El directorio de instalación debe contener los siguientes archivos:

```text
monitor_ip/
├── monitor.py
└── ips.txt
```

- `monitor.py`: script encargado de realizar las verificaciones de conectividad y gestionar las notificaciones.
- `ips.txt`: listado de direcciones IP y sus respectivos alias.

## 1. Preparación del entorno

Verificar que Python 3, pip y la utilidad `ping` estén instalados:

```bash
sudo apt update
sudo apt install python3 python3-pip iputils-ping
```

Instalar la biblioteca utilizada para las solicitudes HTTP:

```bash
pip3 install requests
```

## 2. Configuración de direcciones IP

Editar el archivo `ips.txt` e ingresar las direcciones IP que se desean monitorear, acompañadas de un alias descriptivo:

```text
192.168.1.1 Router principal
192.168.1.10 Servidor de base de datos
192.168.1.20 Servidor web
```

Cada línea debe contener una dirección IP y, opcionalmente, el nombre del dispositivo.

## 3. Configuración de Telegram

Dentro de `monitor.py`, configurar las credenciales del bot:

```python
TELEGRAM_TOKEN = "TOKEN_DEL_BOT"
TELEGRAM_CHAT_ID = "ID_DEL_CHAT"
```

Estas credenciales permiten que el sistema envíe notificaciones automáticamente cuando detecte cambios confirmados en la conectividad de los dispositivos.

## 4. Configuración del servicio systemd

Crear un archivo de servicio:

```bash
sudo nano /etc/systemd/system/monitor-ip.service
```

Agregar la siguiente configuración, modificando las rutas y el usuario según corresponda:

```ini
[Unit]
Description=Monitor de disponibilidad de direcciones IP
After=network.target

[Service]
Type=simple
User=USUARIO
WorkingDirectory=/ruta/monitor_ip
ExecStart=/usr/bin/python3 /ruta/monitor_ip/monitor.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

## 5. Habilitar e iniciar el servicio

Recargar la configuración de systemd:

```bash
sudo systemctl daemon-reload
```

Habilitar el servicio para que inicie automáticamente al arrancar el sistema:

```bash
sudo systemctl enable monitor-ip.service
```

Iniciar el servicio:

```bash
sudo systemctl start monitor-ip.service
```

## 6. Administración y monitoreo del servicio

Consultar el estado del servicio:

```bash
sudo systemctl status monitor-ip.service
```

Consultar los registros de ejecución en tiempo real:

```bash
sudo journalctl -u monitor-ip.service -f
```

Detener el servicio:

```bash
sudo systemctl stop monitor-ip.service
```

Reiniciar el servicio:

```bash
sudo systemctl restart monitor-ip.service
```

Deshabilitar el inicio automático:

```bash
sudo systemctl disable monitor-ip.service
```

## Parámetros de monitoreo

Los intervalos de verificación y validación pueden modificarse directamente en `monitor.py`:

| Parámetro | Descripción | Valor predeterminado |
|---|---|---|
| `CHECK_INTERVAL` | Frecuencia de verificación de las IP | 15 segundos |
| `MIN_STATE_DURATION` | Tiempo mínimo para confirmar un cambio de estado | 30 segundos |

El estado de los dispositivos se almacena en `/tmp/ip_status.json`, permitiendo conservar el último estado conocido durante la ejecución del programa.
