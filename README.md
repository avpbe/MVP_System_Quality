# MVP - Qualidade de Software, Segurança e Sistemas Inteligentes

Sistema de **avaliação de carros** com machine learning. Um modelo de classificação, treinado com o dataset [Car Evaluation (UCI)](https://archive.ics.uci.edu/dataset/19/car+evaluation), avalia se um carro é uma boa compra (`unacc`, `acc`, `good` ou `vgood`) a partir de preço, manutenção, portas, passageiros, porta-malas e segurança.

## Estrutura do repositório

```
MVP_System_Quality/
├── data/                       # Datasets usados no projeto
│   └── car_evaluation.csv
├── notebook/                   # Criação do modelo de machine learning
│   ├── MVP_Car_Evaluation.ipynb
│   ├── mvp_car_evaluation.py   # mesma rotina do notebook em formato de script
│   ├── mvp_car_evaluation_poo.py  # mesma rotina organizada em classes
│   ├── Pipfile
│   └── Pipfile.lock
├── docs/                       # Requisitos e material de referência
│   ├── MVP Requirements.md
│   └── referencias/
├── .gitignore
└── README.md
```

Nas próximas etapas serão adicionadas as pastas `api/` (back-end com o modelo embarcado e os testes PyTest) e `front/` (interface web). Cada componente tem o seu próprio ambiente, para poder ser executado de forma independente.

## Notebook de machine learning

### Executando no Google Colab

Clique no botão **Open in Colab** no topo do notebook e execute todas as células (*Ambiente de execução → Executar tudo*). O dataset é carregado por URL, então nenhuma configuração é necessária.

### Executando localmente

É necessário ter o Python 3.11 e o [pipenv](https://pipenv.pypa.io/) instalados.

```bash
# Navegue até a pasta do notebook
cd notebook

# Crie o ambiente e instale as bibliotecas do Pipfile
pipenv install

# Descubra o caminho do ambiente criado (usado para escolher o kernel)
pipenv --venv
```

No VS Code, abra o `MVP_Car_Evaluation.ipynb`, clique em **Select Kernel** e escolha o ambiente com o nome `notebook-...` criado pelo pipenv.

### Executando o script

O arquivo `mvp_car_evaluation.py` contém a mesma rotina do notebook, sem as células de texto. Os resultados são exibidos em tabelas no terminal e os gráficos abrem em janelas (feche cada janela para o script continuar).

```bash
cd notebook
pipenv run python mvp_car_evaluation.py
```

O arquivo `mvp_car_evaluation_poo.py` traz a mesma rotina organizada em classes (`Carregador`, `PreProcessador`, `Modelo` e `Avaliador`), seguindo o padrão de orientação a objetos visto na disciplina. Ele exibe os resultados apenas em tabelas, sem gráficos.

```bash
pipenv run python mvp_car_evaluation_poo.py
```

Ao final, o notebook e o script geram os arquivos `car_evaluation_model.pkl` (modelo treinado) e `car_evaluation_golden.csv` (conjunto de teste para o PyTest) na pasta em que foram executados.
