# Front-end - Avaliação de Carros

Interface web do sistema de avaliação de carros, desenvolvida com HTML, CSS e JavaScript puro, com o Bootstrap para o layout.

## Funcionalidades

- Formulário com a **marca** e o **modelo** do carro e as 6 características usadas pelo modelo (preço, manutenção, portas, passageiros, porta-malas e segurança);
- Sugestões de marcas e modelos da **Tabela FIPE** enquanto o usuário digita. Valores que não existem na FIPE também são aceitos;
- Campo bloqueado com o **valor FIPE** (preço médio do modelo no último ano), preenchido automaticamente;
- Exibição do resultado da avaliação feita pelo modelo de machine learning (*Inaceitável*, *Aceitável*, *Bom* ou *Muito bom*);
- **Histórico** de avaliações, com o valor FIPE e a opção de remover um item ou todos;
- **Filtros** do histórico por marca/modelo (busca parcial, feita enquanto o usuário digita) e por avaliação.

## Estrutura

```
front/
├── index.html
├── css/
│   └── style.css
└── js/
    └── scripts.js
```

## Como executar

1. Inicie a API (veja o `README.md` da pasta `api`), que deve estar rodando em `http://127.0.0.1:5000`;
2. Abra o arquivo `index.html` diretamente no navegador.
