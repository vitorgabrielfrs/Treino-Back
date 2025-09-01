from flask import Flask, render_template, request, jsonify
import json
import os
import uuid
import bcrypt

# ---------- Flask ----------
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "minha_chave_secreta")

# ---------- Domínio ----------
class Usuario:
    def __init__(self, nome, cpf, idade, email, senha, perfil="usuario", id=None):
        self.id = id or str(uuid.uuid4())
        self.nome = nome
        self.cpf = cpf
        self.idade = idade
        self.email = email
        # sempre salva a senha como hash
        self.senha = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        self.perfil = perfil

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "cpf": self.cpf,
            "idade": self.idade,
            "email": self.email,
            "senha": self.senha,
            "perfil": self.perfil,
        }


# ---------- Repositório ----------
class UsuarioRepository:
    ARQUIVO = "usuarios.json"

    @classmethod
    def _ler_arquivo(cls):
        if not os.path.exists(cls.ARQUIVO):
            return []
        try:
            with open(cls.ARQUIVO, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                return []
        except json.JSONDecodeError:
            # Se o arquivo estiver corrompido, começamos vazio
            return []

    @classmethod
    def carregar(cls):
        return cls._ler_arquivo()

    @classmethod
    def salvar(cls, usuarios):
        with open(cls.ARQUIVO, "w", encoding="utf-8") as f:
            json.dump(usuarios, f, ensure_ascii=False, indent=4)

    @classmethod
    def _existe_email(cls, email, ignorar_id=None):
        for u in cls.carregar():
            if u["email"] == email and u["id"] != ignorar_id:
                return True
        return False

    @classmethod
    def _existe_cpf(cls, cpf, ignorar_id=None):
        for u in cls.carregar():
            if u["cpf"] == cpf and u["id"] != ignorar_id:
                return True
        return False

    @classmethod
    def adicionar(cls, usuario: Usuario):
        usuarios = cls.carregar()
        if cls._existe_email(usuario.email):
            raise ValueError("E-mail já cadastrado.")
        if cls._existe_cpf(usuario.cpf):
            raise ValueError("CPF já cadastrado.")
        usuarios.append(usuario.to_dict())
        cls.salvar(usuarios)
        return usuario.to_dict()

    @classmethod
    def listar(cls):
        return cls.carregar()

    @classmethod
    def obter_por_id(cls, id):
        for u in cls.carregar():
            if u["id"] == id:
                return u
        return None

    @classmethod
    def deletar(cls, id):
        usuarios = cls.carregar()
        novos = [u for u in usuarios if u["id"] != id]
        if len(novos) == len(usuarios):
            return False
        cls.salvar(novos)
        return True

    @classmethod
    def atualizar(cls, id, dados):
        usuarios = cls.carregar()
        atualizado = None

        for idx, u in enumerate(usuarios):
            if u["id"] == id:
                # não permitimos mudar o id
                dados.pop("id", None)

                # valida duplicidade se email/cpf forem alterados
                if "email" in dados and dados["email"] != u.get("email"):
                    if cls._existe_email(dados["email"], ignorar_id=id):
                        raise ValueError("E-mail já cadastrado.")
                if "cpf" in dados and dados["cpf"] != u.get("cpf"):
                    if cls._existe_cpf(dados["cpf"], ignorar_id=id):
                        raise ValueError("CPF já cadastrado.")

                # se vier senha em texto, re-hash
                if "senha" in dados and dados["senha"]:
                    dados["senha"] = bcrypt.hashpw(
                        dados["senha"].encode("utf-8"), bcrypt.gensalt()
                    ).decode("utf-8")
                elif "senha" in dados and not dados["senha"]:
                    # se mandou senha vazia, não altera
                    dados.pop("senha", None)

                u.update(dados)
                usuarios[idx] = u
                cls.salvar(usuarios)
                atualizado = u
                break

        return atualizado


# ---------- Rotas ----------
@app.route("/")
def formulario():
    # precisa existir templates/form.html
    return render_template("form.html")


@app.route("/form-treino", methods=["POST"])
def cadastrar_usuario():
    nome = (request.form.get("nome") or "").strip()
    cpf = (request.form.get("cpf") or "").strip()
    idade = (request.form.get("idade") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    senha = request.form.get("senha") or ""
    perfil = (request.form.get("perfil") or "usuario").strip().lower()

    # validações simples
    campos_obrigatorios = {"nome": nome, "cpf": cpf, "idade": idade, "email": email, "senha": senha}
    faltantes = [k for k, v in campos_obrigatorios.items() if not v]
    if faltantes:
        return jsonify({"message": f"Campos obrigatórios ausentes: {', '.join(faltantes)}"}), 400

    try:
        usuario = Usuario(nome=nome, cpf=cpf, idade=idade, email=email, senha=senha, perfil=perfil)
        UsuarioRepository.adicionar(usuario)
    except ValueError as e:
        return jsonify({"message": str(e)}), 409

    return (
        "Usuário cadastrado com sucesso! "
        "<a href='/usuarios'>Ver lista</a>"
    )


@app.route("/usuarios", methods=["GET"])
def listar_usuarios():
    usuarios = UsuarioRepository.listar()
    # precisa existir templates/usuarios.html
    return render_template("usuarios.html", usuarios=usuarios)


@app.route("/usuario/<id>", methods=["GET"])
def obter_usuario(id):
    u = UsuarioRepository.obter_por_id(id)
    if not u:
        return jsonify({"message": "Usuário não encontrado"}), 404
    return jsonify(u)


@app.route("/usuario/<id>", methods=["DELETE"])
def excluir_usuario(id):
    if UsuarioRepository.deletar(id):
        return jsonify({"message": "Usuário excluído com sucesso"})
    return jsonify({"message": "Usuário não encontrado"}), 404


@app.route("/usuario/<id>", methods=["PUT", "PATCH"])
def atualizar_usuario(id):
    if not request.is_json:
        return jsonify({"message": "Corpo da requisição deve ser JSON"}), 400

    dados = request.get_json(silent=True) or {}
    if not isinstance(dados, dict):
        return jsonify({"message": "JSON inválido"}), 400

    try:
        usuario = UsuarioRepository.atualizar(id, dados)
    except ValueError as e:
        return jsonify({"message": str(e)}), 409

    if not usuario:
        return jsonify({"message": "Usuário não encontrado"}), 404

    return jsonify({"message": "Usuário atualizado com sucesso", "usuario": usuario})


# ---------- Execução ----------
if __name__ == "__main__":
    # debug=True apenas em desenvolvimento
    app.run(host='0.0.0.0', debug=False)
