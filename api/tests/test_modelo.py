import pandas as pd
from ml_model import PreProcessador, Modelo, Avaliador

# Requisitos de desempenho que o modelo precisa atender para ser colocado em uso
ACURACIA_MINIMA = 0.95
F1_MINIMO_POR_CLASSE = 0.90

CAMINHO_MODELO = 'ml_model/car_evaluation_model.pkl'
CAMINHO_GOLDEN = 'tests/car_evaluation_golden.csv'
CLASSES = ['unacc', 'acc', 'good', 'vgood']

# Instanciação das classes e carga do modelo e dos dados de teste
pre_processador = PreProcessador()
modelo = Modelo()
avaliador = Avaliador()

modelo_ml = modelo.carregar(CAMINHO_MODELO)
golden = pd.read_csv(CAMINHO_GOLDEN)
X_golden = golden[PreProcessador.ATRIBUTOS].values
y_golden = golden['class'].values


def test_acuracia_minima():
    """ O modelo deve atingir a acurácia mínima no conjunto de teste. """
    acuracia = avaliador.avaliar_acuracia(modelo_ml, X_golden, y_golden)
    assert acuracia >= ACURACIA_MINIMA


def test_f1_minimo_por_classe():
    """ Cada classe deve atingir o F1 mínimo, inclusive as classes raras (good e vgood). """
    f1_por_classe = avaliador.avaliar_f1_por_classe(modelo_ml, X_golden, y_golden, CLASSES)
    for classe, f1 in f1_por_classe.items():
        assert f1 >= F1_MINIMO_POR_CLASSE, f"F1 da classe {classe} abaixo do mínimo: {f1:.3f}"


def test_codificacao_carro_muito_bom():
    """ Um carro barato, espaçoso e seguro, com avaliação conhecida no dataset, deve ser 'vgood'. """
    carro = {'buying': 'low', 'maint': 'low', 'doors': '5more',
             'persons': 'more', 'lug_boot': 'big', 'safety': 'high'}
    entrada = pre_processador.preparar_entrada(carro)
    assert modelo.prever(modelo_ml, entrada)[0] == 'vgood'


def test_codificacao_carro_inaceitavel():
    """ Um carro muito caro, com 2 lugares e pouco seguro deve ser 'unacc'. """
    carro = {'buying': 'vhigh', 'maint': 'vhigh', 'doors': '2',
             'persons': '2', 'lug_boot': 'small', 'safety': 'low'}
    entrada = pre_processador.preparar_entrada(carro)
    assert modelo.prever(modelo_ml, entrada)[0] == 'unacc'
