import json
import os
import urllib.request


class ClienteFipe:

    # API pública da Tabela FIPE (Parallelum): https://deividfortuna.github.io/fipe/v2/
    URL_BASE = 'https://fipe.parallelum.com.br/api/v2/cars'
    # Na FIPE, o ano "32000" representa um carro 0 km
    ANO_ZERO_KM = 32000
    # Limite de versões consultadas por modelo, para economizar o limite diário de requisições da API
    MAX_VERSOES = 5

    def __init__(self):
        # Respostas já consultadas, guardadas em memória para não repetir requisições
        self.cache = {}

    def listar_marcas(self):
        """ Retorna as marcas da FIPE: [{'codigo': '21', 'nome': 'Fiat'}, ...]. """
        marcas = self.__consultar('/brands')
        return [{'codigo': marca['code'], 'nome': marca['name']} for marca in marcas]

    def buscar_codigo_marca(self, nome_marca):
        """ Retorna o código da marca a partir do nome (sem diferenciar maiúsculas), ou None. """
        for marca in self.listar_marcas():
            if marca['nome'].upper() == nome_marca.strip().upper():
                return marca['codigo']
        return None

    def listar_modelos(self, codigo_marca):
        """ Retorna os nomes dos modelos da marca, um por modelo (sem repetir as versões). """
        grupos = self.agrupar_modelos(self.__consultar(f'/brands/{codigo_marca}/models'))
        return sorted([grupo['nome'] for grupo in grupos.values()], key=str.upper)

    def consultar_preco_medio(self, codigo_marca, nome_modelo):
        """ Calcula o preço médio das versões do modelo no último ano disponível. Retorna None se o modelo não existir. """
        grupos = self.agrupar_modelos(self.__consultar(f'/brands/{codigo_marca}/models'))
        grupo = grupos.get(nome_modelo.strip().upper())
        if not grupo:
            return None

        # Os códigos da FIPE são crescentes, então os maiores costumam ser as versões mais recentes
        codigos = sorted(grupo['codigos'], key=int, reverse=True)[:self.MAX_VERSOES]

        precos = []
        for codigo in codigos:
            anos = self.__consultar(f'/brands/{codigo_marca}/models/{codigo}/years')
            ano = self.escolher_ultimo_ano(anos)
            dados = self.__consultar(f'/brands/{codigo_marca}/models/{codigo}/years/{ano["code"]}')
            precos.append({'ano': dados['modelYear'], 'valor': self.valor_para_float(dados['price']),
                           'mes_referencia': dados['referenceMonth']})

        # Considera apenas as versões do ano mais recente encontrado
        ultimo_ano = max(preco['ano'] for preco in precos)
        valores = [preco['valor'] for preco in precos if preco['ano'] == ultimo_ano]
        return {
            'modelo': grupo['nome'],
            'ano': ultimo_ano,
            'valor_medio': round(sum(valores) / len(valores), 2),
            'versoes_consideradas': len(valores),
            'mes_referencia': precos[0]['mes_referencia'],
        }

    def agrupar_modelos(self, versoes):
        """ Agrupa as versões pelo nome do modelo (ex.: 'ARGO 1.0' e 'ARGO DRIVE 1.3' viram 'ARGO'). """
        grupos = {}
        for versao in versoes:
            nome = self.nome_base(versao['name'])
            chave = nome.upper()
            if chave not in grupos:
                grupos[chave] = {'nome': nome, 'codigos': []}
            grupos[chave]['codigos'].append(versao['code'])
        return grupos

    def nome_base(self, nome_versao):
        """ Retorna o nome do modelo sem a versão, usando a primeira palavra (ex.: 'ARGO DRIVE 1.3' -> 'ARGO'). """
        return nome_versao.split()[0]

    def escolher_ultimo_ano(self, anos):
        """ Escolhe o ano mais recente, ignorando o 0 km (32000) quando houver outros anos. """
        anos_usados = [ano for ano in anos if int(ano['code'].split('-')[0]) != self.ANO_ZERO_KM] or anos
        return max(anos_usados, key=lambda ano: int(ano['code'].split('-')[0]))

    def valor_para_float(self, valor):
        """ Converte o valor da FIPE em número (ex.: 'R$ 47.612,00' -> 47612.0). """
        return float(valor.replace('R$', '').replace('.', '').replace(',', '.').strip())

    def __consultar(self, caminho):
        """ Faz uma requisição GET à API da FIPE, usando o cache quando a resposta já é conhecida. """
        if caminho in self.cache:
            return self.cache[caminho]

        cabecalhos = {'User-Agent': 'Mozilla/5.0'}
        # Token opcional (gratuito) que aumenta o limite diário de requisições
        token = os.environ.get('FIPE_TOKEN')
        if token:
            cabecalhos['X-Subscription-Token'] = token

        requisicao = urllib.request.Request(self.URL_BASE + caminho, headers=cabecalhos)
        with urllib.request.urlopen(requisicao, timeout=10) as resposta:
            dados = json.loads(resposta.read().decode('utf-8'))

        self.cache[caminho] = dados
        return dados
