from argumentoClienteP3 import *
from newSocket import *
import time
import pickle

class TCPclienteEjemplo():
    def __init__(self,nombreJugador, nombreServidor, clientPort):
        self.nombreJugador = nombreJugador
        self.nombreServidor = nombreServidor
        self.clientPort = clientPort
        self.clientSocket = None
        self.mensajeModificado = None
        self.jugando = None

    def conexion(self):
        self.clientSocket = newSocket(socket(AF_INET, SOCK_STREAM))
        self.clientSocket.connect((self.nombreServidor, self.clientPort))
    
    def enviarMensaje(self, mensaje):
        self.clientSocket.send(mensaje.encode())

    def recibirMensaje(self):
        mensajeModificado = self.clientSocket.recv(1024)
        return mensajeModificado.decode()

    def cerrarServidor(self):
        self.clientSocket.close()

    def comunication(self):
        if self.clientSocket is None:
            self.conexion()

        # MENSAJE PARA RECOPILAR DATOS
        mensajeInfo = "INFO#" + getIp() + "#" + getPort() + "#" + getName()
        self.enviarMensaje(mensajeInfo)
        listmensaje1Mostrar = self.recibirMensaje().split("#")
        print(listmensaje1Mostrar[1])

        # MENSAJE DE SALUDO PARA ALMACENAR NOMBRE
        mensajeSaludo = "HELLO#" + getName()
        self.enviarMensaje(mensajeSaludo)
        respuesta1 = ""
        senyal = False
        while senyal is False: # Bucle para que el jugador pueda volver a jugar una vez termine
            self.jugando = False
            print()
            listmensaje2 = "Menu de juego:"
            print(listmensaje2)
            print(self.recibirMensaje()) # Imprimo el menu de juego
            respuesta = False
            while respuesta is False: # Bucle para comprobar si la opcion marcada es posible en el menu
                try:
                    respuesta1 = input("¿Que desea hacer? ")
                    if respuesta1 == "C" or respuesta1 == "c" or respuesta1 == "U" or respuesta1 == "u" \
                            or respuesta1 == "S" or respuesta1 == "s":
                        respuesta = True
                    else:
                        raise ValueError
                except ValueError:
                    print("Esa accion NO existe, elije de nuevo entre las opciones del menu")

            turnosMax = ""
            if respuesta1 == "C" or respuesta1 == "c":
                mensajeCrearPartida = "CREAR#" + respuesta1
                self.enviarMensaje(mensajeCrearPartida)
                print("Configurando partida... \n")
                time.sleep(0.5)
                listmensaje5 = "TIPO: Espera#- Espere a que se una un jugador"
                listaMensaje5Mostrar = listmensaje5.split("#")
                print(listaMensaje5Mostrar[1])
                self.recibirMensaje()
                print("Conexion realizada \n")

                while (type(turnosMax) != int) or (turnosMax <= 0): # Bucle para turnos
                    try:
                        listmensaje6 = "TIPO: Incializacion#Elije el número de turnos maximos que quieres jugar: "
                        listMensaje6Mostrar = listmensaje6.split("#")
                        turnosMax = int(input(f"{listMensaje6Mostrar[1]} "))
                        if turnosMax <= 0:
                            raise ValueError
                    except ValueError:
                        listmensaje6 = "Error! El numero de turnos que se ha introducido no es correcto "
                        print(listmensaje6)

                mensaje1 = "TURNOS#" + str(turnosMax)
                self.enviarMensaje(mensaje1)
                self.jugando = True # Para que se meta en el if self.jugando == True (Linea 191)

            elif respuesta1 == "U" or respuesta1 == "u":
                mensajeUnionPartida = "UNION#" + respuesta1
                self.enviarMensaje(mensajeUnionPartida)
                mensajePrueba = self.recibirMensaje()  # Si se une y no hay partida
                codigoPrueba = mensajePrueba.split("#")  # creará una partida y si no se unirá

                if codigoPrueba[0] == "CREAR": # Mismo if que el anterior
                    print(codigoPrueba[1])
                    mensajeCreaPartida = "CREAR#" + respuesta1
                    self.enviarMensaje(mensajeCreaPartida)
                    print("Configurando partida...")
                    time.sleep(0.5)
                    listmensaje5 = "TIPO: Espera#- Espere a que se una un jugador"
                    listaMensaje5Mostrar = listmensaje5.split("#")
                    print(listaMensaje5Mostrar[1])
                    self.recibirMensaje()
                    print()
                    print("Conexion realizada \n")

                    while (type(turnosMax) != int) or (turnosMax <= 0):
                        try:
                            listmensaje6 = "TIPO: Incializacion#Dame el número de turnos maximos: "
                            listmensaje6Mostrar = listmensaje6.split("#")
                            turnosMax = int(input(f"{listmensaje6Mostrar[1]}"))
                            if turnosMax <= 0:
                                raise ValueError
                        except ValueError:
                            listmensaje6 = "Error has introducido de forma incorrecta el número de turnos."
                            print(listmensaje6)

                    mensaje1 = "TURNOS#" + str(turnosMax)
                    self.enviarMensaje(mensaje1)
                    self.jugando = True

                elif codigoPrueba[0] == "UNIRSE":
                    print(codigoPrueba[1])
                    menuRecibido = self.clientSocket.recv(1024)
                    diccionario = pickle.loads(menuRecibido) # Cargamos el diccionario que hemos recibido del servidor
                    listmensaje3 = "Partidas en curso:"
                    print(listmensaje3)
                    print(f" {diccionario} \n") # Mostramos el diccionario de partidas con el identificador de cada una
                    listmensaje4 = "TIPO: Seleccion de partida#Elija el identificador de partida (nº) al que quiera unirse: "
                    listmensaje4Mostrar = listmensaje4.split("#")
                    partidaPedida = None
                    condicion = True
                    while condicion is True: # Bucle para comprobar el identificador pedido y
                        # no se una a partidas con id's que no existen
                        try:
                            partidaPedida = int(input(f"{listmensaje4Mostrar[1]}"))
                            if partidaPedida <= 0:
                                raise ValueError
                            else:
                                print("Buscando partida...")
                                time.sleep(0.25)
                                for z in diccionario.values():
                                    if partidaPedida == z:
                                        print("Partida encontrada \n")
                                        condicion = False
                                if condicion is True:
                                    print("La partida solicitada NO existe, intentelo de nuevo")
                        except ValueError:
                            print("Lo que ha introducido NO es valido. Introduzca un identificador valido")

                    mensajePartidaPedida = "IDPARTIDA#" + str(partidaPedida)
                    self.enviarMensaje(mensajePartidaPedida)
                    listamensaje5 = "TIPO: Espera#- Esperando que el otro jugador asigne el numero maximo de turnos de la partida"
                    listamensaje5Mostrar = listamensaje5.split("#")
                    print(listamensaje5Mostrar[1])

            elif respuesta1 == "S" or respuesta1 == "s":  # Si envia S saldra de la partida y se cerrara la ejecucion
                mensajeSalirPartida = "SALIR#" + respuesta1
                self.enviarMensaje(mensajeSalirPartida)
                mensajeAbandonar = self.recibirMensaje()
                print(mensajeAbandonar)
                break

            n = 0
            while n < 2: # Bucle para que el que no esta jugando espere y cuando termine el otro juegue, y viceversa
                if self.jugando is True: # Condicional del jugador que juega
                    listmensaje7 = "TIPO: Esperar#- Esperando a que el otro jugador escriba la combinación secreta"
                    listMensaje7Mostrar = listmensaje7.split("#")
                    print(listMensaje7Mostrar[1])
                    listmensaje = self.recibirMensaje().split("#")
                    print(listmensaje[1])
                    turnoActual = 0
                    ganador = False
                    print()
                    while (turnoActual <= turnosMax) and (ganador is False): # Juega el cliente hasta que termina turnos o gana
                        combiJugar = input("Escribe tu combinacion con la que gastaras un turno y jugaras: ")
                        mensaje3 = "JUGAR#" + str(combiJugar)
                        self.enviarMensaje(mensaje3)
                        listmensaje2 = self.recibirMensaje().split("#")
                        for i in listmensaje2: # Muestra los resultados del turno que se ha gastado
                            print(" ", i)

                        print()

                        if listmensaje2[0].split(": ")[1] == "Ganador":  # Cuando gana
                            ganador = True

                        if len(listmensaje2) >= 4:
                            turnoActual = int(listmensaje2[4].split(": ")[1])  # Solo cuenta los turnos en los que juega el cliente

                        if listmensaje2[0].split(": ")[1] == "Fin de la partida":  # Para que sume el último turno y salga del bucle
                            turnoActual = turnoActual + 1

                    n = n + 1 # Contador para que el bucle se ejecute (2 veces, que jueguen ambos jugadores)
                    if n == 2: # Condicional para que se envie el mensaje ENDVIEW y salga del bucle
                        print("Se ejecuta condicional del jugador que juega")
                        mensajeDejaJuego="ENDVIEW#Se finalizo el juego"
                        self.enviarMensaje(mensajeDejaJuego)
                        print()
                        break

                    self.jugando = False # Para que el primer jugador cambie
                    mensajeJuegoTerminado = "NEWGAME#Permiso enviado a jugador2 para jugar"
                    self.enviarMensaje(mensajeJuegoTerminado)

                if self.jugando is False: # Condicional para el jugador que se mantiene esperando
                    listmensaje8 = self.recibirMensaje()
                    listmensaje8Mostrar = listmensaje8.split("#")
                    print(listmensaje8Mostrar[1])
                    listmensaje9 = "TIPO: Configuracion de la palabra secreta#Escribe la combinación secreta," \
                                " si escribe 'nocombiCode' o escribe de forma incorrecta la clave secreta" \
                                " se generara aleatoriamente una combinacion secreta: "
                    listmensaje9Mostrar = listmensaje9.split("#")
                    combiSecret = input(f"{listmensaje9Mostrar[1]}")
                    mensaje2 = "COMBINACION#" + str(combiSecret)
                    self.enviarMensaje(mensaje2)
                    listmensaje10 = "TIPO: Espera#- Esperando a que el otro jugador termine de jugar"
                    listmensaje10Mostrar = listmensaje10.split("#")
                    print()
                    print(listmensaje10Mostrar[1])
                    n = n + 1
                    if n == 2: # Para que se salga del bucle
                        print(self.recibirMensaje())
                        print()
                        break
                    listmensajeTurnosMax = self.recibirMensaje()
                    print("HOLA", listmensajeTurnosMax)
                    turnosMax = int(listmensajeTurnosMax.split(": ")[1])
                    self.jugando = True

            mensajeFinPartida = "OVER#Se mostraran los resultados" # Mensaje para mostrar resultados de ambos jugadores
            self.enviarMensaje(mensajeFinPartida)
            mensajeResultado = self.recibirMensaje()
            print("- ", mensajeResultado)

            print()

            mensajeSocket = self.recibirMensaje()
            mensajeFinalCLiente = input(mensajeSocket)
            if mensajeFinalCLiente == "s" or mensajeFinalCLiente == "S": # Condicionales por si quieren seguir jugando
                mensajeSeguirJugando = "HELLO#" + mensajeFinalCLiente
                self.enviarMensaje(mensajeSeguirJugando)
            elif mensajeFinalCLiente == "N" or mensajeFinalCLiente == "n": # Condicionales por si quieren salir
                mensajeSalirPartida2 = "SALIR#" + mensajeFinalCLiente
                self.enviarMensaje(mensajeSalirPartida2)
                mensajeDespedida = self.recibirMensaje()
                print(mensajeDespedida)
                senyal = True # SALE DEL BUCLE


nombre, ip, port = conseguir_argumentos()
comprobar_argumentos(nombre, ip, port)
cliente = TCPclienteEjemplo(nombre, ip, port)
cliente.conexion()
cliente.comunication()
cliente.cerrarServidor()