# MVP - Sistemas Inteligentes: Avaliação de Carros (versão com classes)
# Mesma rotina do notebook MVP_Car_Evaluation.ipynb, organizada em classes no padrão da Aula 3.
# Execução (dentro da pasta notebook): pipenv run python mvp_car_evaluation_poo.py

import warnings
warnings.filterwarnings("ignore")

import pickle
import sklearn
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.model_selection import StratifiedKFold
from sklearn.model_selection import cross_val_score
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import accuracy_score
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC

# Configura o pandas para exibir as tabelas completas no terminal
pd.set_option('display.width', 200)
pd.set_option('display.max_columns', None)
pd.set_option('display.max_colwidth', 100)


# Em programas maiores, teríamos um arquivo .py para cada classe e
# importaríamos as classes para executar o programa:
# from carregador import Carregador


class Carregador:

    def carregar_dados(self, url: str):
        """ Carrega o dataset a partir de uma URL e retorna um DataFrame. """
        return pd.read_csv(url, delimiter=',')


class PreProcessador:

    # Codificação ordinal de cada atributo, respeitando a ordem natural dos valores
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

    def pre_processar(self, dataset, percentual_teste, seed=7):
        """ Codifica os atributos e separa os dados em treino e teste. """
        dataset_cod = self.codificar(dataset)
        return self.__preparar_holdout(dataset_cod, percentual_teste, seed)

    def __preparar_holdout(self, dataset, percentual_teste, seed):
        """ Divide os dados em treino e teste com holdout estratificado (classe na última coluna). """
        dados = dataset.values
        X = dados[:, 0:-1].astype(int)
        y = dados[:, -1]
        return train_test_split(X, y, test_size=percentual_teste, shuffle=True,
                                random_state=seed, stratify=y)


class Modelo:

    def __init__(self, seed=7, num_particoes=10):
        self.seed = seed
        self.scoring = 'accuracy'
        self.kfold = StratifiedKFold(n_splits=num_particoes, shuffle=True, random_state=seed)

    def comparar_pipelines(self, X_train, y_train):
        """ Avalia os 4 algoritmos com os dados originais, padronizados e normalizados. """
        np.random.seed(self.seed)
        algoritmos = self.__algoritmos()
        transformacoes = {'orig': None, 'padr': StandardScaler(), 'norm': MinMaxScaler()}

        linhas = []
        for nome_transf, transformacao in transformacoes.items():
            for nome_alg, algoritmo in algoritmos.items():
                passos = [(nome_alg, algoritmo)]
                if transformacao is not None:
                    passos.insert(0, ('Transformacao', transformacao))
                cv_results = cross_val_score(Pipeline(passos), X_train, y_train,
                                             cv=self.kfold, scoring=self.scoring)
                linhas.append({'algoritmo': nome_alg, 'visão': nome_transf, 'acurácia média': cv_results.mean()})

        tabela = pd.DataFrame(linhas).pivot(index='algoritmo', columns='visão', values='acurácia média')
        return tabela[['orig', 'padr', 'norm']].round(3)

    def otimizar(self, X_train, y_train):
        """ Busca os melhores hiperparâmetros do KNN, da Árvore e do SVM com GridSearchCV. """
        np.random.seed(self.seed)
        algoritmos = self.__algoritmos()
        param_grid_knn = {
            'KNN__n_neighbors': [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21],
            'KNN__metric': ['euclidean', 'manhattan', 'minkowski'],
        }
        param_grid_cart = {
            'CART__criterion': ['gini', 'entropy'],
            'CART__max_depth': [None, 5, 10, 15],
            'CART__min_samples_leaf': [1, 2, 5],
        }
        param_grid_svm = {
            'SVM__C': [0.1, 1, 10, 100],
            'SVM__gamma': ['scale', 0.01, 0.1, 1],
        }
        otimizacoes = [
            ('KNN-orig', Pipeline([('KNN', algoritmos['KNN'])]), param_grid_knn),
            ('KNN-padr', Pipeline([('StandardScaler', StandardScaler()), ('KNN', algoritmos['KNN'])]), param_grid_knn),
            ('KNN-norm', Pipeline([('MinMaxScaler', MinMaxScaler()), ('KNN', algoritmos['KNN'])]), param_grid_knn),
            ('CART-orig', Pipeline([('CART', algoritmos['CART'])]), param_grid_cart),
            ('SVM-padr', Pipeline([('StandardScaler', StandardScaler()), ('SVM', algoritmos['SVM'])]), param_grid_svm),
            ('SVM-norm', Pipeline([('MinMaxScaler', MinMaxScaler()), ('SVM', algoritmos['SVM'])]), param_grid_svm),
        ]

        melhores = []
        for nome, pipeline, param_grid in otimizacoes:
            grid = GridSearchCV(estimator=pipeline, param_grid=param_grid, scoring=self.scoring, cv=self.kfold)
            grid.fit(X_train, y_train)
            melhores.append({'pipeline': nome, 'melhor acurácia': round(grid.best_score_, 3),
                             'melhores hiperparâmetros': grid.best_params_})
        return pd.DataFrame(melhores)

    def treinar_svm(self, X, y, C=100, gamma='scale'):
        """ Cria e treina o pipeline final: padronização + SVM. """
        modelo = Pipeline([('StandardScaler', StandardScaler()), ('SVM', SVC(C=C, gamma=gamma))])
        modelo.fit(X, y)
        return modelo

    def salvar(self, modelo, caminho):
        """ Exporta o modelo treinado para um arquivo .pkl. """
        with open(caminho, 'wb') as arquivo:
            pickle.dump(modelo, arquivo)

    def carregar(self, caminho):
        """ Carrega um modelo exportado em .pkl. """
        with open(caminho, 'rb') as arquivo:
            return pickle.load(arquivo)

    def __algoritmos(self):
        """ Retorna os 4 algoritmos usados no trabalho com as configurações padrão. """
        return {
            'KNN': KNeighborsClassifier(),
            'CART': DecisionTreeClassifier(),
            'NB': GaussianNB(),
            'SVM': SVC(),
        }


