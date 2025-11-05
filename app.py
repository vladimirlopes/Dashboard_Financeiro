from flask import Flask, render_template, request, redirect, flash, url_for
import sqlite3
from datetime import datetime
import webbrowser, threading

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = "chave-secreta"

# Filtro personalizado para formatação de moeda brasileira

def moeda_br(value):
    try:
        num = float(value)
        integer_part = int(num)
        decimal_part = int((num - integer_part) * 100)
        integer_str = f"{integer_part:,}".replace(",", ".")
        formatted = f"R$ {integer_str},{decimal_part:02d}"
        return formatted
    except (ValueError, TypeError):
        return "R$ 0,00"


def moeda_br_renda(value):
    try:
        num = float(value)
        integer_part = int(num)
        decimal_part = int((num - integer_part) * 100)
        integer_str = f"{integer_part:,}".replace(",", ".")
        formatted = f"{integer_str},{decimal_part:02d}"
        return formatted
    except (ValueError, TypeError):
        return "0,00"




app.jinja_env.filters['moeda_br'] = moeda_br
app.jinja_env.filters['moeda_br_renda'] = moeda_br_renda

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
        CREATE TABLE IF NOT EXISTS rendas_extras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT,
            valor REAL,
            data TEXT,
            categoria TEXT DEFAULT 'Geral'
        )
    ''')
    # Verificar e adicionar coluna 'data' se não existir
    try:
        cursor.execute("ALTER TABLE rendas_extras ADD COLUMN data TEXT")
    except sqlite3.OperationalError:
        pass  # Coluna já existe
    # Verificar e adicionar coluna 'categoria' se não existir
    try:
        cursor.execute("ALTER TABLE rendas_extras ADD COLUMN categoria TEXT DEFAULT 'Geral'")
    except sqlite3.OperationalError:
        pass  # Coluna já existe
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

    cursor.execute("SELECT IFNULL(SUM(valor),0) FROM receitas")
    total_receitas = cursor.fetchone()[0]

    cursor.execute("SELECT IFNULL(SUM(valor),0) FROM despesas")
    total_despesas = cursor.fetchone()[0]

    saldo_atual = total_receitas - total_despesas

    cursor.execute("SELECT * FROM receitas ORDER BY data DESC")
    receitas = cursor.fetchall()

    cursor.execute("SELECT * FROM despesas ORDER BY data DESC")
    despesas = cursor.fetchall()

    cursor.execute("SELECT * FROM rendas_extras ORDER BY data DESC")
    renda_extra = cursor.fetchall()

    cursor.execute("SELECT descricao, SUM(valor) FROM despesas GROUP BY descricao")
    despesas_por_categoria = [(row[0] or "Outros", row[1]) for row in cursor.fetchall()]

    cursor.execute("SELECT categoria, SUM(valor) FROM receitas GROUP BY categoria")
    receitas_por_categoria = [(row[0] or "Outros", row[1]) for row in cursor.fetchall()]

    cursor.execute("SELECT strftime('%Y-%m', data), SUM(valor) FROM receitas GROUP BY strftime('%Y-%m', data)")
    receitas_mes = {row[0]: row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT strftime('%Y-%m', data), SUM(valor) FROM despesas GROUP BY strftime('%Y-%m', data)")
    despesas_mes = {row[0]: row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT categoria, SUM(valor) FROM rendas_extras GROUP BY categoria")
    renda_extra_por_categoria = [(row[0] or "Outros", row[1]) for row in cursor.fetchall()]

    cursor.execute("SELECT categoria, SUM(valor) FROM receitas GROUP BY categoria")
    receitas_por_categoria = [(row[0] or "Outros", row[1]) for row in cursor.fetchall()]


    meses = sorted(set(receitas_mes.keys()) | set(despesas_mes.keys()))
    receitas_mensal = [(m, receitas_mes.get(m, 0)) for m in meses]
    despesas_mensal = [(m, despesas_mes.get(m, 0)) for m in meses]

    conn.close()
    
    return render_template(
        'index.html',
        total_receitas=total_receitas,
        total_despesas=total_despesas,
        saldo_atual=saldo_atual,
        receitas=receitas,
        despesas=despesas,
        renda_extra=renda_extra,
        renda_extra_por_categoria=renda_extra_por_categoria,
        despesas_por_categoria=despesas_por_categoria,
        receitas_por_categoria=receitas_por_categoria,
        receitas_mensal=receitas_mensal,
        despesas_mensal=despesas_mensal,
      

    )

# ---------------------------
# Rotas de cadastro
# ---------------------------
@app.route('/adicionar_receita', methods=['POST'])
def adicionar_receita():
    descricao = request.form['descricao']
    valor_str = request.form['valor']
    valor = float(valor_str.replace('.', '').replace(',', '.'))  # ex: "2.500,00" → 2500.00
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
    valor_str = request.form['valor']
    valor = float(valor_str.replace('.', '').replace(',', '.'))
    data = request.form['data']
    categoria = request.form.get('categoria', 'Geral')

    conn = get_db_connection()
    conn.execute("INSERT INTO despesas (descricao, valor, data, categoria) VALUES (?,?,?,?)",
                 (descricao, valor, data, categoria))
    conn.commit()
    conn.close()
    flash("Despesa adicionada!", "success")
    return redirect(url_for('index'))

@app.route('/adicionar_renda_extra', methods=['POST'])
def adicionar_renda_extra():
    descricao = request.form['descricao']
    valor_str = request.form['valor']
    valor = float(valor_str.replace('.', '').replace(',', '.'))
    data = request.form['data']
    categoria = request.form.get('categoria', 'Geral')

    conn = get_db_connection()
    conn.execute("INSERT INTO rendas_extras (descricao, valor, data, categoria) VALUES (?,?,?,?)",
                 (descricao, valor, data, categoria))
    conn.commit()
    conn.close()
    flash("Renda extra adicionada!", "success")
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
    return redirect(request.referrer or url_for('receitas'))

@app.route('/excluir_despesa/<int:id>', methods=['POST'])
def excluir_despesa(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM despesas WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash("Despesa excluída!", "success")
    return redirect(request.referrer or url_for('despesas'))

@app.route('/excluir_renda_extra/<int:id>', methods=['POST'])
def excluir_renda_extra(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM rendas_extras WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash("Renda extra excluída!", "success")
    return redirect(request.referrer or url_for('renda_extra'))
@app.route('/receitas')
def receitas():
    conn = get_db_connection()
    receitas = conn.execute("SELECT * FROM receitas ORDER BY data DESC").fetchall()
    conn.close()
    return render_template('receitas.html', receitas=receitas)

@app.route('/despesas')
def despesas():
    conn = get_db_connection()
    despesas = conn.execute("SELECT * FROM despesas ORDER BY data DESC").fetchall()
    conn.close()
    return render_template('despesas.html', despesas=despesas)

@app.route('/renda_extra')
def renda_extra():
    conn = get_db_connection()
    renda_extra = conn.execute("SELECT * FROM rendas_extras ORDER BY data DESC").fetchall()
    conn.close()
    return render_template('renda_extra.html', renda_extra=renda_extra)


# ---------------------------
# 🚀 Inicialização
# ---------------------------
def abrir_navegador():
    webbrowser.open_new("http://127.0.0.1:5000/")

if __name__ == '__main__':
    threading.Timer(1.0, abrir_navegador).start()
    app.run(debug=True, use_reloader=False)
