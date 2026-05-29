from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, jsonify
import os
import requests
import json
import zipfile
import io
from datetime import datetime
from database import get_db_connection, hash_senha

app = Flask(__name__)
app.secret_key = 'atena_library_session_secret_key_2026'

# Helper para formatar CPF com máscara
def formatar_cpf(cpf_raw):
    d = ''.join(filter(str.isdigit, cpf_raw))
    if len(d) != 11:
        return cpf_raw
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"

# Filtro antes de cada requisição para proteger rotas
@app.before_request
def verificar_autenticacao():
    # Rotas públicas
    rotas_publicas = ['login', 'register', 'sobre', 'static', 'api_sample_data']
    # Se o usuário não está logado e tenta acessar rota protegida
    if 'usuario_id' not in session and request.endpoint not in rotas_publicas and not request.path.startswith('/static/'):
        return redirect(url_for('login'))

# Rota pública de API interna para simulação do Web Import offline
@app.route('/api/sample-data')
def api_sample_data():
    sample_file = os.path.join(app.static_folder, 'sample_import.json')
    if os.path.exists(sample_file):
        with open(sample_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return jsonify(data)
    return jsonify([])

# Rota principal - redirecionamentos
@app.route('/')
def index():
    if 'usuario_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

# UI 1: Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'usuario_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        cpf = formatar_cpf(request.form.get('cpf', ''))
        senha = request.form.get('senha', '')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE cpf = ?", (cpf,))
        usuario = cursor.fetchone()
        conn.close()
        
        if usuario and usuario['senha'] == hash_senha(senha):
            session['usuario_id'] = usuario['id']
            session['usuario_nome'] = usuario['nome']
            session['usuario_cpf'] = usuario['cpf']
            flash('Login realizado com sucesso!', 'sucesso')
            return redirect(url_for('dashboard'))
        else:
            flash('CPF ou senha incorretos.', 'erro')
            
    return render_template('login.html')

# UI 2: Cadastro (Register)
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'usuario_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        nome = request.form.get('nome', '')
        cpf = formatar_cpf(request.form.get('cpf', ''))
        senha = request.form.get('senha', '')
        
        if not nome or not cpf or not senha:
            flash('Preencha todos os campos obrigatórios.', 'erro')
            return render_template('register.html')
            
        senha_hash = hash_senha(senha)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO usuarios (cpf, nome, senha) VALUES (?, ?, ?)", 
                           (cpf, nome, senha_hash))
            conn.commit()
            flash('Cadastro efetuado com sucesso! Faça login para entrar.', 'sucesso')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Erro ao cadastrar. Verifique se o CPF já está registrado.', 'erro')
        finally:
            conn.close()
            
    return render_template('register.html')

# Rota para Sair (Logout)
@app.route('/logout')
def logout():
    session.clear()
    flash('Você saiu do sistema.', 'sucesso')
    return redirect(url_for('login'))

# UI 3: Menu / Dashboard
@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Obter métricas do banco de dados
    cursor.execute("SELECT COUNT(*) FROM autores")
    total_autores = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM livros")
    total_livros = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM avaliacoes")
    total_avaliacoes = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM dados_importados")
    total_importados = cursor.fetchone()[0]
    
    conn.close()
    
    stats = {
        'autores': total_autores,
        'livros': total_livros,
        'avaliacoes': total_avaliacoes,
        'importados': total_importados
    }
    
    return render_template('dashboard.html', stats=stats)

# UI 4: Sobre
@app.route('/sobre')
def sobre():
    return render_template('about.html')

# UI 5: Listar Autores (Select / Delete)
@app.route('/autores')
def listar_autores():
    busca = request.args.get('busca', '')
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if busca:
        cursor.execute("SELECT * FROM autores WHERE nome LIKE ? ORDER BY nome ASC", (f"%{busca}%",))
    else:
        cursor.execute("SELECT * FROM autores ORDER BY nome ASC")
        
    autores = cursor.fetchall()
    conn.close()
    return render_template('autores.html', autores=autores, busca=busca)

