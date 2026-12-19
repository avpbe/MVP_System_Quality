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

    const carro = { nome: document.getElementById('nome').value.trim() };
    ATRIBUTOS.forEach(atributo => carro[atributo] = document.getElementById(atributo).value);

    if (!carro.nome) {
        alert('Informe o nome do carro.');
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
    document.getElementById('resultado-nome').textContent = avaliacao.nome;
    document.getElementById('resultado-descricao').textContent = classe.descricao;

    const badge = document.getElementById('resultado-badge');
    badge.textContent = classe.texto;
    badge.className = `badge resultado-badge classe-${avaliacao.resultado}`;

    // Destaca na legenda a posição do resultado na escala
    document.querySelectorAll('#legenda .badge').forEach(item => {
        item.classList.toggle('apagada', item.dataset.classe !== avaliacao.resultado);
    });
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

        linha.insertCell().textContent = avaliacao.nome;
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
        botao.onclick = () => deleteAvaliacao(avaliacao.id, avaliacao.nome);
        linha.insertCell().appendChild(botao);
    });
};


/*
  ======================================================================================
  Inicialização da página
  ======================================================================================
*/
let debounceTimer; // Variável para controlar o timer do debounce da busca por nome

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

    getAvaliacoes();
});
