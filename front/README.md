# Front-end - Avaliação de Carros

Interface web do sistema de avaliação de carros, desenvolvida com HTML, CSS e JavaScript puro, com o Bootstrap para o layout.

## Funcionalidades

- Formulário com o **nome do carro** e as 6 características usadas pelo modelo (preço, manutenção, portas, passageiros, porta-malas e segurança);
- Exibição do resultado da avaliação feita pelo modelo de machine learning (*Inaceitável*, *Aceitável*, *Bom* ou *Muito bom*);
- **Legenda** com a escala das avaliações, da pior (*Inaceitável*) para a melhor (*Muito bom*), destacando a posição do resultado;
- **Histórico** de avaliações, com a opção de remover um item ou todos;
- **Filtros** do histórico por nome do carro (busca parcial, feita enquanto o usuário digita) e por avaliação.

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
