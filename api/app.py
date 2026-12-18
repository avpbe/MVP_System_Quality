from flask_openapi3 import OpenAPI, Info, Tag
from flask import redirect
from flask_cors import CORS

from model import Session, Avaliacao, ResultadoAvaliacao
from ml_model import PreProcessador, Modelo
from external import ClienteFipe
from schemas import (
    AvaliacaoSchema, AvaliacaoBuscaSchema, AvaliacaoFiltroSchema, AvaliacaoViewSchema, ListagemAvaliacoesSchema,
    AvaliacaoDelSchema, HistoricoDelSchema, apresenta_avaliacoes,
    ListagemMarcasFipeSchema, FipeModelosBuscaSchema, ListagemModelosFipeSchema, FipePrecoBuscaSchema, PrecoFipeViewSchema,
    ErrorSchema
)

info = Info(title="MVP - API de Avaliação de Carros", version="1.0.0")
app = OpenAPI(__name__, info=info)
CORS(app)

home_tag = Tag(name="Documentação", description="Seleção de documentação: Swagger, Redoc ou RapiDoc")
avaliacao_tag = Tag(name="Avaliação", description="Avaliação de carros pelo modelo de machine learning e histórico de avaliações")
fipe_tag = Tag(name="FIPE", description="Consulta de marcas, modelos e preço médio na API externa da Tabela FIPE")

# Carrega o modelo de machine learning uma única vez, ao iniciar a API
pre_processador = PreProcessador()
modelo = Modelo()
modelo_ml = modelo.carregar('ml_model/car_evaluation_model.pkl')

# Cliente da API externa da Tabela FIPE (guarda as respostas em memória)
cliente_fipe = ClienteFipe()


def consultar_valor_fipe(marca, modelo_carro):
    """ Retorna o preço médio da FIPE do modelo, ou None se não for encontrado ou se a API externa falhar. """
    try:
        codigo_marca = cliente_fipe.buscar_codigo_marca(marca)
        if not codigo_marca:
            return None
        preco = cliente_fipe.consultar_preco_medio(codigo_marca, modelo_carro)
        return preco['valor_medio'] if preco else None
    except Exception:
        return None


@app.get('/', tags=[home_tag])
def home():
    """Redireciona para /openapi, tela de documentação swagger.
    """
    return redirect('/openapi')


# Rota para avaliar um carro e salvar no histórico
@app.post('/avaliacao', tags=[avaliacao_tag],
          responses={"200": AvaliacaoViewSchema, "400": ErrorSchema})
def add_avaliacao(body: AvaliacaoSchema):
    """Avalia um carro com o modelo de machine learning e salva o resultado no histórico

    Retorna uma representação da avaliação, incluindo a classe prevista.
    """
    # Prepara a entrada com a mesma codificação usada no treino e faz a predição
    # (mode='json' converte os enums nos seus valores de texto, ex.: NivelPreco.BAIXO -> 'low')
    carro = body.model_dump(mode='json', exclude={'marca', 'modelo'})
    entrada = pre_processador.preparar_entrada(carro)
    resultado = modelo.prever(modelo_ml, entrada)[0]

    # O valor da FIPE é consultado aqui no back-end, em vez de confiar no valor exibido no front-end
    marca = body.marca.strip()
    modelo_carro = body.modelo.strip()

    avaliacao = Avaliacao(
        marca=marca,
        modelo=modelo_carro,
        valor_fipe=consultar_valor_fipe(marca, modelo_carro),
        buying=body.buying,
        maint=body.maint,
        doors=body.doors,
        persons=body.persons,
        lug_boot=body.lug_boot,
        safety=body.safety,
        resultado=ResultadoAvaliacao(resultado)
    )

    session = Session()
    try:
        session.add(avaliacao)
        session.commit()
        # Serializa o objeto para o schema de visualização e o converte para um dicionário
        return AvaliacaoViewSchema.model_validate(avaliacao).model_dump(mode='json'), 200
    except Exception:
        session.rollback()
        return {"message": "Não foi possível salvar a avaliação."}, 400
    finally:
        session.close()


# Rota para buscar o histórico de avaliações
@app.get('/avaliacoes', tags=[avaliacao_tag],
         responses={"200": ListagemAvaliacoesSchema})
