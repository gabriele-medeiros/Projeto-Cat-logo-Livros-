# Trabalho Prático de Programação - Atena Library

Este projeto consiste em um **Catálogo de Biblioteca Online** desenvolvido como trabalho prático para a disciplina de programação. A aplicação foi construída utilizando a linguagem Python com o micro-framework **Flask**, persistência de dados em **SQLite** e interface web limpa e responsiva utilizando **HTML5 e CSS3** puros (sem frameworks de terceiros).

---

## 👥 Dados da Desenvolvedora

* **Nome Completo:** Gabriele Soares Medeiros
* **Matrícula:** 2840482323029

---

## 🎯 Tema e Objetivo do Projeto

O **Atena Library** tem como objetivo fornecer um ambiente interativo para o cadastro, pesquisa e avaliação de livros e autores. A aplicação foca na integridade relacional, no controle seguro de acesso por meio de autenticação de CPF, na facilidade de exportação de backups de dados compactados em ZIP e na capacidade de importar dados de catálogos externos a partir de requisições HTTP da web.

---

## 🛠️ Tecnologias Utilizadas

* **Backend:** Python 3.14 + Flask (3.0.2)
* **Banco de Dados:** SQLite (com suporte a chaves estrangeiras em cascata)
* **Frontend:** HTML5, CSS3, JavaScript nativo e ícones do FontAwesome
* **Bibliotecas Auxiliares:**
  * `requests`: para consumo de APIs JSON externas via HTTP.
  * `zipfile` & `io`: para geração em tempo de execução de arquivos ZIP compactados.
  * `hashlib`: para criptografia (hashing SHA-256) das senhas dos usuários.

---

## 📐 Estrutura do Banco de Dados

A persistência de dados utiliza **5 tabelas** relacionais no SQLite com ações em cascata (`ON DELETE CASCADE`):

1. **`usuarios`**: Registra as credenciais de leitores/membros.
   * `id` (Chave Primária), `cpf` (Único), `nome`, `senha` (Hash SHA-256).
2. **`autores`**: Cadastro de escritores de livros.
   * `id` (Chave Primária), `nome`, `biografia`, `data_nascimento`.
3. **`livros`**: Livros associados aos autores cadastrados.
   * `id` (Chave Primária), `titulo`, `genero`, `ano`, `autor_id` (Chave Estrangeira apontando para `autores`).
4. **`avaliacoes`**: Resenhas críticas e notas criadas por membros autenticados sobre as obras.
   * `id` (Chave Primária), `usuario_id` (FK), `livro_id` (FK), `nota` (1 a 5 estrelas), `comentario`, `data_avaliacao`.
5. **`dados_importados`**: Armazena dados obtidos dinamicamente de arquivos JSON externos via requisição HTTP.
   * `id` (Chave Primária), `titulo`, `autor`, `categoria`, `url_origem`, `data_importacao`.

---

## 🖥️ Interfaces Gráficas Implementadas (11 UIs)

O projeto cumpre o requisito de conter pelo menos 10 interfaces de usuário (UIs):

1. **Login (`/login`)**: Acesso restrito usando CPF (com máscara automática) e senha.
2. **Cadastro (`/register`)**: Cadastro de novos membros com validações básicas.
3. **Menu Principal / Dashboard (`/dashboard`)**: Painel central exibindo métricas do acervo e links rápidos.
4. **Sobre (`/sobre`)**: Tela detalhando os dados do projeto e a identificação do desenvolvedor.
5. **Lista de Autores (`/autores`)**: Tabela exibindo escritores, contendo busca por nome e exclusão.
6. **Formulário de Autores (`/autores/adicionar` ou `/autores/editar/<id>`)**: Criação e atualização de autores.
7. **Lista de Livros (`/livros`)**: Exibição em grid dos livros, com média de avaliações, filtro por gênero e busca.
8. **Formulário de Livros (`/livros/adicionar` ou `/livros/editar/<id>`)**: Criação e edição de livros associados a autores.
9. **Lista de Avaliações (`/avaliacoes`)**: Tabela contendo resenhas críticas e notas por estrelas.
10. **Formulário de Avaliações (`/livros/<id>/avaliar` ou `/avaliacoes/editar/<id>`)**: Escrita ou edição de resenhas críticas.
11. **Painel de Ferramentas (`/ferramentas`)**: Painel de importação web e exportação em ZIP/JSON, exibindo a tabela dos registros importados via HTTP.

---

## ⚙️ Como Executar a Aplicação Localmente

### Pré-requisitos
Certifique-se de possuir o Python instalado no seu computador.

### Passo 1: Instalar dependências
Abra o terminal (Command Prompt ou PowerShell) na pasta raiz do projeto e execute:
```bash
pip install -r requirements.txt
```

### Passo 2: Inicializar o Banco de Dados (Opcional)
O projeto já acompanha o arquivo `library.db` previamente configurado e semeado com dados. Se desejar resetar o banco de dados e recriar as tabelas limpas com os dados iniciais padrão, execute:
```bash
python database.py
```

### Passo 3: Iniciar o Servidor Flask
Inicie o servidor de desenvolvimento executando:
```bash
python app.py
```
A aplicação estará disponível no endereço: **http://localhost:5000**

---

## 🔑 Credenciais para Acesso Rápido (Seeding)

Para facilitar a correção do trabalho, a base de dados já possui perfis previamente configurados:

* **Conta Administrativa:**
  * **CPF:** `000.000.000-00`
  * **Senha:** `123456`
* **Conta de Aluna:**
  * **CPF:** `111.111.111-11`
  * **Senha:** `123456`
* **Conta de Teste do Usuário:**
  * **CPF:** `931.673.970-55`
  * **Senha:** `123456`
