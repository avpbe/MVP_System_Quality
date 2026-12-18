# MVP - Qualidade de Software, Segurança e Sistemas Inteligentes

Sistema de **avaliação de carros** com machine learning. Um modelo de classificação, treinado com o dataset [Car Evaluation (UCI)](https://archive.ics.uci.edu/dataset/19/car+evaluation), avalia se um carro é uma boa compra (`unacc`, `acc`, `good` ou `vgood`) a partir de preço, manutenção, portas, passageiros, porta-malas e segurança.

## Estrutura do repositório

```
MVP_System_Quality/
├── data/                              # Datasets usados no projeto
│   └── car_evaluation.csv
├── notebook/                          # Criação do modelo de machine learning
│   ├── MVP_Car_Evaluation_POO.ipynb   # notebook principal (código organizado em classes)
│   ├── MVP_Car_Evaluation.ipynb       # versão complementar, no formato estruturado das aulas
│   ├── mvp_car_evaluation_poo.py      # rotina do notebook principal em formato de script
│   ├── mvp_car_evaluation.py          # rotina da versão estruturada em formato de script
│   ├── Pipfile
│   └── Pipfile.lock
├── docs/                              # Requisitos e material de referência
│   └── referencias/
├── .gitignore
└── README.md
```

Nas próximas etapas serão adicionadas as pastas `api/` (back-end com o modelo embarcado e os testes PyTest) e `front/` (interface web). Cada componente tem o seu próprio ambiente, para poder ser executado de forma independente.

## Notebook de machine learning

O notebook principal é o **[MVP_Car_Evaluation_POO.ipynb](notebook/MVP_Car_Evaluation_POO.ipynb)**. Ele descreve todo o processo de criação do modelo (carga, análise exploratória, pré-processamento, modelagem, otimização, avaliação e exportação) com o código organizado nas classes `Carregador`, `PreProcessador`, `Modelo` e `Avaliador`.

O [MVP_Car_Evaluation.ipynb](notebook/MVP_Car_Evaluation.ipynb) é uma versão complementar, com os mesmos resultados, escrita no formato estruturado (célula a célula) usado nas aulas da disciplina.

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

No VS Code, abra o notebook, clique em **Select Kernel** e escolha o ambiente com o nome `notebook-...` criado pelo pipenv.

### Executando os scripts

Os scripts contêm a mesma rotina dos notebooks, sem as células de texto, e exibem os resultados em tabelas no terminal.

```bash
cd notebook

# Rotina do notebook principal (classes), sem gráficos
pipenv run python mvp_car_evaluation_poo.py

# Rotina da versão estruturada; os gráficos abrem em janelas (feche cada uma para continuar)
pipenv run python mvp_car_evaluation.py
```

Ao final, os notebooks e os scripts geram os arquivos `car_evaluation_model.pkl` (modelo treinado) e `car_evaluation_golden.csv` (conjunto de teste para o PyTest) na pasta em que foram executados.
