from model import NivelPreco, Portas, Passageiros, PortaMalas, Seguranca
from ml_model import PreProcessador

# Enum da API que define as opções aceitas para cada característica do carro
ENUMS_POR_ATRIBUTO = {
    'buying': NivelPreco,
    'maint': NivelPreco,
    'doors': Portas,
    'persons': Passageiros,
    'lug_boot': PortaMalas,
    'safety': Seguranca,
}


def test_atributos_iguais():
    """ A API e o modelo devem trabalhar com as mesmas características do carro. """
    assert set(ENUMS_POR_ATRIBUTO) == set(PreProcessador.ATRIBUTOS)


def test_opcoes_dos_enums_iguais_aos_mapas():
    """ As opções aceitas pela API devem ser exatamente as que o modelo conhece. """
    for atributo, enum_da_api in ENUMS_POR_ATRIBUTO.items():
        opcoes_api = {opcao.value for opcao in enum_da_api}
        opcoes_modelo = set(PreProcessador.MAPAS[atributo])
        assert opcoes_api == opcoes_modelo, (
            f"Opções diferentes em '{atributo}': API {sorted(opcoes_api)} x modelo {sorted(opcoes_modelo)}"
        )
