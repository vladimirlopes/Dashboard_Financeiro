# Importa o módulo sqlite3, que permite criar e manipular bancos de dados SQLite em Python
import sqlite3

# Função principal que cria o banco de dados e as tabelas necessárias
def criar_banco():
    # Conecta (ou cria) o arquivo do banco de dados chamado 'financeiro.db'
    conn = sqlite3.connect('financeiro.db')

    # Cria um cursor, que é usado para executar comandos SQL
    cursor = conn.cursor()

    # Criação da tabela 'contas'
    # Essa tabela armazena informações gerais sobre cada conta registrada
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Identificador único da conta
            credor TEXT NOT NULL,                  -- Nome do credor (ex: Copel, Caixa)
            tipo_conta TEXT NOT NULL,              -- Tipo da conta: 'mensal' ou 'parcelada'
            entrada REAL DEFAULT 0,                -- Valor de entrada (usado em contas parceladas)
            observacoes TEXT,                      -- Campo livre para anotações (ex: "20x500, 15x700")
            vencimento TEXT                        -- Data de vencimento da conta (formato texto: 'YYYY-MM-DD')
        )
    ''')

    # Criação da tabela 'parcelas'
    # Essa tabela armazena os blocos de parcelas associadas a uma conta
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parcelas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Identificador único da parcela
            conta_id INTEGER,                      -- ID da conta associada (chave estrangeira)
            qtd_parcelas INTEGER,                  -- Quantidade de parcelas nesse bloco
            valor_parcela REAL,                    -- Valor de cada parcela
            parcelas_pagas INTEGER DEFAULT 0,      -- Quantas parcelas já foram pagas
            valor_pago REAL DEFAULT 0,             -- Valor total já pago nesse bloco
            data_pagamento TEXT,                   -- Data em que o pagamento foi feito (última parcela paga)
            FOREIGN KEY (conta_id) REFERENCES contas(id)  -- Relaciona com a tabela 'contas'
        )
    ''')

    # Salva as alterações no banco de dados
    conn.commit()

    # Encerra a conexão com o banco
    conn.close()

# Chama a função para criar o banco e as tabelas ao executar o arquivo
criar_banco()