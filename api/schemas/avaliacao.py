from pydantic import BaseModel, ConfigDict, Field
from typing import Any, List, Optional
from datetime import datetime
from model import NivelPreco, Portas, Passageiros, PortaMalas, Seguranca, ResultadoAvaliacao


class AvaliacaoSchema(BaseModel):
    """ Define como um novo carro a ser avaliado deve ser representado """
    marca: str = Field("Fiat", min_length=1, max_length=100)
    modelo: str = Field("ARGO", min_length=1, max_length=100)
    buying: NivelPreco = NivelPreco.MEDIO
    maint: NivelPreco = NivelPreco.BAIXO
    doors: Portas = Portas.QUATRO
    persons: Passageiros = Passageiros.QUATRO
    lug_boot: PortaMalas = PortaMalas.MEDIO
    safety: Seguranca = Seguranca.ALTA


class AvaliacaoBuscaSchema(BaseModel):
    """ Define como deve ser a busca de uma avaliação, feita pelo id. """
    id: int = 1


class AvaliacaoFiltroSchema(BaseModel):
    """ Define os filtros da busca no histórico. Todos os campos são opcionais. """
    nome: Optional[str] = None  # busca em "marca modelo"
    resultado: Optional[ResultadoAvaliacao] = None


class AvaliacaoViewSchema(BaseModel):
    """ Define como uma avaliação será retornada, incluindo o resultado do modelo. """
    model_config = ConfigDict(from_attributes=True)

    id: int = 1
    marca: str = "Fiat"
    modelo: str = "ARGO"
    valor_fipe: Optional[float] = 85000.0
    buying: NivelPreco = NivelPreco.MEDIO
    maint: NivelPreco = NivelPreco.BAIXO
    doors: Portas = Portas.QUATRO
    persons: Passageiros = Passageiros.QUATRO
    lug_boot: PortaMalas = PortaMalas.MEDIO
    safety: Seguranca = Seguranca.ALTA
    resultado: ResultadoAvaliacao = ResultadoAvaliacao.MUITO_BOM
    data_insercao: datetime


class ListagemAvaliacoesSchema(BaseModel):
    """ Define como uma listagem de avaliações será retornada. """
    avaliacoes: List[AvaliacaoViewSchema]


class AvaliacaoDelSchema(BaseModel):
    """ Define como deve ser a estrutura do dado retornado após uma remoção. """
    message: str
    id: int


class HistoricoDelSchema(BaseModel):
    """ Define como deve ser o retorno após a remoção de todo o histórico. """
    message: str
    quantidade: int


def apresenta_avaliacoes(avaliacoes: List[Any]):
    """ Retorna uma representação das avaliações seguindo o schema AvaliacaoViewSchema. """
    result = []
    for avaliacao in avaliacoes:
        # Serializa o objeto e o converte para um dicionário JSON compatível
        result.append(AvaliacaoViewSchema.model_validate(avaliacao).model_dump(mode='json'))
    return {"avaliacoes": result}
