const API_URL = 'http://127.0.0.1:5000';

/*
  ======================================================================================
  Textos em português para os valores usados pelo modelo
  ======================================================================================
*/
const ROTULOS = {
    buying: { low: 'Baixo', med: 'Médio', high: 'Alto', vhigh: 'Muito alto' },
    maint: { low: 'Baixo', med: 'Médio', high: 'Alto', vhigh: 'Muito alto' },
    doors: { '2': '2', '3': '3', '4': '4', '5more': '5 ou mais' },
    persons: { '2': '2', '4': '4', more: 'Mais de 4' },
    lug_boot: { small: 'Pequeno', med: 'Médio', big: 'Grande' },
    safety: { low: 'Baixa', med: 'Média', high: 'Alta' }
};

const CLASSES = {
    unacc: { texto: 'Inaceitável', descricao: 'Não é recomendada a compra deste carro.' },
    acc: { texto: 'Aceitável', descricao: 'O carro atende ao mínimo esperado.' },
    good: { texto: 'Bom', descricao: 'É uma boa opção de compra.' },
    vgood: { texto: 'Muito bom', descricao: 'Excelente opção de compra!' }
};

const ATRIBUTOS = ['buying', 'maint', 'doors', 'persons', 'lug_boot', 'safety'];

// Marcas e modelos da FIPE já carregados (usados para saber se o valor digitado existe na FIPE)
let marcasFipe = {};   // nome da marca em maiúsculas -> código da marca
let modelosFipe = [];  // nomes dos modelos da marca escolhida, em maiúsculas


/*
  ======================================================================================
  Funções para interagir com a API
  ======================================================================================
*/

/**
 * Envia os dados do formulário para a API, que avalia o carro com o modelo de ML.
 */
