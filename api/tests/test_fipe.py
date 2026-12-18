from external import ClienteFipe

# Estes testes verificam apenas as regras do cliente da FIPE, sem acessar a internet
cliente = ClienteFipe()


def test_nome_base_usa_primeira_palavra():
    assert cliente.nome_base('ARGO DRIVE 1.3 8V Flex') == 'ARGO'


def test_agrupar_versoes_do_mesmo_modelo():
    versoes = [
        {'code': '11401', 'name': 'ARGO 1.0 6V Flex.'},
        {'code': '11402', 'name': 'ARGO DRIVE 1.3 8V Flex'},
        {'code': '5001', 'name': 'Mobi Like 1.0 Flex'},
    ]
    grupos = cliente.agrupar_modelos(versoes)

    assert sorted(grupos.keys()) == ['ARGO', 'MOBI']
    assert grupos['ARGO']['codigos'] == ['11401', '11402']


def test_ultimo_ano_ignora_zero_km():
    anos = [{'code': '32000-5'}, {'code': '2026-5'}, {'code': '2025-5'}]
    assert cliente.escolher_ultimo_ano(anos)['code'] == '2026-5'


def test_ultimo_ano_usa_zero_km_quando_e_o_unico():
    anos = [{'code': '32000-5'}]
    assert cliente.escolher_ultimo_ano(anos)['code'] == '32000-5'


def test_valor_para_float():
    assert cliente.valor_para_float('R$ 47.612,00') == 47612.0
    assert cliente.valor_para_float('R$ 1.250.300,50') == 1250300.5
