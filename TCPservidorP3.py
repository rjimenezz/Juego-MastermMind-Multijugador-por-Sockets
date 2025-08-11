from socketHiloP3 import *
from argumentosServidorP3 import *

class TCPservidorEjemplo():
    def __init__(self, nombreServidor, serverPort):
        self.nombreServidor = nombreServidor
        self.serverPort = serverPort
        self.servidorSocket = None

    def crearServidor(self):
        self.servidorSocket = socket(AF_INET, SOCK_STREAM)
        self.servidorSocket.bind((self.nombreServidor, int(self.serverPort)))
        self.servidorSocket.listen(1)
        print("El servidor esta listo para ser usado")

    def comunicacion(self):
        while True: # Dejamos siempre el servidor abierto para que puedan jugar infinitos clientes
            clientSocket, direccion = self.servidorSocket.accept()
            threadsocket = socketHilo(clientSocket, direccion)
            threadsocket.start()

    def getServerSocket(self):
        return self.servidorSocket

    def disconnect(self):
        self.servidorSocket.close()
        self.servidorSocket = None

ip, port = conseguir_argumentos()
comprobar_argumentos(ip, port)
servidor = TCPservidorEjemplo(ip, port)
servidor.crearServidor()
servidor.comunicacion()
