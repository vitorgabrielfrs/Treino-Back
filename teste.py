from flask import Flask, session
import bcrypt
import uuid

app = Flask(__name__)
app.secret_key = "minha chave secreta"

senha = "minha_senha123"
senha_hash = bcrypt.hashpw(senha.encode('utf-8'), bcrypt.gensalt())

usuarios = [{
    "id": str(uuid.uuid4()),
    "nome": "Joao",
    "email": "joao@email.com",
    "senha_hash": senha_hash,
    "perfil": "admin"
}]

@app.route("/login")
def login_get():
    return render_template("login.html")
@app.route("/login", methods=["POST"])
def login_post():
    email = request.form.get("email")
    senha = request.form.get("senha")

    usuario = UsuarioRepository.buscar_por_email(email)
    if usuario and bcrypt.checkpw(senha.encode("utf-8"), usuario["senha"].encode):
        session["id_usuario"] = usuario["id"]
        session["perfil"] = usuario["perfil"]
        return f"Login realizado com sucesso! Bem-vindo(a), {usuario['nome']}"

    return "Email ou senha inválidos", 401
def login():
    session['id_usuario'] = usuarios[0]['id']
    session['perfil'] = usuarios[0]['perfil']
    return "Usuario logado com sucesso!"

@classmethod
def buscar_por_email(cls, email):
    usuarios = cls.carregar()
    for usuario in usuarios:
        if usuario["email"] == email:
            return usuario
        
        return None
@app.route("/verificar")
def verificar():
    if "id_usuario" in session:

        id_usuario_session = session['id_usuario']

    
    for usuario in usuarios:
        if usuario['id'] == id_usuario_session:
            return f"Usuário autenticado: {usuarios['nome']}"
    
    else:
        return "Usuário não autenticado"



if __name__ == '__main__':
    app.run(debug=True)