from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta'

# --- Banco de Dados em Memória (Dicionários Globais) ---
USUARIOS = {
    "RH": {"senha": "1", "tipo": "RH"},
    "FUNCIONARIO": {"senha": "1", "tipo": "FUNCIONARIO", "nome": "Funcionário Teste", "cpf": "224581"},
    "ADM": {"senha": "1", "tipo": "COORDENADOR"}
}

FUNCIONARIOS = {
    "224581": {"nome": "Funcionário Teste", "departamento": "TI", "central_custos": "CC-004 (Desenvolvimento)"}
}

REGISTROS_PONTO = {
    "224581": {
        (datetime.now() - timedelta(days=1)).strftime('%d-%m-%Y'): [
            {
                'entrada1': datetime.combine(datetime.now().date() - timedelta(days=1), datetime.min.time().replace(hour=8, minute=0)),
                'saida1': datetime.combine(datetime.now().date() - timedelta(days=1), datetime.min.time().replace(hour=12, minute=0)),
                'entrada2': datetime.combine(datetime.now().date() - timedelta(days=1), datetime.min.time().replace(hour=13, minute=0)),
                'saida2': datetime.combine(datetime.now().date() - timedelta(days=1), datetime.min.time().replace(hour=17, minute=0))
            }
        ],
        datetime.now().strftime('%d-%m-%Y'): [
            {
                'entrada1': datetime.combine(datetime.now().date(), datetime.min.time().replace(hour=9, minute=0)),
                'saida1': datetime.combine(datetime.now().date(), datetime.min.time().replace(hour=13, minute=0)),
                'entrada2': None,
                'saida2': None
            }
        ]
    }
}

def formatar_hora(dt):
    return dt.strftime('%H:%M') if dt else ''

# --- Rotas Flask ---

@app.route('/', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        usuario = request.form['usuario']
        senha = request.form['senha']
        if usuario in USUARIOS and USUARIOS[usuario]['senha'] == senha:
            session['usuario'] = usuario
            session['tipo'] = USUARIOS[usuario]['tipo']
            return redirect(url_for('dashboard'))
        else:
            error = "Usuário ou senha inválidos."
    return render_template('login.html', error=error)

@app.route('/dashboard')
def dashboard():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    tipo = session['tipo']
    usuario = session['usuario']
    if tipo == 'RH':
        return render_template('rh_menu.html', usuario=usuario)
    elif tipo == 'FUNCIONARIO':
        return render_template('funcionario_menu.html', usuario=usuario)
    elif tipo == 'COORDENADOR':
        return render_template('coordenador_menu.html', usuario=usuario)
    else:
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# --- Registrar ponto (FUNCIONARIO) ---
@app.route('/registrar_ponto', methods=['GET', 'POST'])
def registrar_ponto():
    if 'usuario' not in session or session['tipo'] != 'FUNCIONARIO':
        return redirect(url_for('login'))
    usuario = session['usuario']
    cpf = USUARIOS[usuario].get('cpf', usuario)
    msg = None
    if request.method == 'POST':
        data = request.form['data']
        entrada1 = request.form.get('entrada1') or None
        saida1 = request.form.get('saida1') or None
        entrada2 = request.form.get('entrada2') or None
        saida2 = request.form.get('saida2') or None

        if not data:
            msg = "Data obrigatória."
        else:
            if cpf not in REGISTROS_PONTO:
                REGISTROS_PONTO[cpf] = {}
            if data not in REGISTROS_PONTO[cpf]:
                REGISTROS_PONTO[cpf][data] = []
            registro = {
                'entrada1': datetime.strptime(f"{data} {entrada1}", "%Y-%m-%d %H:%M") if entrada1 else None,
                'saida1': datetime.strptime(f"{data} {saida1}", "%Y-%m-%d %H:%M") if saida1 else None,
                'entrada2': datetime.strptime(f"{data} {entrada2}", "%Y-%m-%d %H:%M") if entrada2 else None,
                'saida2': datetime.strptime(f"{data} {saida2}", "%Y-%m-%d %H:%M") if saida2 else None,
            }
            REGISTROS_PONTO[cpf][data].append(registro)
            msg = "Ponto registrado com sucesso!"
    return render_template('registrar_ponto.html', msg=msg)

# --- Consultar pontos (FUNCIONARIO) ---
@app.route('/consultar_pontos')
def consultar_pontos():
    if 'usuario' not in session or session['tipo'] != 'FUNCIONARIO':
        return redirect(url_for('login'))
    usuario = session['usuario']
    cpf = USUARIOS[usuario].get('cpf', usuario)
    registros = REGISTROS_PONTO.get(cpf, {})
    return render_template('consultar_pontos.html', registros=registros, formatar_hora=formatar_hora)

# --- Consultar pontos (RH e ADM/COORDENADOR) ---
@app.route('/consultar_funcionarios')
def consultar_funcionarios():
    if 'usuario' not in session or session['tipo'] not in ['RH', 'COORDENADOR']:
        return redirect(url_for('login'))
    # Mostra todos os funcionários e seus pontos
    funcionarios = []
    for cpf, dados in FUNCIONARIOS.items():
        pontos = REGISTROS_PONTO.get(cpf, {})
        funcionarios.append({
            'cpf': cpf,
            'nome': dados['nome'],
            'departamento': dados['departamento'],
            'central_custos': dados['central_custos'],
            'pontos': pontos
        })
    return render_template('consultar_funcionarios.html', funcionarios=funcionarios, formatar_hora=formatar_hora)

# --- Outras rotas de menu (apenas exemplo, podem ser implementadas depois) ---
@app.route('/registrar_funcionario')
def registrar_funcionario():
    return "<h2>Registrar/Incluir Funcionário (RH)</h2><a href='/dashboard'>Voltar</a>"

@app.route('/editar_ponto')
def editar_ponto():
    return "<h2>Editar Ponto (Funcionário)</h2><a href='/dashboard'>Voltar</a>"

@app.route('/consultar_pontos_central')
def consultar_pontos_central():
    return "<h2>Consultar Pontos por Central de Custos (Coordenador)</h2><a href='/dashboard'>Voltar</a>"

@app.route('/consultar_pontos_departamento')
def consultar_pontos_departamento():
    return "<h2>Consultar Pontos por Departamento (Coordenador)</h2><a href='/dashboard'>Voltar</a>"

@app.route('/consultar_pontos_periodo')
def consultar_pontos_periodo():
    return "<h2>Consultar Pontos por Período (Coordenador)</h2><a href='/dashboard'>Voltar</a>"

@app.route('/editar_ponto_funcionario')
def editar_ponto_funcionario():
    return "<h2>Adicionar/Editar Ponto de Funcionário (Coordenador)</h2><a href='/dashboard'>Voltar</a>"

if __name__ == '__main__':
    app.run(debug=True)