# UI 6 (Parte 1): Novo Autor (Insert)
@app.route('/autores/adicionar', methods=['GET', 'POST'])
def criar_autor():
    if request.method == 'POST':
        nome = request.form.get('nome', '')
        biografia = request.form.get('biografia', '')
        data_nascimento = request.form.get('data_nascimento', '')
        
        if not nome:
            flash('O nome do autor é obrigatório.', 'erro')
            return render_template('autor_form.html', autor=None)
            
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO autores (nome, biografia, data_nascimento) VALUES (?, ?, ?)",
                       (nome, biografia, data_nascimento))
        conn.commit()
        conn.close()
        flash('Autor cadastrado com sucesso!', 'sucesso')
        return redirect(url_for('listar_autores'))
        
    return render_template('autor_form.html', autor=None)

# UI 6 (Parte 2): Editar Autor (Update)
@app.route('/autores/editar/<int:id>', methods=['GET', 'POST'])
def editar_autor(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        nome = request.form.get('nome', '')
        biografia = request.form.get('biografia', '')
        data_nascimento = request.form.get('data_nascimento', '')
        
        if not nome:
            flash('O nome do autor é obrigatório.', 'erro')
            cursor.execute("SELECT * FROM autores WHERE id = ?", (id,))
            autor = cursor.fetchone()
            conn.close()
            return render_template('autor_form.html', autor=autor)
            
        cursor.execute("UPDATE autores SET nome = ?, biografia = ?, data_nascimento = ? WHERE id = ?",
                       (nome, biografia, data_nascimento, id))
        conn.commit()
        conn.close()
        flash('Dados do autor atualizados!', 'sucesso')
        return redirect(url_for('listar_autores'))
        
    cursor.execute("SELECT * FROM autores WHERE id = ?", (id,))
    autor = cursor.fetchone()
    conn.close()
    
    if not autor:
        flash('Autor não encontrado.', 'erro')
        return redirect(url_for('listar_autores'))
        
    return render_template('autor_form.html', autor=autor)

# Deletar Autor (Operação Delete para autores)
@app.route('/autores/deletar/<int:id>', methods=['POST'])
def deletar_autor(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Ativa exclusão em cascata (SQLite exige ativação por conexão)
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("DELETE FROM autores WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Autor excluído com sucesso (livros e avaliações associadas foram removidos).', 'sucesso')
    return redirect(url_for('listar_autores'))

# UI 7: Listar Livros (Select / Delete)
@app.route('/livros')
def listar_livros():
    busca = request.args.get('busca', '')
    genero_selecionado = request.args.get('genero', '')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Buscar gêneros distintos para o filtro
    cursor.execute("SELECT DISTINCT genero FROM livros ORDER BY genero ASC")
    generos = [row['genero'] for row in cursor.fetchall()]
    
    # Consulta de livros com cálculo de média de nota e quantidade de avaliações
    query = """
        SELECT l.*, a.nome as autor_nome,
               (SELECT AVG(nota) FROM avaliacoes WHERE livro_id = l.id) as media_nota,
               (SELECT COUNT(*) FROM avaliacoes WHERE livro_id = l.id) as qtd_avaliacoes
        FROM livros l
        JOIN autores a ON l.autor_id = a.id
    """
    params = []
    conditions = []
    
    if busca:
        conditions.append("l.titulo LIKE ?")
        params.append(f"%{busca}%")
    if genero_selecionado:
        conditions.append("l.genero = ?")
        params.append(genero_selecionado)
        
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
        
    query += " ORDER BY l.titulo ASC"
    
    cursor.execute(query, params)
    livros = cursor.fetchall()
    conn.close()
    
    return render_template('livros.html', livros=livros, generos=generos, 
                           busca=busca, genero_selecionado=genero_selecionado)

# UI 8 (Parte 1): Novo Livro (Insert)
@app.route('/livros/adicionar', methods=['GET', 'POST'])
def criar_livro():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        titulo = request.form.get('titulo', '')
        autor_id = request.form.get('autor_id', '')
        genero = request.form.get('genero', '')
        ano = request.form.get('ano', '')
        
        if not titulo or not autor_id or not genero or not ano:
            flash('Preencha todos os campos obrigatórios.', 'erro')
            cursor.execute("SELECT * FROM autores ORDER BY nome ASC")
            autores = cursor.fetchall()
            conn.close()
            return render_template('livro_form.html', livro=None, autores=autores)
            
        cursor.execute("INSERT INTO livros (titulo, autor_id, genero, ano) VALUES (?, ?, ?, ?)",
                       (titulo, int(autor_id), genero, int(ano)))
        conn.commit()
        conn.close()
        flash('Livro adicionado ao catálogo com sucesso!', 'sucesso')
        return redirect(url_for('listar_livros'))
        
    cursor.execute("SELECT * FROM autores ORDER BY nome ASC")
    autores = cursor.fetchall()
    conn.close()
    return render_template('livro_form.html', livro=None, autores=autores)

# UI 8 (Parte 2): Editar Livro (Update)
@app.route('/livros/editar/<int:id>', methods=['GET', 'POST'])
def editar_livro(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        titulo = request.form.get('titulo', '')
        autor_id = request.form.get('autor_id', '')
        genero = request.form.get('genero', '')
        ano = request.form.get('ano', '')
        
        if not titulo or not autor_id or not genero or not ano:
            flash('Preencha todos os campos obrigatórios.', 'erro')
            cursor.execute("SELECT * FROM livros WHERE id = ?", (id,))
            livro = cursor.fetchone()
            cursor.execute("SELECT * FROM autores ORDER BY nome ASC")
            autores = cursor.fetchall()
            conn.close()
            return render_template('livro_form.html', livro=livro, autores=autores)
            
        cursor.execute("UPDATE livros SET titulo = ?, autor_id = ?, genero = ?, ano = ? WHERE id = ?",
                       (titulo, int(autor_id), genero, int(ano), id))
        conn.commit()
        conn.close()
        flash('Dados do livro atualizados!', 'sucesso')
        return redirect(url_for('listar_livros'))
        
    cursor.execute("SELECT * FROM livros WHERE id = ?", (id,))
    livro = cursor.fetchone()
    
    if not livro:
        conn.close()
        flash('Livro não encontrado.', 'erro')
        return redirect(url_for('listar_livros'))
        
    cursor.execute("SELECT * FROM autores ORDER BY nome ASC")
    autores = cursor.fetchall()
    conn.close()
    
    return render_template('livro_form.html', livro=livro, autores=autores)

# Deletar Livro (Operação Delete para livros)
@app.route('/livros/deletar/<int:id>', methods=['POST'])
def deletar_livro(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("DELETE FROM livros WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Livro removido do catálogo.', 'sucesso')
    return redirect(url_for('listar_livros'))

# UI 9: Listar Avaliações (Select / Delete)
@app.route('/avaliacoes')
def listar_avaliacoes():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT av.*, u.nome as usuario_nome, l.titulo as livro_titulo, a.nome as autor_nome
        FROM avaliacoes av
        JOIN usuarios u ON av.usuario_id = u.id
        JOIN livros l ON av.livro_id = l.id
        JOIN autores a ON l.autor_id = a.id
        ORDER BY av.data_avaliacao DESC
    """)
    avaliacoes = cursor.fetchall()
    conn.close()
    return render_template('avaliacoes.html', avaliacoes=avaliacoes)

# UI 10 (Parte 1): Nova Avaliação (Insert)
@app.route('/livros/<int:livro_id>/avaliar', methods=['GET', 'POST'])
def criar_avaliacao(livro_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        nota = request.form.get('nota', '')
        comentario = request.form.get('comentario', '')
        usuario_id = session['usuario_id']
        data_atual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        if not nota:
            flash('A nota é obrigatória.', 'erro')
            cursor.execute("SELECT l.*, a.nome as autor_nome FROM livros l JOIN autores a ON l.autor_id = a.id WHERE l.id = ?", (livro_id,))
            livro = cursor.fetchone()
            conn.close()
            return render_template('avaliacao_form.html', livro=livro, avaliacao=None)
            
        # Verificar se o usuário já avaliou este livro
        cursor.execute("SELECT id FROM avaliacoes WHERE usuario_id = ? AND livro_id = ?", (usuario_id, livro_id))
        registro_existente = cursor.fetchone()
        
        if registro_existente:
            flash('Você já avaliou este livro. Você pode editar sua avaliação existente na lista de avaliações.', 'erro')
            conn.close()
            return redirect(url_for('listar_livros'))
            
        cursor.execute("""
            INSERT INTO avaliacoes (usuario_id, livro_id, nota, comentario, data_avaliacao)
            VALUES (?, ?, ?, ?, ?)
        """, (usuario_id, livro_id, int(nota), comentario, data_atual))
        conn.commit()
        conn.close()
        flash('Sua avaliação foi enviada!', 'sucesso')
        return redirect(url_for('listar_livros'))
        
    cursor.execute("""
        SELECT l.*, a.nome as autor_nome 
        FROM livros l 
        JOIN autores a ON l.autor_id = a.id 
        WHERE l.id = ?
    """, (livro_id,))
    livro = cursor.fetchone()
    conn.close()
    
    if not livro:
        flash('Livro não encontrado.', 'erro')
        return redirect(url_for('listar_livros'))
        
    return render_template('avaliacao_form.html', livro=livro, avaliacao=None)

# UI 10 (Parte 2): Editar Avaliação (Update)
@app.route('/avaliacoes/editar/<int:id>', methods=['GET', 'POST'])
def editar_avaliacao(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Carregar avaliação
    cursor.execute("""
        SELECT av.*, l.titulo as livro_titulo 
        FROM avaliacoes av
        JOIN livros l ON av.livro_id = l.id
        WHERE av.id = ?
    """, (id,))
    avaliacao = cursor.fetchone()
    
    if not avaliacao:
        conn.close()
        flash('Avaliação não encontrada.', 'erro')
        return redirect(url_for('listar_avaliacoes'))
        
    # Garantia de segurança: apenas o autor edita
    if avaliacao['usuario_id'] != session['usuario_id']:
        conn.close()
        flash('Acesso não autorizado para editar esta avaliação.', 'erro')
        return redirect(url_for('listar_avaliacoes'))
        
    if request.method == 'POST':
        nota = request.form.get('nota', '')
        comentario = request.form.get('comentario', '')
        
        if not nota:
            flash('A nota é obrigatória.', 'erro')
            conn.close()
            return render_template('avaliacao_form.html', avaliacao=avaliacao)
            
        cursor.execute("UPDATE avaliacoes SET nota = ?, comentario = ? WHERE id = ?",
                       (int(nota), comentario, id))
        conn.commit()
        conn.close()
        flash('Avaliação atualizada!', 'sucesso')
        return redirect(url_for('listar_avaliacoes'))
        
    conn.close()
    return render_template('avaliacao_form.html', avaliacao=avaliacao)

# Deletar Avaliação (Operação Delete para avaliações)
@app.route('/avaliacoes/deletar/<int:id>', methods=['POST'])
def deletar_avaliacao(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Garantia de segurança: verifica o dono da avaliação
    cursor.execute("SELECT usuario_id FROM avaliacoes WHERE id = ?", (id,))
    avaliacao = cursor.fetchone()
    
    if not avaliacao or avaliacao['usuario_id'] != session['usuario_id']:
        conn.close()
        flash('Não autorizado para excluir esta avaliação.', 'erro')
        return redirect(url_for('listar_avaliacoes'))
        
    cursor.execute("DELETE FROM avaliacoes WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Avaliação excluída com sucesso.', 'sucesso')
    return redirect(url_for('listar_avaliacoes'))

# UI 11: Painel de Ferramentas (Import/Export UI)
@app.route('/ferramentas')
def ferramentas():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM dados_importados ORDER BY id DESC")
    importados = cursor.fetchall()
    conn.close()
    
    # URL local autogerada para simular o endereço de importação de forma simples e offline
    local_url = request.url_root + 'api/sample-data'
    
    return render_template('tools.html', importados=importados, local_url=local_url)

# Funcionalidade 1: Exportação JSON compactado em ZIP
@app.route('/ferramentas/exportar')
def exportar_dados():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Extrair todos os dados de todas as tabelas
    cursor.execute("SELECT id, cpf, nome FROM usuarios")
    usuarios_list = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute("SELECT * FROM autores")
    autores_list = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute("SELECT * FROM livros")
    livros_list = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute("SELECT * FROM avaliacoes")
    avaliacoes_list = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute("SELECT * FROM dados_importados")
    importados_list = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    # Estruturar o dump em JSON
    data_dump = {
        'usuarios': usuarios_list,
        'autores': autores_list,
        'livros': livros_list,
        'avaliacoes': avaliacoes_list,
        'dados_importados': importados_list
    }
    
    json_content = json.dumps(data_dump, indent=4, ensure_ascii=False)
    
    # Criar arquivo ZIP em memória
    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr('database_export.json', json_content)
        
    memory_file.seek(0)
    
    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name='backup_biblioteca.zip'
    )

# Funcionalidade 2: Importação Web via Requests de dados JSON
@app.route('/ferramentas/importar', methods=['POST'])
def importar_dados():
    url = request.form.get('url', '')
    if not url:
        flash('Por favor, especifique uma URL para importação.', 'erro')
        return redirect(url_for('ferramentas'))
        
    try:
        # Fazer requisição HTTP usando biblioteca Requests
        response = requests.get(url, timeout=10)
        
        # Validar resposta HTTP
        if response.status_code != 200:
            flash(f'Erro na requisição. Código HTTP: {response.status_code}', 'erro')
            return redirect(url_for('ferramentas'))
            
        dados = response.json()
        
        # Validar formato do JSON (espera-se uma lista)
        if not isinstance(dados, list):
            flash('O JSON retornado do endereço web deve conter uma lista de livros.', 'erro')
            return redirect(url_for('ferramentas'))
            
        conn = get_db_connection()
        cursor = conn.cursor()
        
        importados_count = 0
        data_atual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Inserir cada item do JSON na tabela dados_importados
        for livro in dados:
            titulo = livro.get('titulo', '')
            autor = livro.get('autor', '')
            categoria = livro.get('categoria', '')
            
            if titulo: # Apenas importa se tiver o título
                cursor.execute("""
                    INSERT INTO dados_importados (titulo, autor, categoria, url_origem, data_importacao)
                    VALUES (?, ?, ?, ?, ?)
                """, (titulo, autor, categoria, url, data_atual))
                importados_count += 1
                
        conn.commit()
        conn.close()
        
        flash(f'Importação concluída com sucesso! {importados_count} livros foram importados.', 'sucesso')
        
    except requests.exceptions.RequestException as e:
        flash(f'Falha de rede ao conectar à URL de importação: {str(e)}', 'erro')
    except json.JSONDecodeError:
        flash('Falha ao decodificar dados do link. O conteúdo não é um JSON válido.', 'erro')
    except Exception as e:
        flash(f'Ocorreu um erro durante a importação dos dados: {str(e)}', 'erro')
        
    return redirect(url_for('ferramentas'))

# Inicializador do app
if __name__ == '__main__':
    # Habilitar execução
    app.run(host='0.0.0.0', port=5000, debug=True)
