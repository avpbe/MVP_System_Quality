# MVP - Sistemas Inteligentes: Avaliação de Carros
# Rotina completa do notebook MVP_Car_Evaluation.ipynb em formato de script.
# As explicações de cada etapa estão nas células de texto do notebook.

# ======================================================================
# 2. Imports
# ======================================================================

# configuração para não exibir os warnings
import warnings
warnings.filterwarnings("ignore")

# Imports necessários
import pickle
import sklearn
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.model_selection import StratifiedKFold
from sklearn.model_selection import cross_val_score
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import accuracy_score
from sklearn.metrics import classification_report
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC

# Configura o pandas para exibir as tabelas completas no terminal
pd.set_option('display.width', 200)
pd.set_option('display.max_columns', None)
pd.set_option('display.max_colwidth', 100)

# ======================================================================
# 3. Carga do dataset
# ======================================================================

# Informa a URL de importação do dataset
url = "https://raw.githubusercontent.com/avpbe/MVP_System_Quality/main/data/car_evaluation.csv"

# Lê o arquivo
dataset = pd.read_csv(url, delimiter=',')

# Mostra as primeiras linhas do dataset
print(dataset.head())

# ======================================================================
# 4. Análise exploratória
# ======================================================================

# Dimensões do dataset (linhas, colunas) e linhas duplicadas
print("Dimensões:", dataset.shape)
print("Linhas duplicadas:", dataset.duplicated().sum())

# Resumo de cada coluna: tipo, quantidade de valores diferentes e valores faltantes
resumo = pd.DataFrame({
    'tipo': dataset.dtypes.astype(str),
    'valores únicos': dataset.nunique(),
    'valores faltantes': dataset.isnull().sum()
})
print(resumo)

# Valores possíveis de cada coluna
valores = pd.DataFrame({'valores possíveis': [dataset[coluna].unique().tolist() for coluna in dataset.columns]},
                       index=dataset.columns)
print(valores)

# Quantidade e percentual de carros por classe
contagem = dataset['class'].value_counts()
percentual = dataset['class'].value_counts(normalize=True) * 100
tabela_classes = pd.DataFrame({'quantidade': contagem, 'percentual (%)': percentual.round(1)})
print(tabela_classes)

# Gráfico de barras da distribuição das classes
contagem.plot(kind='bar', title='Distribuição das classes', figsize=(8, 4))
plt.xlabel('Classe')
plt.ylabel('Quantidade')
plt.show()

# ======================================================================
# 5. Pré-processamento: codificação ordinal
# ======================================================================

# Mapeamento de cada valor de texto para um número, respeitando a ordem natural
mapa_preco = {'low': 0, 'med': 1, 'high': 2, 'vhigh': 3}
mapa_portas = {'2': 2, '3': 3, '4': 4, '5more': 5}
mapa_pessoas = {'2': 2, '4': 4, 'more': 5}
mapa_porta_malas = {'small': 0, 'med': 1, 'big': 2}
mapa_seguranca = {'low': 0, 'med': 1, 'high': 2}

# Cria uma cópia para não alterar o dataset original
dataset_cod = dataset.copy()
dataset_cod['buying'] = dataset['buying'].map(mapa_preco)
dataset_cod['maint'] = dataset['maint'].map(mapa_preco)
dataset_cod['doors'] = dataset['doors'].map(mapa_portas)
dataset_cod['persons'] = dataset['persons'].map(mapa_pessoas)
dataset_cod['lug_boot'] = dataset['lug_boot'].map(mapa_porta_malas)
dataset_cod['safety'] = dataset['safety'].map(mapa_seguranca)

# Confere se algum valor ficou sem conversão (apareceria como vazio)
print("Valores não convertidos:", dataset_cod.isnull().sum().sum())

print(dataset_cod.head())

# ======================================================================
# 6. Separação em conjunto de treino e conjunto de teste com holdout
# ======================================================================

test_size = 0.20 # tamanho do conjunto de teste
seed = 7 # semente aleatória

# Separação em conjuntos de treino e teste
array = dataset_cod.values
X = array[:,0:6].astype(int) # atributos (6 primeiras colunas)
y = array[:,6] # classe (última coluna)
X_train, X_test, y_train, y_test = train_test_split(X, y,
    test_size=test_size, shuffle=True, random_state=seed, stratify=y) # holdout com estratificação

# Parâmetros e partições da validação cruzada
scoring = 'accuracy'
num_particoes = 10
kfold = StratifiedKFold(n_splits=num_particoes, shuffle=True, random_state=seed) # validação cruzada com estratificação

