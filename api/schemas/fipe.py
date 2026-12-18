from pydantic import BaseModel
from typing import List


class MarcaFipeSchema(BaseModel):
    """ Define como uma marca da FIPE será retornada """
    codigo: str = "21"
    nome: str = "Fiat"


class ListagemMarcasFipeSchema(BaseModel):
    """ Define como a listagem de marcas da FIPE será retornada """
    marcas: List[MarcaFipeSchema]


class FipeModelosBuscaSchema(BaseModel):
    """ Define a busca dos modelos de uma marca, feita pelo código da marca """
    codigo_marca: str = "21"


class ListagemModelosFipeSchema(BaseModel):
    """ Define como a listagem de modelos de uma marca será retornada (um nome por modelo) """
    modelos: List[str]


class FipePrecoBuscaSchema(BaseModel):
    """ Define a busca do preço médio de um modelo """
    codigo_marca: str = "21"
    modelo: str = "ARGO"


class PrecoFipeViewSchema(BaseModel):
    """ Define como o preço médio de um modelo será retornado """
    modelo: str = "ARGO"
    ano: int = 2026
    valor_medio: float = 85000.0
    versoes_consideradas: int = 5
    mes_referencia: str = "dezembro de 2026"
