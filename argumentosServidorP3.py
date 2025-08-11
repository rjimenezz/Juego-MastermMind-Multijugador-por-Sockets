import getopt
import sys


def conseguir_argumentos():
    ip= "127.0.0.1"
    port = 1234
    opts, atgs = getopt.getopt(sys.argv[1:], "i:p:", ["ip=", "port="])
    for o, a in opts:
        if o in ("-i", "--ip"):
            ip = a
        elif o in ("-p", "--port"):
            port = a

    return ip, port


def comprobar_argumentos(ip, port):
    port_ok = True
    ip_ok = True
    try:
        port_ok = int(port)
    except ValueError:
        port_ok= False

    if len(ip) == 0:
        ip_ok = False
    return ip_ok, port_ok


ip, port = conseguir_argumentos()
ip_ok, port_ok = comprobar_argumentos(ip, port)
...
print(conseguir_argumentos())
if not ip_ok:
    print("Error en la ejecución de la aplicación, Debe usar el parametro -i o --ip= con su dirección ip")
    exit(-1)
if not port_ok:
    print("Error en la ejecución de la aplicación. Debe usar el parametro -p o --port= con el puerto elegido")
    exit(-1)
if not ip_ok or not port_ok:
    exit(-1)
...


if not ip_ok or not port_ok:
    print("Los parametros son incorrectos. Ejecuta python3 argumentosServidor.py -i IP -p PUERTO")
    exit(-1)