# Confere o tamanho e a proporção das classes em cada conjunto
print("Treino:", X_train.shape, "| Teste:", X_test.shape)
proporcao = pd.DataFrame({
    'treino (%)': pd.Series(y_train).value_counts(normalize=True) * 100,
    'teste (%)': pd.Series(y_test).value_counts(normalize=True) * 100
}).round(1)
print(proporcao)

# ======================================================================
# 7.1 Criação e avaliação de modelos: linha base
# ======================================================================

np.random.seed(7) # definindo uma semente global

# Lista que armazenará os modelos
models = []

# Criando os modelos e adicionando-os na lista de modelos
models.append(('KNN', KNeighborsClassifier()))
models.append(('CART', DecisionTreeClassifier()))
models.append(('NB', GaussianNB()))
models.append(('SVM', SVC()))

# Listas para armazenar os resultados
results = []
names = []

# Avaliação dos modelos
for name, model in models:
    cv_results = cross_val_score(model, X_train, y_train, cv=kfold, scoring=scoring)
    results.append(cv_results)
    names.append(name)

# Tabela com a média e o desvio padrão da acurácia de cada modelo
tabela_base = pd.DataFrame({
    'modelo': names,
    'acurácia média': [r.mean() for r in results],
    'desvio padrão': [r.std() for r in results]
}).round(3)
print(tabela_base)

# Boxplot de comparação dos modelos
fig = plt.figure(figsize=(15,10))
fig.suptitle('Comparação dos Modelos - Linha base')
ax = fig.add_subplot(111)
plt.boxplot(results)
ax.set_xticklabels(names)
plt.show()

# ======================================================================
# 7.2 Criação e avaliação de modelos: dados padronizados e normalizados
# ======================================================================

np.random.seed(7) # definindo uma semente global para este bloco

# Listas para armazenar os pipelines e os resultados para todas as visões do dataset
pipelines = []
results = []
names = []

# Algoritmos que serão utilizados
knn = ('KNN', KNeighborsClassifier())
cart = ('CART', DecisionTreeClassifier())
naive_bayes = ('NB', GaussianNB())
svm = ('SVM', SVC())

# Transformações que serão utilizadas
standard_scaler = ('StandardScaler', StandardScaler())
min_max_scaler = ('MinMaxScaler', MinMaxScaler())

# Dataset original
pipelines.append(('KNN-orig', Pipeline([knn])))
pipelines.append(('CART-orig', Pipeline([cart])))
pipelines.append(('NB-orig', Pipeline([naive_bayes])))
pipelines.append(('SVM-orig', Pipeline([svm])))

# Dataset padronizado
pipelines.append(('KNN-padr', Pipeline([standard_scaler, knn])))
pipelines.append(('CART-padr', Pipeline([standard_scaler, cart])))
pipelines.append(('NB-padr', Pipeline([standard_scaler, naive_bayes])))
pipelines.append(('SVM-padr', Pipeline([standard_scaler, svm])))

# Dataset normalizado
pipelines.append(('KNN-norm', Pipeline([min_max_scaler, knn])))
pipelines.append(('CART-norm', Pipeline([min_max_scaler, cart])))
pipelines.append(('NB-norm', Pipeline([min_max_scaler, naive_bayes])))
pipelines.append(('SVM-norm', Pipeline([min_max_scaler, svm])))

# Executando os pipelines
for name, model in pipelines:
    cv_results = cross_val_score(model, X_train, y_train, cv=kfold, scoring=scoring)
    results.append(cv_results)
    names.append(name)

# Tabela comparativa: uma linha por algoritmo e uma coluna por visão dos dados
tabela_pipelines = pd.DataFrame({
    'algoritmo': [name.split('-')[0] for name in names],
    'visão': [name.split('-')[1] for name in names],
    'acurácia média': [r.mean() for r in results]
})
tabela_pipelines = tabela_pipelines.pivot(index='algoritmo', columns='visão', values='acurácia média')
tabela_pipelines = tabela_pipelines[['orig', 'padr', 'norm']].round(3)
print(tabela_pipelines)

# Boxplot de comparação dos modelos
fig = plt.figure(figsize=(25,6))
fig.suptitle('Comparação dos Modelos - Dataset original, padronizado e normalizado')
ax = fig.add_subplot(111)
plt.boxplot(results)
ax.set_xticklabels(names, rotation=90)
plt.show()

# ======================================================================
# 7.3 Otimização dos hiperparâmetros
# ======================================================================

np.random.seed(7) # definindo uma semente global para este bloco

# Hiperparâmetros que serão testados para cada algoritmo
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