class Avaliador:

    CLASSES = ['unacc', 'acc', 'good', 'vgood']

    def avaliar_acuracia(self, modelo, X_test, y_test):
        """ Faz a predição do conjunto de teste e retorna a acurácia. """
        predicoes = modelo.predict(X_test)
        return accuracy_score(y_test, predicoes)

    def metricas_por_classe(self, modelo, X_test, y_test):
        """ Retorna uma tabela com precisão, revocação e F1 de cada classe. """
        predicoes = modelo.predict(X_test)
        relatorio = classification_report(y_test, predicoes, labels=self.CLASSES, output_dict=True)
        return pd.DataFrame(relatorio).transpose().round(3)

    def matriz_confusao(self, modelo, X_test, y_test):
        """ Retorna a matriz de confusão como tabela (linhas = classe real, colunas = prevista). """
        predicoes = modelo.predict(X_test)
        matriz = confusion_matrix(y_test, predicoes, labels=self.CLASSES)
        return pd.DataFrame(matriz, index=self.CLASSES, columns=self.CLASSES)


# Instanciação das classes
carregador = Carregador()
pre_processador = PreProcessador()
modelo = Modelo()
avaliador = Avaliador()

# Parâmetros
url_dados = "https://raw.githubusercontent.com/avpbe/MVP_System_Quality/main/data/car_evaluation.csv"
percentual_teste = 0.20
nome_modelo = 'car_evaluation_model.pkl'
nome_golden = 'car_evaluation_golden.csv'

# Carga
dataset = carregador.carregar_dados(url_dados)
print("Dimensões do dataset:", dataset.shape)

# Pré-processamento (codificação ordinal + holdout)
X_train, X_test, y_train, y_test = pre_processador.pre_processar(dataset, percentual_teste)
print("Treino:", X_train.shape, "| Teste:", X_test.shape)

# Comparação dos 12 pipelines (4 algoritmos x 3 visões dos dados)
print("\nComparação dos pipelines (acurácia média na validação cruzada):")
print(modelo.comparar_pipelines(X_train, y_train))

# Otimização dos hiperparâmetros
print("\nOtimização dos hiperparâmetros:")
print(modelo.otimizar(X_train, y_train))

# Avaliação do modelo escolhido com o conjunto de teste
modelo_svm = modelo.treinar_svm(X_train, y_train)
print("\nAcurácia no conjunto de teste: %.3f" % avaliador.avaliar_acuracia(modelo_svm, X_test, y_test))
print("\nMétricas por classe:")
print(avaliador.metricas_por_classe(modelo_svm, X_test, y_test))
print("\nMatriz de confusão (linhas = real, colunas = prevista):")
print(avaliador.matriz_confusao(modelo_svm, X_test, y_test))

# Treinamento com todo o dataset e exportação
dataset_cod = pre_processador.codificar(dataset)
X = dataset_cod[PreProcessador.ATRIBUTOS].values
y = dataset_cod['class'].values
modelo_final = modelo.treinar_svm(X, y)
modelo.salvar(modelo_final, nome_modelo)

golden = pd.DataFrame(X_test, columns=PreProcessador.ATRIBUTOS)
golden['class'] = y_test
golden.to_csv(nome_golden, index=False)
print("\nArquivos gerados:", nome_modelo, "e", nome_golden)
print("Versão do Scikit-Learn:", sklearn.__version__)

# Simulação: novos carros (não sabemos a classe!)
novos_carros = pd.DataFrame({
    'buying':   ['low',  'vhigh', 'med'],
    'maint':    ['low',  'vhigh', 'low'],
    'doors':    ['4',    '2',     '4'],
    'persons':  ['more', '2',     '4'],
    'lug_boot': ['big',  'small', 'med'],
    'safety':   ['high', 'low',   'med'],
})
modelo_carregado = modelo.carregar(nome_modelo)
entrada = pre_processador.codificar(novos_carros)
novos_carros['avaliação prevista'] = modelo_carregado.predict(entrada.values)
print("\nSimulação com novos carros:")
print(novos_carros)
