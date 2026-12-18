# API - Avaliação de Carros

API back-end do sistema de avaliação de carros. Desenvolvida em Python com Flask, ela carrega o modelo de machine learning treinado no notebook (embarcado no back-end), avalia novos carros e mantém um histórico das avaliações.

## Tecnologias Utilizadas

- **Python 3.11**
- **Flask**: Micro-framework web para a criação da API.
- **Flask-OpenAPI3**: Para geração automática de documentação interativa (Swagger UI).
- **SQLAlchemy**: ORM para interação com o banco de dados.
- **Pydantic**: Para validação de dados e definição de schemas.
- **SQLite**: Banco de dados relacional leve e baseado em arquivo.
- **Scikit-Learn**: Para carregar e executar o modelo de machine learning.
- **PyTest**: Para o teste automatizado de desempenho do modelo.

## Estrutura

```
api/
├── app.py                      # Rotas da API
├── model/                      # Estrutura de dados da API (banco de dados)
│   ├── __init__.py             # Conexão com o banco de dados
│   ├── base.py
│   └── avaliacao.py            # Tabela do histórico e listas (enums) de opções de cada característica
├── ml_model/                   # Tudo o que envolve o modelo de machine learning
│   ├── __init__.py
│   ├── car_evaluation_model.pkl  # Modelo exportado pelo notebook
│   ├── pre_processador.py      # Codificação ordinal (idêntica à do notebook)
│   ├── modelo.py               # Carga do .pkl e predição
│   └── avaliador.py            # Métricas usadas nos testes
├── schemas/                    # Validação e formato dos dados de entrada e saída
├── tests/
│   ├── car_evaluation_golden.csv # Conjunto de teste exportado pelo notebook
│   ├── test_modelo.py            # Testes de desempenho do modelo
│   └── test_opcoes.py            # Compatibilidade entre as opções da API e o modelo
├── pytest.ini
├── Pipfile
└── Pipfile.lock
```

## Rotas

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/avaliacao` | Recebe o nome e as 6 características de um carro, faz a predição com o modelo e salva no histórico |
| `GET` | `/avaliacoes` | Retorna o histórico de avaliações, da mais recente para a mais antiga |
| `GET` | `/avaliacoes/busca?nome=&resultado=` | Busca no histórico por parte do nome do carro e/ou pelo resultado (filtros opcionais) |
| `DELETE` | `/avaliacao?id=` | Remove uma avaliação do histórico |
| `DELETE` | `/avaliacoes` | Remove todas as avaliações do histórico |

---

## Instruções de Instalação e Execução

### Pré-requisitos

- Python 3.11 e [pipenv](https://pipenv.pypa.io/) instalados.

### 1. Instalação das Dependências

```bash
# Navegue até a pasta da API
cd api

# Crie o ambiente e instale as bibliotecas do Pipfile
pipenv install
```

### 2. Execução da API

Todos os comandos devem ser executados **dentro da pasta `api`**. Na primeira execução, o banco de dados `database/db.sqlite3` é criado automaticamente.

```bash
pipenv run flask run --host 0.0.0.0 --port 5000
```

O servidor estará rodando em `http://127.0.0.1:5000`.

### 3. Acessando a Documentação

Com a API em execução, acesse a documentação interativa do Swagger no navegador:

**http://127.0.0.1:5000/openapi**

O `flask run` não abre o navegador sozinho: é preciso digitar o endereço acima (o endereço `http://127.0.0.1:5000/` também redireciona para a documentação).

### 4. Executando os Testes do Modelo

```bash
pipenv run pytest -v
```

Os testes garantem que o modelo atende aos requisitos de desempenho antes de ser colocado em uso:

| Teste | Requisito |
|---|---|
| `test_acuracia_minima` | Acurácia de pelo menos **95%** no conjunto de teste |
| `test_f1_minimo_por_classe` | F1-score de pelo menos **0,90** em cada classe, inclusive as raras (`good` e `vgood`) |
| `test_codificacao_carro_muito_bom` / `test_codificacao_carro_inaceitavel` | Carros com avaliação conhecida devem ser classificados corretamente, garantindo que a codificação da API é a mesma do treino |
| `test_atributos_iguais` / `test_opcoes_dos_enums_iguais_aos_mapas` | As opções aceitas pela API (enums da pasta `model`) devem ser exatamente as que o modelo conhece (`MAPAS` do `PreProcessador`) |

Se o arquivo `ml_model/car_evaluation_model.pkl` for substituído por um modelo que não atenda a esses requisitos, os testes falham e o modelo não deve ser implantado.

### Atualizando o modelo

1. Execute o notebook (ou o script) da pasta `notebook/`;
2. Copie o `car_evaluation_model.pkl` gerado para `api/ml_model/` e o `car_evaluation_golden.csv` para `api/tests/`;
3. Rode `pipenv run pytest -v` e só utilize o novo modelo se todos os testes passarem.

O modelo deve ser gerado com a **mesma versão do Scikit-Learn** fixada no `Pipfile` (1.9.1).