# Lista com o nome, o pipeline e os hiperparâmetros de cada otimização
otimizacoes = []
otimizacoes.append(('KNN-orig', Pipeline([knn]), param_grid_knn))
otimizacoes.append(('KNN-padr', Pipeline([standard_scaler, knn]), param_grid_knn))
otimizacoes.append(('KNN-norm', Pipeline([min_max_scaler, knn]), param_grid_knn))
otimizacoes.append(('CART-orig', Pipeline([cart]), param_grid_cart))
otimizacoes.append(('SVM-padr', Pipeline([standard_scaler, svm]), param_grid_svm))
otimizacoes.append(('SVM-norm', Pipeline([min_max_scaler, svm]), param_grid_svm))

# Prepara e executa o GridSearchCV para cada pipeline, guardando o melhor resultado
melhores = []
for name, model, param_grid in otimizacoes:
    grid = GridSearchCV(estimator=model, param_grid=param_grid, scoring=scoring, cv=kfold)
    grid.fit(X_train, y_train)
    melhores.append({'pipeline': name, 'melhor acurácia': round(grid.best_score_, 3),
                     'melhores hiperparâmetros': grid.best_params_})

# Tabela com o melhor resultado de cada pipeline
tabela_otimizacao = pd.DataFrame(melhores)
print(tabela_otimizacao)

# ======================================================================
# 8.1 Avaliação do modelo com o conjunto de teste
# ======================================================================

# Preparação do modelo escolhido: SVM com dados padronizados e os melhores hiperparâmetros
modelo = Pipeline([('StandardScaler', StandardScaler()), ('SVM', SVC(C=100, gamma='scale'))])
modelo.fit(X_train, y_train)

# Estimativa da acurácia no conjunto de teste
predictions = modelo.predict(X_test)
print("Acurácia no conjunto de teste: %.3f" % accuracy_score(y_test, predictions))

# Ordem das classes, da pior para a melhor avaliação
classes = ['unacc', 'acc', 'good', 'vgood']

# Métricas por classe
relatorio = classification_report(y_test, predictions, labels=classes, output_dict=True)
tabela_metricas = pd.DataFrame(relatorio).transpose().round(3)
print(tabela_metricas)

# Matriz de confusão
ConfusionMatrixDisplay.from_predictions(y_test, predictions, labels=classes)
plt.title('Matriz de confusão - conjunto de teste')
plt.show()

# ======================================================================
# 8.2 Treinamento com todo o dataset
# ======================================================================

# Treinamento do pipeline com TODO o dataset
modelo.fit(X, y)

# ======================================================================
# 8.3 Exportação do modelo
# ======================================================================

# Exporta o pipeline treinado
nome_modelo = 'car_evaluation_model.pkl'
with open(nome_modelo, 'wb') as arquivo:
    pickle.dump(modelo, arquivo)

# Exporta o conjunto de teste para o teste automatizado da aplicação
atributos = ['buying', 'maint', 'doors', 'persons', 'lug_boot', 'safety']
golden = pd.DataFrame(X_test, columns=atributos)
golden['class'] = y_test
nome_golden = 'car_evaluation_golden.csv'
golden.to_csv(nome_golden, index=False)

print("Arquivos gerados:", nome_modelo, "e", nome_golden)
print("Versão do Scikit-Learn:", sklearn.__version__)

# ======================================================================
# 9. Simulando a aplicação do modelo em dados não vistos
# ======================================================================

# Novos carros - não sabemos a classe!
data = {'buying':   ['low',  'vhigh', 'med'],
        'maint':    ['low',  'vhigh', 'low'],
        'doors':    ['4',    '2',     '4'],
        'persons':  ['more', '2',     '4'],
        'lug_boot': ['big',  'small', 'med'],
        'safety':   ['high', 'low',   'med'],
        }
entrada = pd.DataFrame(data, columns=atributos)

# Aplica a mesma codificação ordinal usada no treino
entrada['buying'] = entrada['buying'].map(mapa_preco)
entrada['maint'] = entrada['maint'].map(mapa_preco)
entrada['doors'] = entrada['doors'].map(mapa_portas)
entrada['persons'] = entrada['persons'].map(mapa_pessoas)
entrada['lug_boot'] = entrada['lug_boot'].map(mapa_porta_malas)
entrada['safety'] = entrada['safety'].map(mapa_seguranca)

# Carrega o modelo exportado, como a aplicação fará
with open(nome_modelo, 'rb') as arquivo:
    modelo_carregado = pickle.load(arquivo)

# Predição das classes dos novos carros
saidas = modelo_carregado.predict(entrada.values)
# Tabela com os novos carros e a avaliação prevista pelo modelo
resultado = pd.DataFrame(data)
resultado['avaliação prevista'] = saidas
print(resultado)
