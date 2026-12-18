from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy import Enum as SQLAlchemyEnum
from datetime import datetime
import enum
from model.base import Base

# Os valores de cada lista são os mesmos do dataset usado no treino do modelo

# Lista para Preço de compra e Custo de manutenção
class NivelPreco(str, enum.Enum):
    BAIXO = "low"
    MEDIO = "med"
    ALTO = "high"
    MUITO_ALTO = "vhigh"

# Lista para Número de portas
class Portas(str, enum.Enum):
    DUAS = "2"
    TRES = "3"
    QUATRO = "4"
    CINCO_OU_MAIS = "5more"

# Lista para Capacidade de passageiros
class Passageiros(str, enum.Enum):
    DOIS = "2"
    QUATRO = "4"
    MAIS_DE_QUATRO = "more"

# Lista para Tamanho do porta-malas
class PortaMalas(str, enum.Enum):
    PEQUENO = "small"
    MEDIO = "med"
    GRANDE = "big"

# Lista para Nível de segurança
class Seguranca(str, enum.Enum):
    BAIXA = "low"
    MEDIA = "med"
    ALTA = "high"

# Lista para o Resultado previsto pelo modelo
class ResultadoAvaliacao(str, enum.Enum):
    INACEITAVEL = "unacc"
    ACEITAVEL = "acc"
    BOM = "good"
    MUITO_BOM = "vgood"


class Avaliacao(Base):
    __tablename__ = 'avaliacao'

    id = Column(Integer, primary_key=True)
    marca = Column(String(100), nullable=False)
    modelo = Column(String(100), nullable=False)

    # Preço médio da FIPE no último ano do modelo (vazio quando o carro não é encontrado na FIPE)
    valor_fipe = Column(Float, nullable=True)

    # Características do carro
    buying = Column(SQLAlchemyEnum(NivelPreco), nullable=False)
    maint = Column(SQLAlchemyEnum(NivelPreco), nullable=False)
    doors = Column(SQLAlchemyEnum(Portas), nullable=False)
    persons = Column(SQLAlchemyEnum(Passageiros), nullable=False)
    lug_boot = Column(SQLAlchemyEnum(PortaMalas), nullable=False)
    safety = Column(SQLAlchemyEnum(Seguranca), nullable=False)

    # Classe prevista pelo modelo
    resultado = Column(SQLAlchemyEnum(ResultadoAvaliacao), nullable=False)
    data_insercao = Column(DateTime, default=datetime.now)

    def __init__(self, marca, modelo, valor_fipe, buying, maint, doors, persons, lug_boot, safety, resultado):
        self.marca = marca
        self.modelo = modelo
        self.valor_fipe = valor_fipe
        self.buying = buying
        self.maint = maint
        self.doors = doors
        self.persons = persons
        self.lug_boot = lug_boot
        self.safety = safety
        self.resultado = resultado
