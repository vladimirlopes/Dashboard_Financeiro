from flask import Flask, render_template, request, redirect, flash, url_for
import sqlite3
from datetime import datetime
import webbrowser, threading

app = Flask(__name__) 
app.secret_key = "chave-secreta"

# ---------------------------
# 🔌 Conexão e inicialização do banco
# ---------------------------
def get_db_connection():
    conn = sqlite3.connect('financeiro.db')
    conn.row_factory = sqlite3.Row
    return conn

def inicializar_banco():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS receitas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT,
            valor REAL,
            data TEXT,
            categoria TEXT DEFAULT 'Geral'
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS despesas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT,
            valor REAL,
            data TEXT,
            categoria TEXT DEFAULT 'Geral'
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT,
            valor REAL,
            prazo TEXT
        )
    ''')
    conn.commit()
    conn.close()

inicializar_banco()

# ---------------------------
# 🌐 Rota principal
# ---------------------------
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Totais
    cursor.execute("SELECT IFNULL(SUM(valor),0) FROM receitas")
    total_receitas = cursor.fetchone()[0]

    cursor.execute("SELECT IFNULL(SUM(valor),0) FROM despesas")
    total_despesas = cursor.fetchone()[0]

    saldo_atual = total_receitas - total_despesas

    # Metas
    cursor.execute("SELECT * FROM metas")
    metas = cursor.fetchall()

    # Listas completas
    cursor.execute("SELECT * FROM receitas ORDER BY data DESC")
    receitas = cursor.fetchall()

    cursor.execute("SELECT * FROM despesas ORDER BY data DESC")
    despesas = cursor.fetchall()

    # 📊 Gráficos
    cursor.execute("SELECT descricao, SUM(valor) FROM despesas GROUP BY descricao")
    despesas_por_categoria = [(row[0] or "Outros", row[1]) for row in cursor.fetchall()]

    cursor.execute("SELECT categoria, SUM(valor) FROM receitas GROUP BY categoria")
    receitas_por_categoria = [(row[0] or "Outros", row[1]) for row in cursor.fetchall()]

    cursor.execute("SELECT strftime('%Y-%m', data), SUM(valor) FROM receitas GROUP BY strftime('%Y-%m', data)")
    receitas_mes = {row[0]: row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT strftime('%Y-%m', data), SUM(valor) FROM despesas GROUP BY strftime('%Y-%m', data)")
    despesas_mes = {row[0]: row[1] for row in cursor.fetchall()}

    meses = sorted(set(receitas_mes.keys()) | set(despesas_mes.keys()))
    receitas_mensal = [(m, receitas_mes.get(m, 0)) for m in meses]
    despesas_mensal = [(m, despesas_mes.get(m, 0)) for m in meses]

    conn.close()
    
    return render_template(
        'index.html',
        total_receitas=total_receitas,
        total_despesas=total_despesas,
        saldo_atual=saldo_atual,
        metas=metas,
        receitas=receitas,
        despesas=despesas,
        despesas_por_categoria=despesas_por_categoria,
        receitas_por_categoria=receitas_por_categoria,
        receitas_mensal=receitas_mensal,
        despesas_mensal=despesas_mensal
    )

# ---------------------------
# Rotas de cadastro
# ---------------------------
@app.route('/adicionar_receita', methods=['POST'])
def adicionar_receita():
    descricao = request.form['descricao']
    valor = float(request.form['valor'])
    data = request.form['data']
    categoria = request.form.get('categoria', 'Geral')

    conn = get_db_connection()
    conn.execute("INSERT INTO receitas (descricao, valor, data, categoria) VALUES (?,?,?,?)",
                 (descricao, valor, data, categoria))
    conn.commit()
    conn.close()
    flash("Receita adicionada!", "success")
    return redirect(url_for('index'))

@app.route('/adicionar_despesa', methods=['POST'])
def adicionar_despesa():
    descricao = request.form['descricao']
    valor = float(request.form['valor'])
    data = request.form['data']
    categoria = request.form.get('categoria', 'Geral')

    conn = get_db_connection()
    conn.execute("INSERT INTO despesas (descricao, valor, data, categoria) VALUES (?,?,?,?)",
                 (descricao, valor, data, categoria))
    conn.commit()
    conn.close()
    flash("Despesa adicionada!", "success")
    return redirect(url_for('index'))

@app.route('/adicionar_meta', methods=['POST'])
def adicionar_meta():
    descricao = request.form['descricao']
    valor = float(request.form['valor'])
    prazo = request.form['prazo']

    conn = get_db_connection()
    conn.execute("INSERT INTO metas (descricao, valor, prazo) VALUES (?,?,?)",
                 (descricao, valor, prazo))
    conn.commit()
    conn.close()
    flash("Meta adicionada!", "success")
    return redirect(url_for('index'))

# ---------------------------
# Rotas de exclusão
# ---------------------------
@app.route('/excluir_receita/<int:id>', methods=['POST'])
def excluir_receita(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM receitas WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash("Receita excluída!", "success")
    return redirect(url_for('index'))

@app.route('/excluir_despesa/<int:id>', methods=['POST'])
def excluir_despesa(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM despesas WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash("Despesa excluída!", "success")
    return redirect(url_for('index'))

@app.route('/excluir_meta/<int:id>', methods=['POST'])
def excluir_meta(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM metas WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash("Meta excluída!", "success")
    return redirect(url_for('index'))

# ---------------------------
# 🚀 Inicialização
# ---------------------------
def abrir_navegador():
    webbrowser.open_new("http://127.0.0.1:5000/")

if __name__ == '__main__':
    threading.Timer(1.0, abrir_navegador).start()
    app.run(debug=True, use_reloader=False)
