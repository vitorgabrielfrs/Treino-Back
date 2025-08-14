from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)

def carregar_usuarios():
    # Verifica se o arquivo 'usuarios.json' existe e carrega os dados
    try:
        if os.path.exists("usuarios.json"):
            with open("usuarios.json", "r", encoding="utf-8") as arquivo:
                return json.load(arquivo)
        else:
            return []  # Retorna uma lista vazia se o arquivo não existir
    except:
        return []  # Retorna uma lista vazia se ocorrer algum erro ao ler o arquivo
    
def salvar_usuario(usuario):
    # Carrega os usuários existentes
    usuarios = carregar_usuarios()

    try:
        # Adiciona o novo usuário à lista
        usuarios.append(usuario)

        # Salva a lista atualizada de usuários no arquivo 'usuarios.json'
        with open("usuarios.json", "w", encoding="utf-8") as arquivo:
            json.dump(usuarios, arquivo, indent=4)

        return True  # Retorna True se o salvamento for bem-sucedido
    except:
        return False  # Retorna False se ocorrer um erro ao salvar
    

@app.route("/")
def home():
    # Renderiza a página inicial com o formulário de cadastro
    return render_template("form.html")

@app.route("/form-treino", methods=["POST"])
def cadastrar_usuario():
    nome = request.form.get("nome")
    email = request.form.get("email")
    idade = request.form.get("idade")
    senha = request.form.get("senha")

    usuario = {
        "nome": nome,
        "email": email,
        "idade": idade,
        "senha": senha,
    }
    
    status = salvar_usuario(usuario)


    if status:
        return f"Usuário '{usuario['nome']}' cadastrado com sucesso!<br> Email: {usuario['email']}"
    else:
        return "Não foi possível cadastrar o usuário"

@app.route("/usuarios", methods=["GET"])
def listar_usuarios():
    usuarios = carregar_usuarios()
    return jsonify(usuarios[0]['senha'])  

if __name__ == '__main__':
    # Inicia o servidor Flask em modo de desenvolvimento
    app.run(debug=True)