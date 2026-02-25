# Agno Agent for Project Manager
Este diretório contém um assistente de programação (`manager_directory.py`), um agente simples que integra um modelo de LLM.

## Requisitos
- Python 3.8+
- PostgreSQL 12+

## Indicações
- Use o `mise-en-place` para gerenciar versões python e ambiente virtual. Ver documentação aqui -> `https://mise.jdx.dev/dev-tools/`

## Configuração
- Duplique o arquivo .env.example e renomeie para .env. Defina sua chave `OPENAI_API_KEY` como variável de ambiente.
    ```bash
    export OPENAI_API_KEY="sua_chave_aqui"
    ```
- Instalar dependências:
    ```bash
    python -m pip install -r requirements.txt
    ```

## Rodando o agente
- Navegue até a raiz da pasta do projeto e execute:
    ```bash
    python manager_directory.py
    ```

## Funcionamento
- Ao iniciar, o agente vai perguntar o caminho da pasta que deve ser gerenciada.
- Uma vez informado o caminho, basta pedir ao agente alguma ação:
    >- Listar todos os arquivos do caminho especificado;
    >- Exibir conteúdo completo de arquivo(s);
    >- Escrever algum conteúdo em um arquivo específico;
    >- Mostrar todas as alterações feitas em um arquivo.

## Tools desenvolvidas (interativo):
- `list_files` — lista arquivos do caminho informado pelo usuário;
- `read_code` — exibe conteúdo do arquivo;
- `write_file` — escreve algum conteúdo no final do arquivo;
- `show_history` — mostra o histórico de mudanças de um arquivo.

## Próximos passos
- Adicionar suporte a aplicar patches, commits Git e fluxos de confirmação do usuário.
