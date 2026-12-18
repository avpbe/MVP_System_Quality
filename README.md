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
├── api/                               # Back-end com o modelo embarcado e os testes PyTest
├── front/                             # Interface web
├── docs/                              # Material de referência
│   └── referencias/
├── .gitignore
└── README.md
```

Cada componente tem o seu próprio ambiente e as suas instruções, para poder ser executado de forma independente:

- [notebook/](#notebook-de-machine-learning): criação do modelo de machine learning (detalhado abaixo);
- [api/README.md](api/README.md): execução da API e dos testes do modelo;
- [front/README.md](front/README.md): execução da interface web.

## Executando a aplicação

```bash
# 1. Em um terminal, inicie a API
cd api
pipenv install
pipenv run flask run --port 5000

# 2. Abra o arquivo front/index.html no navegador

# 3. Para rodar os testes do modelo (dentro da pasta api)
pipenv run pytest -v
```

## Reflexão sobre segurança

Esta seção discute como as boas práticas de Desenvolvimento de Software Seguro se aplicam ao problema, tanto no que já foi implementado quanto em uma possível evolução do sistema.

### Os dados do problema

O dataset *Car Evaluation* não contém dados pessoais: cada linha descreve apenas as características de um carro. Além disso, o modelo precisa somente dessas 6 características para fazer a avaliação, e nunca da identidade de quem está usando o sistema. Esse é um exemplo do princípio da **minimização de dados** (e de *privacy by design*): o sistema coleta apenas o necessário para cumprir o seu objetivo. Hoje, os únicos dados livres informados pelo usuário são a marca e o modelo do carro. A consulta à API externa da FIPE também envia apenas esses dados, sem nenhuma informação de quem está usando o sistema.

### Se o sistema evoluir para dados pessoais

Um dos trabalhos futuros é personalizar a avaliação com informações do comprador, como renda e tamanho da família. Nesse cenário, os dados passariam a ser pessoais e protegidos pela **LGPD**, e as seguintes técnicas de anonimização seriam aplicadas:

- **Supressão:** remover identificadores diretos (nome, CPF, e-mail, telefone) dos dados usados no treinamento, pois o modelo não precisa deles;
- **Pseudonimização:** quando for necessário relacionar registros de uma mesma pessoa, substituir o identificador por um código aleatório ou por um *hash* com *salt*, guardando a tabela de correspondência separada e com acesso restrito;
- **Generalização:** registrar faixas em vez de valores exatos (ex.: renda "até 3 salários mínimos" em vez do valor exato; idade "30 a 39 anos"). O próprio dataset já segue essa ideia, ao usar categorias como `low`, `med` e `high` em vez de preços exatos;
- **k-anonimato:** verificar se cada combinação de atributos aparece para pelo menos *k* pessoas, evitando que alguém seja identificado por uma combinação rara (ex.: uma família de 7 pessoas com renda muito alta em uma cidade pequena).

Um cuidado específico de machine learning: o **arquivo do modelo também pode conter dados de treino**. O SVM escolhido guarda internamente os *vetores de suporte*, que são exemplos reais do conjunto de treino (no modelo atual, 248 carros). Se o treino usasse dados pessoais não anonimizados, eles estariam dentro do `.pkl` e seriam expostos a quem tivesse acesso ao arquivo. Por isso, a anonimização deve ser feita **antes** do treinamento.

### Boas práticas já aplicadas na aplicação

- **Validação das entradas:** os schemas Pydantic aceitam apenas os valores conhecidos para cada característica e limitam a marca e o modelo a 100 caracteres. Uma requisição com um valor inválido (ex.: `"buying": "barato"`) é recusada com erro 422 antes de chegar ao modelo;
- **Proteção contra XSS:** o front-end exibe os textos digitados pelo usuário com `textContent`, e não como HTML. Assim, um nome como `<script>...</script>` é mostrado como texto e não é executado;
- **Proteção contra SQL Injection:** o acesso ao banco é feito pelo SQLAlchemy, que monta consultas parametrizadas, sem concatenar textos do usuário em comandos SQL;
- **Origem confiável do modelo:** carregar um arquivo `.pkl` pode executar código. Por isso, a API carrega apenas o modelo gerado pelo próprio projeto, armazenado no repositório, com a versão do Scikit-Learn fixada no `Pipfile`;
- **Barreira de qualidade:** os testes PyTest impedem que um modelo com desempenho abaixo do mínimo seja colocado em uso, e também verificam que a codificação da API continua igual à do treino.

### Melhorias para um ambiente de produção

- **Restringir o CORS** à origem do front-end (hoje a API aceita requisições de qualquer origem);
- **Autenticação**, para que cada usuário veja e remova apenas o próprio histórico (hoje o histórico é compartilhado);
- **HTTPS** para proteger os dados em trânsito;
- **Verificar a integridade do modelo** antes de carregá-lo, comparando o *hash* (ex.: SHA-256) do `.pkl` com o valor registrado no momento da exportação;
- **Limitar a quantidade de requisições** (*rate limiting*) e manter **logs sem dados pessoais**;
- **Manter as dependências atualizadas** e verificar vulnerabilidades conhecidas (ex.: com a ferramenta `pip-audit`).

## Próximos passos

- Exibir, para cada opção do formulário, valores reais de referência (ex.: faixa de preço em reais, custo de manutenção mensal e porta-malas em litros);
- Usar o valor FIPE para sugerir automaticamente a opção de preço de compra (`buying`), depois de definir as faixas em reais de cada categoria.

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
