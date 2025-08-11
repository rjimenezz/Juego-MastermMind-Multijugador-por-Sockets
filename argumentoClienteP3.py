import getopt
import sys


def conseguir_argumentos():
    nombre = ""
    ip= "127.0.0.1"
    port = 1234
    opts, atgs = getopt.getopt(sys.argv[1:], "n:i:p:", ["nombre=", "ip=", "port="])
    for o, a in opts:
        if o in ("-n", "--nombre"):
            nombre = a
        elif o in ("-i", "--ip"):
            ip = a
        elif o in ("-p", "--port"):
            port = a

    return nombre, ip, port

def comprobar_argumentos(nombre, ip, port):
    nombre_ok = True
    port_ok = True
    ip_ok = True
    try:
        port = int(port)
    except ValueError:
        port_ok= False

    if len(ip) == 0:
        ip_ok = False

    if nombre == "":
        nombre_ok = False
    return nombre_ok, ip_ok, port_ok


def getName():
    return nombre


def getIp():
    return str(ip)


def getPort():
    return str(port)


nombre, ip, port = conseguir_argumentos()
nombre_ok,ip_ok, port_ok = comprobar_argumentos(nombre, ip, port)
...

if not nombre_ok:
    print("Error en la ejecución de la aplicación. Debe usar el parametro -n o --nombre= con su nombre")
    exit(-1)
if not ip_ok:
    print("Error en la ejecución de la aplicación. Debe usar el parametro -i o --ip= con su dirección ip")
    exit(-1)
if not port_ok:
    print("Error en la ejecución de la aplicación. Debe usar el parametro -o o --port= con el puerto elegido")
    exit(-1)
if not ip_ok or not port_ok:
    exit(-1)
...


if not ip_ok or not port_ok:
    print("Los parametros son incorrectos. Ejecuta python3 argumentosServidor.py -i IP -p PUERTO")
    exit(-1)