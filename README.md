# Patinhas — Sistema de Cadastro e Adoção de Animais

Projeto desenvolvido para a disciplina de Fundamentos de Bancos de Dados.

## Tecnologias utilizadas

- Python
- Panel
- PostgreSQL
- SQLAlchemy
- psycopg2

## Estrutura do projeto

- `app.py`: interface web da aplicação.
- `01_schema.sql`: criação das tabelas e restrições.
- `02_povoamento.sql`: inserção dos dados iniciais.
- `03_consultas.sql`: consultas SQL.
- `04_testes_integridade.sql`: testes de integridade.
- `patinhas_crud_animais.ipynb`: notebook do projeto.
- `relatorio_patinhas.pdf`: relatório.
- `diagrama_er.png`: diagrama Entidade-Relacionamento.
- `diagrama_relacional.png`: esquema relacional.

## Configuração do banco de dados

1. Crie um banco PostgreSQL chamado `patinhas`.
2. Execute os scripts `01_schema.sql` e `02_povoamento.sql`, nessa ordem.

**Atenção:** o script de criação remove as tabelas existentes antes de recriá-las. Não o execute em um banco com dados que deseja preservar.

## Instalação

Crie e ative um ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements_patinhas.txt
```

## Configuração da conexão

Configure a variável de ambiente:

```bash
export PATINHAS_DB_URL="postgresql+psycopg2://USUARIO:SENHA@localhost:5432/patinhas"
```

Substitua `USUARIO` e `SENHA` pelas credenciais do PostgreSQL.

## Execução

```bash
panel serve app.py --show
```

## Funcionalidades

- Início: indicadores e últimas adoções.
- Animais: cadastro, consulta, edição, exclusão e filtros.
- Responsáveis: cadastro, consulta, edição e exclusão.
- Adoções: registro e histórico.
- Relatórios: informações sobre animais e adoções.