def get_avaliacoes():
    """Faz a busca por todas as avaliações salvas, da mais recente para a mais antiga
    """
    session = Session()
    try:
        avaliacoes = session.query(Avaliacao).order_by(Avaliacao.data_insercao.desc()).all()
        return apresenta_avaliacoes(avaliacoes), 200
    finally:
        session.close()


# Rota para remover uma avaliação do histórico
@app.delete('/avaliacao', tags=[avaliacao_tag],
            responses={"200": AvaliacaoDelSchema, "404": ErrorSchema})
def del_avaliacao(query: AvaliacaoBuscaSchema):
    """Remove uma avaliação do histórico a partir do id informado
    """
    session = Session()
    try:
        count = session.query(Avaliacao).filter(Avaliacao.id == query.id).delete()
        session.commit()
    finally:
        session.close()

    if count:
        return {"message": "Avaliação removida", "id": query.id}, 200
    else:
        return {"message": "Avaliação não encontrada na base."}, 404


# Rota para buscar avaliações no histórico com filtros
@app.get('/avaliacoes/busca', tags=[avaliacao_tag],
         responses={"200": ListagemAvaliacoesSchema})
def search_avaliacoes(query: AvaliacaoFiltroSchema):
    """Faz a busca no histórico filtrando por parte do nome do carro (marca e modelo) e/ou pelo resultado
    """
    session = Session()
    try:
        consulta = session.query(Avaliacao)
        # Aplica somente os filtros que foram informados
        if query.nome:
            # 'ilike' faz a busca parcial e sem diferenciar maiúsculas e minúsculas
            nome_carro = Avaliacao.marca + ' ' + Avaliacao.modelo
            consulta = consulta.filter(nome_carro.ilike(f'%{query.nome.strip()}%'))
        if query.resultado:
            consulta = consulta.filter(Avaliacao.resultado == query.resultado)

        avaliacoes = consulta.order_by(Avaliacao.data_insercao.desc()).all()
        return apresenta_avaliacoes(avaliacoes), 200
    finally:
        session.close()


# Rota para remover todo o histórico
@app.delete('/avaliacoes', tags=[avaliacao_tag],
            responses={"200": HistoricoDelSchema})
def del_avaliacoes():
    """Remove todas as avaliações do histórico
    """
    session = Session()
    try:
        count = session.query(Avaliacao).delete()
        session.commit()
    finally:
        session.close()

    return {"message": "Histórico removido", "quantidade": count}, 200


# ======================== ROTAS DA API EXTERNA (FIPE) ========================

@app.get('/fipe/marcas', tags=[fipe_tag],
         responses={"200": ListagemMarcasFipeSchema, "400": ErrorSchema})
def get_marcas_fipe():
    """Busca as marcas de carros na API externa da Tabela FIPE
    """
    try:
        return {"marcas": cliente_fipe.listar_marcas()}, 200
    except Exception as e:
        return {"message": f"Erro ao consultar a API externa: {str(e)}"}, 400


@app.get('/fipe/modelos', tags=[fipe_tag],
         responses={"200": ListagemModelosFipeSchema, "400": ErrorSchema})
def get_modelos_fipe(query: FipeModelosBuscaSchema):
    """Busca os modelos de uma marca na FIPE, com um nome por modelo (sem repetir as versões)
    """
    try:
        return {"modelos": cliente_fipe.listar_modelos(query.codigo_marca)}, 200
    except Exception as e:
        return {"message": f"Erro ao consultar a API externa: {str(e)}"}, 400


@app.get('/fipe/preco', tags=[fipe_tag],
         responses={"200": PrecoFipeViewSchema, "404": ErrorSchema, "400": ErrorSchema})
def get_preco_fipe(query: FipePrecoBuscaSchema):
    """Calcula o preço médio das versões de um modelo no último ano disponível na FIPE
    """
    try:
        preco = cliente_fipe.consultar_preco_medio(query.codigo_marca, query.modelo)
    except Exception as e:
        return {"message": f"Erro ao consultar a API externa: {str(e)}"}, 400

    if not preco:
        return {"message": "Modelo não encontrado na FIPE."}, 404
    return preco, 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
