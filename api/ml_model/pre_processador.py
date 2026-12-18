import pandas as pd


class PreProcessador:

    # Codificação ordinal de cada atributo. Deve ser IDÊNTICA à usada no notebook de treino.
    MAPAS = {
        'buying': {'low': 0, 'med': 1, 'high': 2, 'vhigh': 3},
        'maint': {'low': 0, 'med': 1, 'high': 2, 'vhigh': 3},
        'doors': {'2': 2, '3': 3, '4': 4, '5more': 5},
        'persons': {'2': 2, '4': 4, 'more': 5},
        'lug_boot': {'small': 0, 'med': 1, 'big': 2},
        'safety': {'low': 0, 'med': 1, 'high': 2},
    }
    ATRIBUTOS = list(MAPAS.keys())

    def codificar(self, dados):
        """ Converte os atributos de texto em números usando a codificação ordinal. """
        dados_cod = dados.copy()
        for coluna, mapa in self.MAPAS.items():
            dados_cod[coluna] = dados[coluna].map(mapa)
        return dados_cod

    def preparar_entrada(self, carro: dict):
        """ Transforma os dados de um carro em uma entrada numérica para o modelo. """
        dados = pd.DataFrame([carro], columns=self.ATRIBUTOS)
        return self.codificar(dados).values
