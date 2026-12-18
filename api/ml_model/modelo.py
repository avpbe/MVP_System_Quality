import pickle


class Modelo:

    def carregar(self, caminho):
        """ Carrega um modelo exportado em .pkl. """
        with open(caminho, 'rb') as arquivo:
            return pickle.load(arquivo)

    def prever(self, modelo, entrada):
        """ Retorna a classe prevista pelo modelo para cada linha da entrada. """
        return modelo.predict(entrada)