const postAvaliacao = async (event) => {
    event.preventDefault();

    const carro = {
        marca: document.getElementById('marca').value.trim(),
        modelo: document.getElementById('modelo').value.trim()
    };
    ATRIBUTOS.forEach(atributo => carro[atributo] = document.getElementById(atributo).value);

    if (!carro.marca || !carro.modelo) {
        alert('Informe a marca e o modelo do carro.');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/avaliacao`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(carro)
        });
        if (!response.ok) throw new Error('Não foi possível avaliar o carro.');

        const avaliacao = await response.json();
        mostrarResultado(avaliacao);
        getAvaliacoes(); // Atualiza o histórico
    } catch (error) {
        console.error('Erro ao avaliar carro:', error);
        alert('Erro ao avaliar o carro. Verifique se a API está em execução.');
    }
};

/**
 * Carrega o histórico de avaliações da API, aplicando os filtros preenchidos, e exibe na tabela.
 */
const getAvaliacoes = async () => {
    const nome = document.getElementById('filtro-nome').value.trim();
    const resultado = document.getElementById('filtro-resultado').value;
    const temFiltro = Boolean(nome || resultado);

    // Sem filtros, busca todo o histórico; com filtros, usa a rota de busca
    let url = `${API_URL}/avaliacoes`;
    if (temFiltro) {
        const parametros = new URLSearchParams();
        if (nome) parametros.append('nome', nome);
        if (resultado) parametros.append('resultado', resultado);
        url = `${API_URL}/avaliacoes/busca?${parametros}`;
    }

    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Não foi possível carregar o histórico.');

        const { avaliacoes } = await response.json();
        renderHistorico(avaliacoes, temFiltro);
    } catch (error) {
        console.error('Erro ao buscar histórico:', error);
    }
};

/**
 * Remove todas as avaliações do histórico.
 */
const deleteTodasAvaliacoes = async () => {
    if (!confirm('Tem certeza que deseja remover TODAS as avaliações do histórico?')) return;

    try {
        const response = await fetch(`${API_URL}/avaliacoes`, { method: 'DELETE' });
        if (!response.ok) throw new Error('Não foi possível remover o histórico.');
        getAvaliacoes(); // Atualiza o histórico
    } catch (error) {
        console.error('Erro ao remover histórico:', error);
        alert('Erro ao remover o histórico.');
    }
};

/**
 * Remove uma avaliação do histórico.
 * @param {number} id - O id da avaliação.
 * @param {string} nome - O nome do carro, usado na confirmação.
 */
const deleteAvaliacao = async (id, nome) => {
    if (!confirm(`Tem certeza que deseja remover a avaliação do carro "${nome}"?`)) return;

    try {
        const response = await fetch(`${API_URL}/avaliacao?id=${id}`, { method: 'DELETE' });
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.message);
        }
        getAvaliacoes(); // Atualiza o histórico
    } catch (error) {
        console.error('Erro ao remover avaliação:', error);
        alert('Erro ao remover a avaliação.');
    }
};


/*
  ======================================================================================
  Funções para consultar a FIPE (pela nossa API, que acessa a API externa)
  ======================================================================================
*/

/**
 * Carrega as marcas da FIPE na lista de sugestões do campo Marca.
 */
const getMarcasFipe = async () => {
    try {
        const response = await fetch(`${API_URL}/fipe/marcas`);
        if (!response.ok) throw new Error('Não foi possível carregar as marcas da FIPE.');

        const { marcas } = await response.json();
        marcasFipe = {};
        marcas.forEach(marca => marcasFipe[marca.nome.toUpperCase()] = marca.codigo);
        preencherLista('lista-marcas', marcas.map(marca => marca.nome));
    } catch (error) {
        console.error('Erro ao buscar marcas da FIPE:', error);
        mostrarInfoFipe('FIPE indisponível no momento. Você ainda pode digitar a marca e o modelo.');
    }
};

/**
 * Carrega os modelos da marca escolhida na lista de sugestões do campo Modelo.
 * @param {string} codigoMarca - O código da marca na FIPE.
 */
const getModelosFipe = async (codigoMarca) => {
    try {
        const response = await fetch(`${API_URL}/fipe/modelos?codigo_marca=${codigoMarca}`);
        if (!response.ok) throw new Error('Não foi possível carregar os modelos da FIPE.');

        const { modelos } = await response.json();
        modelosFipe = modelos.map(modelo => modelo.toUpperCase());
        preencherLista('lista-modelos', modelos);
    } catch (error) {
        console.error('Erro ao buscar modelos da FIPE:', error);
    }
};

/**
 * Consulta o preço médio do modelo e preenche o campo bloqueado do valor FIPE.
 * @param {string} codigoMarca - O código da marca na FIPE.
 * @param {string} modelo - O nome do modelo.
 */
const getPrecoFipe = async (codigoMarca, modelo) => {
    mostrarInfoFipe('Consultando a FIPE...');
    try {
        const parametros = new URLSearchParams({ codigo_marca: codigoMarca, modelo: modelo });
        const response = await fetch(`${API_URL}/fipe/preco?${parametros}`);
        if (!response.ok) throw new Error('Preço não encontrado na FIPE.');

        const preco = await response.json();
        // Ignora a resposta se o usuário mudou o modelo enquanto a consulta acontecia
        if (document.getElementById('modelo').value.trim().toUpperCase() !== modelo.toUpperCase()) return;

        document.getElementById('valor-fipe').value = formatarMoeda(preco.valor_medio);
        mostrarInfoFipe(`Média de ${preco.versoes_consideradas} versão(ões) do ano ${preco.ano} (referência: ${preco.mes_referencia}).`);
    } catch (error) {
        console.error('Erro ao buscar preço da FIPE:', error);
        mostrarInfoFipe('Não foi possível obter o valor na FIPE.');
    }
};

/**
 * Chamada quando o usuário digita a marca: carrega os modelos se a marca existir na FIPE.
 */
const alterarMarca = async () => {
    const codigoMarca = marcasFipe[document.getElementById('marca').value.trim().toUpperCase()];

    // Ao trocar de marca, o modelo e o valor anteriores deixam de valer
    modelosFipe = [];
    preencherLista('lista-modelos', []);
    document.getElementById('valor-fipe').value = '';

    if (codigoMarca) {
        await getModelosFipe(codigoMarca); // espera os modelos para conferir o modelo já digitado
        alterarModelo();
    } else if (document.getElementById('marca').value.trim()) {
        mostrarInfoFipe('Marca não encontrada na FIPE: o valor não será preenchido.');
    } else {
        mostrarInfoFipe('Escolha uma marca e um modelo da lista para consultar a FIPE.');
    }
};

/**
 * Chamada quando o usuário digita o modelo: consulta o preço se o modelo existir na FIPE.
 */
const alterarModelo = () => {
    const codigoMarca = marcasFipe[document.getElementById('marca').value.trim().toUpperCase()];
    const modelo = document.getElementById('modelo').value.trim();
    document.getElementById('valor-fipe').value = '';

    if (!codigoMarca || !modelo) return;

    if (modelosFipe.includes(modelo.toUpperCase())) {
        getPrecoFipe(codigoMarca, modelo);
    } else {
        mostrarInfoFipe('Modelo não encontrado na FIPE: o valor não será preenchido.');
    }
};


/*
  ======================================================================================
  Funções de exibição na tela
  ======================================================================================
*/

/**
 * Exibe o resultado da última avaliação no card de resultado.
 */
const mostrarResultado = (avaliacao) => {
    const classe = CLASSES[avaliacao.resultado];

    document.getElementById('resultado-vazio').classList.add('d-none');
    document.getElementById('resultado').classList.remove('d-none');
    document.getElementById('resultado-nome').textContent = `${avaliacao.marca} ${avaliacao.modelo}`;
    document.getElementById('resultado-descricao').textContent = classe.descricao;

    const badge = document.getElementById('resultado-badge');
    badge.textContent = classe.texto;
    badge.className = `badge resultado-badge classe-${avaliacao.resultado}`;
};

/**
 * Monta a tabela do histórico. Usa textContent para exibir os textos com segurança.
 * @param {Array} avaliacoes - As avaliações a exibir.
 * @param {boolean} temFiltro - Indica se a lista foi filtrada (muda a mensagem de lista vazia).
 */
const renderHistorico = (avaliacoes, temFiltro) => {
    const tabela = document.getElementById('historico');
    tabela.innerHTML = ''; // Limpa a tabela antes de adicionar as linhas

    const mensagemVazio = document.getElementById('historico-vazio');
    mensagemVazio.textContent = temFiltro
        ? 'Nenhuma avaliação encontrada com os filtros informados.'
        : 'Nenhuma avaliação realizada ainda.';
    mensagemVazio.classList.toggle('d-none', avaliacoes.length > 0);

    avaliacoes.forEach(avaliacao => {
        const linha = tabela.insertRow();

        const nomeCarro = `${avaliacao.marca} ${avaliacao.modelo}`;
        linha.insertCell().textContent = nomeCarro;
        linha.insertCell().textContent = avaliacao.valor_fipe ? formatarMoeda(avaliacao.valor_fipe) : '—';
        ATRIBUTOS.forEach(atributo => {
            linha.insertCell().textContent = ROTULOS[atributo][avaliacao[atributo]];
        });

        const badge = document.createElement('span');
        badge.className = `badge classe-${avaliacao.resultado}`;
        badge.textContent = CLASSES[avaliacao.resultado].texto;
        linha.insertCell().appendChild(badge);

        linha.insertCell().textContent = new Date(avaliacao.data_insercao).toLocaleString('pt-BR');

        const botao = document.createElement('button');
        botao.className = 'btn btn-sm btn-outline-danger';
        botao.textContent = 'Remover';
        botao.onclick = () => deleteAvaliacao(avaliacao.id, nomeCarro);
        linha.insertCell().appendChild(botao);
    });
};

/**
 * Preenche uma lista de sugestões (datalist) com os textos informados.
 */
const preencherLista = (idLista, textos) => {
    const lista = document.getElementById(idLista);
    lista.innerHTML = '';
    textos.forEach(texto => {
        const opcao = document.createElement('option');
        opcao.value = texto;
        lista.appendChild(opcao);
    });
};

/**
 * Exibe uma mensagem abaixo do campo do valor FIPE.
 */
const mostrarInfoFipe = (mensagem) => {
    document.getElementById('info-fipe').textContent = mensagem;
};

/**
 * Formata um número como moeda brasileira (ex.: 47612 -> R$ 47.612,00).
 */
const formatarMoeda = (valor) => valor.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });


/*
  ======================================================================================
  Inicialização da página
  ======================================================================================
*/
let debounceTimer; // Variável para controlar o timer do debounce da busca por nome
let debounceFipe;  // Timer do debounce dos campos de marca e modelo

/**
 * Limpa os filtros do histórico e recarrega a lista completa.
 */
const limparFiltros = () => {
    document.getElementById('filtro-nome').value = '';
    document.getElementById('filtro-resultado').value = '';
    getAvaliacoes();
};

document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('form-avaliacao').addEventListener('submit', postAvaliacao);
    document.getElementById('btn-remover-todos').addEventListener('click', deleteTodasAvaliacoes);
    document.getElementById('btn-limpar-filtros').addEventListener('click', limparFiltros);
    document.getElementById('filtro-resultado').addEventListener('change', getAvaliacoes);

    // Debounce: espera o usuário parar de digitar por 300 ms antes de buscar na API
    document.getElementById('filtro-nome').addEventListener('input', () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(getAvaliacoes, 300);
    });

    // Campos de marca e modelo: também esperam o usuário parar de digitar
    document.getElementById('marca').addEventListener('input', () => {
        clearTimeout(debounceFipe);
        debounceFipe = setTimeout(alterarMarca, 300);
    });
    document.getElementById('modelo').addEventListener('input', () => {
        clearTimeout(debounceFipe);
        debounceFipe = setTimeout(alterarModelo, 300);
    });

    getMarcasFipe();
    getAvaliacoes();
});
