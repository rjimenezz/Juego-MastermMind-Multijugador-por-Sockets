import threading
from MasterMindP3 import *
from newSocket import *
from listaEnlazada import *
import pickle # Libreria para enviar un diccionario al cliente

diccionarioMenu = {} # Contiene el Menu de partidas
diccionarioMMG = {} # Contiene instancias de MasterMindGame segun la idJuego
idJuego = 0
listaCliente = listaEnlazada() # Almacenamos IP, puerto y el id de la partida


class socketHilo(threading.Thread):
    def __init__(self, clientSocket, direccion):
        threading.Thread.__init__(self)
        self.socket = newSocket(clientSocket)
        self.direccion = direccion
        self.juego = None # Instanciamos MasterMindGame mas tarde
        self.nombre = None
        self.idJuegoPropio = 0

    def setInformacion(self, listaInfo, infoIp, infoPort): # Añadimos info a la listaEnlazada
        listaInfo.append(infoIp)
        listaInfo.append(infoPort)
        listaInfo.append(self.idJuegoPropio)
        listaCliente.aniadir_frente(listaInfo)

    def run(self):
        listaInfo = []
        infoIp = None
        infoPort = None
        mensaje = ""
        n = 0
        primerCambio = None
        segundoCambio = None
        nombres = []
        resultados = []

        while not mensaje == "FIN":
            mensaje = self.socket.recv(1024).decode()
            codigo = mensaje.split("#") # Deteccion de etiquetas
            global idJuego
            if codigo[0] == "INFO": # Guardamos info
                infoIp = codigo[1]
                infoPort = codigo[2]
                self.nombre = codigo[3]
                mensaje1 = "TIPO: Saludo#" + "Bienvenido, " + self.nombre
                self.socket.send(mensaje1.encode())

            elif codigo[0] == "HELLO": # Menu para decidir que hacer
                mensaje2 = "     Escriba C si quiere crear una partida nueva \n" \
                           "     Escriba U para unirse a una partida ya creada \n" \
                           "     Escriba S para salir del menú y cerrar el juego"
                self.socket.send(mensaje2.encode())

            elif codigo[0] == "CREAR":
                idJuego = 1
                i = 0
                diccionarioOrdenado = dict(sorted(diccionarioMenu.items(), key=lambda x: x[1])) # Ordenamos diccionario
                # con el metodo sorted() y en funcion de la idJuego
                for key, value in diccionarioOrdenado.items(): # Al crear una partida busca la idJuego
                    # mas pequeña no ocupada
                    i = i + 1
                    if i == value:
                        idJuego = i + 1
                diccionarioMenu[f"Partida de {self.nombre}"] = idJuego # Añadimos en el diccionario la partida a crear
                self.juego = MasterMindGame()
                self.juego.listaSockets.append(self.socket) # Añadimos el primer socket
                diccionarioMMG[idJuego] = self.juego # Instancia de MasterMindGame respecto de la idJuego
                self.idJuegoPropio = idJuego
                self.setInformacion(listaInfo, infoIp, infoPort) # Guardamos info en la listaEnlazada

            elif codigo[0] == "UNION":
                diccionarioOrdenado = dict(sorted(diccionarioMenu.items(), key=lambda x: x[1]))
                if len(diccionarioMenu) == 0:  # Si no hay partidas se creara una
                    mensajeDeError = "CREAR#Se creará una nueva partida ya que no hay ninguna partida activa"
                    self.socket.send(mensajeDeError.encode())  # Se lo enviamos al cliente para que sepa que va a
                    # crear una partida y no a unirse a una
                    # Lo que va a ocurrir despues: el cliente enviara al servidor #CREAR y el servidor, al estar en un
                    # bucle, se pondra en modo "Crear partida" es decir al codigo de arriba
                else:
                    mensajeDePrueba = "UNIRSE#A continuación la lista de partidas"
                    self.socket.send(mensajeDePrueba.encode())  # Enviamos al cliente que va a unirse a una partida
                    diccionario_serializado = pickle.dumps(diccionarioOrdenado) # Serializamos el diccionario para enviarlo al cliente
                    self.socket.send(diccionario_serializado)  # Le enviamos el diccionario de partidas activas

            elif codigo[0] == "SALIR":  # Opcion para salir del juego
                mensajeExit = "Saliendo del juego..."
                print("*", self.nombre, " ha abandonado del juego.")  # imprimira en el servidor, para tenerlo en cuenta
                self.socket.send(mensajeExit.encode())  # Le informamos al cliente que se esta yendo del juego
                mensaje = "FIN" # Cerrar el bucle y finaliza ejecucion del socket

            elif codigo[0] == "IDPARTIDA":
                self.idJuegoPropio = int(codigo[1])
                self.setInformacion(listaInfo, infoIp, infoPort)  # Guardamos info del segundo jugador en la listaEnlazada
                for key, value in diccionarioMMG.items():
                    if listaCliente.primero().data[2] == key: # Compara el idJuego del ultimo jugador que ha almacenado
                        # la info en la listaEnlazada con las idJuego del diccionario
                        self.juego = value
                        self.juego.listaSockets.append(self.socket) # Añadimos el segundo socket
                        # a la partida con la misma idjuego elegida por el segundo cliente
                mensajeStopEsperar = "Creador de partida deje de esperar"
                self.juego.listaSockets[0].send(mensajeStopEsperar.encode())

            elif codigo[0] == "TURNOS": # Se pregunta a J1
                if f"Partida de {self.nombre}" in diccionarioMenu: # Elimina del diccionarioMenu las partidas empezadas
                    diccionarioMenu.pop(f"Partida de {self.nombre}")
                mensaje = "TIPO: Inicialización#El otro jugador ha elegido el numero maximo de turnos y es: " + codigo[1]
                self.juego.maxTurns = int(codigo[1])
                self.juego.listaSockets[1].send(mensaje.encode())

            elif codigo[0] == "COMBINACION":
                self.juego.setSecretCode(codigo[1]) # Metodo de MasterMind que genera el secretCode
                mensaje = "TIPO: Configuracion de la palabra secreta#" + str(self.juego.secretCode)
                self.juego.listaSockets[0].send(mensaje.encode())

            elif codigo[0] == "JUGAR":
                mensaje = self.juego.newTurn(codigo[1]) # newTurn devuelve cadena de caracteres según lo que suceda

                if mensaje.split("#")[0] == "TIPO: Ganador":
                    turnosGano= int(mensaje.split("#")[1].split(": ")[1])
                    self.juego.diccionarioResultados[self.nombre] = turnosGano

                if mensaje.split("#")[0] == "TIPO: Fin de la partida":
                    self.juego.diccionarioResultados[self.nombre] = self.juego.maxTurns + 1

                self.socket.send(mensaje.encode())

            elif codigo[0] == "NEWGAME": # Se intercambia el rol, el que espera ahora juega y el que jugaba ahora espera
                mensaje = "Juega ahora con el numero de turnos establecido por el primer jugador: " + str(self.juego.maxTurns)
                mensajeJugador1= "NEWGAME#Ahora va a jugar el jugador2"
                primerCambio = self.juego.listaSockets[0]
                segundoCambio = self.juego.listaSockets[1]
                self.juego.listaSockets[0] = segundoCambio
                self.juego.listaSockets[1] = primerCambio
                self.juego.listaSockets[0].send(mensaje.encode())
                self.juego.listaSockets[1].send(mensajeJugador1.encode())

            elif codigo[0] == "ENDVIEW": # Dejan de jugar ambos jugadores
                mensaje = codigo[1]
                self.juego.listaSockets[1].send(mensaje.encode())

            elif codigo[0] == "OVER": # Se muestran resultados finales a ambos jugadores
                for key, value in self.juego.diccionarioResultados.items(): # Almacena los nombres y los turnos en los que han terminado de jugar
                    nombres.append(key)
                    resultados.append(value)

                # Comparamos resultados
                if resultados[0] > self.juego.maxTurns and resultados[1] > self.juego.maxTurns:
                    mensajeResultado = "No gano ningun jugador debido a que ninguno acerto la combinacion secreta en el numero maximo de turnos"
                    self.socket.send(mensajeResultado.encode())
                else:
                    if resultados[0] < resultados[1]:
                        mensajeResultado = "Gano " + nombres[0] + " con " + str(resultados[0]) + " turno/s jugado/s"
                        self.socket.send(mensajeResultado.encode())

                    if resultados[0] > resultados[1]:
                        mensajeResultado = "Gano " + nombres[1] + " con " + str(resultados[1]) + " turno/s jugado/s"
                        self.socket.send(mensajeResultado.encode())

                    if resultados[0] == resultados[1]:
                        mensajeResultado = "Empataron " + nombres[0] + " y " + nombres[1] + " con " + str(resultados[0]) + " jugado/s"
                        self.socket.send(mensajeResultado.encode())

                # Variables que se resetean para volver a jugar
                self.juego = None
                nombres = []
                resultados = []
                mensajeSocket = "El juego ya ha acabado... Quiere seguir jugando? Para Sí (S), para NO (N): "
                self.socket.send(mensajeSocket.encode())