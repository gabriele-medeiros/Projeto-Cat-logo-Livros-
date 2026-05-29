import sqlite3
import os
import hashlib

DB_PATH = os.path.join(os.path.dirname(__file__), 'library.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_senha(senha):
    return hashlib.sha256(senha.encode('utf-8')).hexdigest()

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Habilitar suporte a chaves estrangeiras
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Criar tabela de usuários (membros)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cpf TEXT UNIQUE NOT NULL,
        nome TEXT NOT NULL,
        senha TEXT NOT NULL
    )
    ''')
    
    # Criar tabela de autores
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS autores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        biografia TEXT,
        data_nascimento TEXT
    )
    ''')
    
    # Criar tabela de livros
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS livros (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        genero TEXT NOT NULL,
        ano INTEGER NOT NULL,
        autor_id INTEGER NOT NULL,
        FOREIGN KEY(autor_id) REFERENCES autores(id) ON DELETE CASCADE
    )
    ''')
    
    # Criar tabela de avaliações
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS avaliacoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER NOT NULL,
        livro_id INTEGER NOT NULL,
        nota INTEGER CHECK(nota >= 1 AND nota <= 5),
        comentario TEXT,
        data_avaliacao TEXT NOT NULL,
        FOREIGN KEY(usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
        FOREIGN KEY(livro_id) REFERENCES livros(id) ON DELETE CASCADE
    )
    ''')
    
    # Criar tabela de dados importados
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS dados_importados (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        autor TEXT,
        categoria TEXT,
        url_origem TEXT,
        data_importacao TEXT NOT NULL
    )
    ''')
    
    # Inserir dados de teste se a base estiver vazia
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        # Usuário padrão
        senha_padrao = hash_senha("123456")
        cursor.execute("INSERT INTO usuarios (cpf, nome, senha) VALUES (?, ?, ?)", 
                       ("000.000.000-00", "Administrador do Sistema", senha_padrao))
        cursor.execute("INSERT INTO usuarios (cpf, nome, senha) VALUES (?, ?, ?)", 
                       ("111.111.111-11", "Gabriele Soares Medeiros", senha_padrao))
        cursor.execute("INSERT INTO usuarios (cpf, nome, senha) VALUES (?, ?, ?)", 
                       ("931.673.970-55", "teste1", senha_padrao))
        
        # Autores padrão
        cursor.execute("INSERT INTO autores (nome, biografia, data_nascimento) VALUES (?, ?, ?)",
                       ("Machado de Assis", "Joaquim Maria Machado de Assis foi um escritor brasileiro, amplamente considerado como o maior nome da literatura nacional.", "1839-06-21"))
        machado_id = cursor.lastrowid
        
        cursor.execute("INSERT INTO autores (nome, biografia, data_nascimento) VALUES (?, ?, ?)",
                       ("Clarice Lispector", "Clarice Lispector foi uma escritora e jornalista brasileira nascida na Ucrânia. Autora de romances, contos e ensaios profundamente poéticos.", "1920-12-10"))
        clarice_id = cursor.lastrowid

        cursor.execute("INSERT INTO autores (nome, biografia, data_nascimento) VALUES (?, ?, ?)",
                       ("George Orwell", "Eric Arthur Blair, mais conhecido pelo pseudônimo George Orwell, foi um escritor, jornalista e ensaísta político inglês.", "1903-06-25"))
        orwell_id = cursor.lastrowid
        
        # Livros padrão
        cursor.execute("INSERT INTO livros (titulo, genero, ano, autor_id) VALUES (?, ?, ?, ?)",
                       ("Dom Casmurro", "Romance", 1899, machado_id))
        dom_casmurro_id = cursor.lastrowid

        cursor.execute("INSERT INTO livros (titulo, genero, ano, autor_id) VALUES (?, ?, ?, ?)",
                       ("Memórias Póstumas de Brás Cubas", "Realismo", 1881, machado_id))
        
        cursor.execute("INSERT INTO livros (titulo, genero, ano, autor_id) VALUES (?, ?, ?, ?)",
                       ("A Hora da Estrela", "Drama", 1977, clarice_id))
        hora_id = cursor.lastrowid
        
        cursor.execute("INSERT INTO livros (titulo, genero, ano, autor_id) VALUES (?, ?, ?, ?)",
                       ("1984", "Distopia", 1949, orwell_id))
        orwell_1984_id = cursor.lastrowid
        
        # Avaliações padrão
        cursor.execute("INSERT INTO avaliacoes (usuario_id, livro_id, nota, comentario, data_avaliacao) VALUES (?, ?, ?, ?, ?)",
                       (1, dom_casmurro_id, 5, "Uma obra-prima da literatura brasileira! Capitu e Bentinho continuam intrigando gerações.", "2026-05-28 10:00:00"))
        cursor.execute("INSERT INTO avaliacoes (usuario_id, livro_id, nota, comentario, data_avaliacao) VALUES (?, ?, ?, ?, ?)",
                       (2, hora_id, 4, "Um livro curto, porém muito intenso e poético sobre a invisibilidade social.", "2026-05-28 11:30:00"))
        cursor.execute("INSERT INTO avaliacoes (usuario_id, livro_id, nota, comentario, data_avaliacao) VALUES (?, ?, ?, ?, ?)",
                       (1, orwell_1984_id, 5, "Ficção distópica incrível que retrata com maestria o controle social totalitário.", "2026-05-28 12:45:00"))
        
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Banco de dados inicializado com sucesso!")
