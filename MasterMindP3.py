import random
# esqueleto inicial
class MasterMindGame:
    # declaramos las variables que vamos a utilizar

    MMC = {}  # diccionario de colores válidos.
    mmTopPlayers = {}

    secretCode = []  # código secreto que tenemos que adivinar.

    validColors = "rgybkw"  # colores mastermind permitidos

    #maxTurns = 10 # máximo número de turnos para acertar la clave.
    currentTurn = 0  # turno actual.

    # construimos la función para iniciar la clase
    def __init__(self, maxTurns = 10):
        # iniciamos el diccionario de colores
        self.MMC["red"] = "🔴"
        self.MMC["green"] = "💚"
        self.MMC["yellow"] = "💛"
        self.MMC["blue"] = "🔵"
        self.MMC["black"] = "🖤"
        self.MMC["white"] = "🤍"

        self.listaSockets = [] # Se almacenan los sockets de los jugadores que juegan

        #self.readTopPlayers()
        self.maxTurns = maxTurns
        self.diccionarioResultados = {} # Almacena los nombres y turnos en los que terminan los jugadores

    def randomCode(self, n: int) ->list:  # genera un código aleatorio

        colorsList = list(self.validColors)

        passCode = random.choices(colorsList, k=n)
        return self.toMasterMindColorCombination(passCode)

    def MasterMindColor(self, color: str):  # convertir cadenas en colores
        rcolor = "Color no encontrado."
        if color == "r" or color == "R" or color == "🔴":
            rcolor = self.MMC["red"]

        elif color == "g" or color == "G" or color == "💚":
            rcolor = self.MMC["green"]

        elif color == "y" or color == "Y" or color == "💛":
            rcolor = self.MMC["yellow"]

        elif color == "b" or color == "B" or color == "🔵":
            rcolor = self.MMC["blue"]

        elif color == "k" or color == "K" or color == "🖤":
            rcolor = self.MMC["black"]

        elif color == "w" or color == "W" or color == "🤍":
            rcolor = self.MMC["white"]
        else:
            raise KeyError(rcolor)

        return rcolor

    def setSecretCode(self, combiCode): # Genera el secretCode
        if combiCode == "nocombiCode":
            self.secretCode = self.randomCode(4)
        else:
            try:
                self.secretCode = self.toMasterMindColorCombination(combiCode)
            except:
                self.secretCode = self.randomCode(4)

    def toMasterMindColorCombination(self, combi: list) -> list:  # Obtener una cadena de colores mastermind
        return list(map(lambda n: self.MasterMindColor(n), combi))

    def countExactMatches(self, mmCombi):

        compResult = list(map(lambda x, y: x == y, mmCombi, self.secretCode))

        return len(list(filter(lambda x: x is True, compResult)))

    def countPartialMatches(self, mmCombi: list) -> int:
        csMatches = 0

        tSecret = tuple(map(lambda x, y: (x, x == y), self.secretCode, mmCombi))

        lGuess = list(map(lambda x, y: (y, x == y), self.secretCode, mmCombi))

        def chkMatch(x) -> tuple:
            isChecked = False

            if lGuess.__contains__(x) and not x[1]: #Por eso necesitamos la tupla que tenga el color y que la posicion sea falsa
                index = lGuess.index(x) #Indica la posicion en la lista del posible semiacierto
                if tSecret[index][1] == False: # Si la posicion en la lista de la tupla no es un acierto, el semiacierto es true
                    lGuess[index] = (x[0], True)
                    isChecked = True

            return(x[0], isChecked)
        tsMatches = tuple(map(lambda x: chkMatch(x), tSecret)) #Meter la dupla como parametro de la funcion

        for x in tsMatches:
            if x[1] == True:
                csMatches += 1

        return csMatches

    # def readTopPlayers(self):
    #     f = open("topMMPlayers.txt", "r")
    #     mvps = f.read()
    #
    #     #print(mvps)
    #
    #     x = mvps.split("#")
    #
    #     #print(x)
    #     for player in x:
    #         y = player.split("-")
    #         #print(y)
    #         self.mmTopPlayers[y[0]] = y[1]

    # def writeTopPlayers(self):
    #     mvps = ""
    #     for name, score in self.mm.mmTopPlayers.items():
    #         mvps = mvps + name + "-" + str(score) + "#"
    #
    #     print(mvps)
    #     mvps = mvps[0:len(mvps) - 1]
    #     print(mvps)
    #
    #     f = open("topMMPlayers.txt", "w")
    #     f.write(mvps)
    #     f.close()

    def newTurn(self, guess: str):
        pGuess = []
        bGuessMatch = False
        #comprobamos si es una combinacion valida
        try:
            pGuess = self.toMasterMindColorCombination(guess)
        except:
            #print("Combinación incorrecta. Por favor, prueba de nuevo.")
            return "TIPO: Error#Combinación incorrecta. Tranquilo no avanzan los turnos, prueba de nuevo."

        #comprobamos si el número de colores de la combinación es el adecuado
        lSecretCode = len(self.secretCode)
        if len(pGuess) != lSecretCode:
            #msg = "Debes hacer una apuesta con {} colores. Por favor, prueba de nuevo."
            #print(msg.format(lSecretCode))
            return "TIPO: Error#Debes hacer una apuesta con "+str(lSecretCode)+" colores. Tranquilo no avanzan los turnos, prueba de nuevo."

        #comprobamos si hemos agotado los turnos o hemos acertado
        if self.currentTurn == self.maxTurns or bGuessMatch:
            #print("El juego ha terminado")
            self.currentTurn = 0 # Cuando vuelvan a jugar se resetea el turno actual
            return "TIPO: Fin de la partida#El juego ha terminado no has conseguido ganar en el número de turnos que se definió al inicio del juego."

        self.currentTurn += 1

        nMatches = self.countExactMatches(pGuess)
        sMatches = self.countPartialMatches(pGuess)
        respuesta = "TIPO: Turno#COMBINACION: "+str(pGuess)+"#ACIERTOS: " + str(nMatches)+"#SEMIACIERTOS: " + str(sMatches)+"#TURNO: "+str(self.currentTurn)
        #print('Aciertos:', nMatches)
        #print('Semiaciertos: ', sMatches)
        #print('Turno actual', self.currentTurn)
        if lSecretCode == nMatches:
            #msg = "¡Has ganado en el turno {}!"
            #print(msg.format(self.currentTurn))
            turnoGanador=self.currentTurn
            self.currentTurn=0
            return "TIPO: Ganador#¡FELICIDADES! Has ganado en el turno: "+str(turnoGanador)
            #self.currentTurn = self.maxTurns
            #self.writeTopPlayers()
        return respuesta #Adaptación para P2

