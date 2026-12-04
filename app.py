# chat em tempo real com login e senha
import os
from dotenv import load_dotenv
import sqlite3 as sq
from flask import Flask, redirect, render_template, session, request, url_for, jsonify

load_dotenv("senha.env")
secret_key = os.getenv("SECRET_KEY")

app = Flask(__name__)
app.secret_key = secret_key


@app.route("/", methods=["GET", "POST"])
def index():
    texto = session.pop("sucesso", "")
    texto2 = session.pop("error", "")
    return render_template("index.html", texto=texto, texto2=texto2)


@app.route("/gerar_usr", methods=["POST"])
def gerar_usr():
    usr = request.form.get("usr")
    senha = request.form.get("senha")
    if usr and senha:
        con = sq.connect("usr")
        cur = con.cursor()
        cur.execute("SELECT user FROM users")
        existing_users = cur.fetchall()
        if (usr,) in existing_users:
            con.close()
            session["error"] = "Usuário já existe"
            return redirect("/")
        else:
            cur.execute("INSERT INTO users (senha, user) VALUES (?, ?)", (senha, usr))
            con.commit()
            con.close()
            session["sucesso"] = "Usuário criado com sucesso"
        return redirect("/")
    return redirect("/")


@app.route("/entrar", methods=["POST"])
def entrar():
    usr = request.form.get("usr")
    senha = request.form.get("senha")
    if usr and senha:
        con = sq.connect("usr")
        cur = con.cursor()
        cur.execute("SELECT user FROM users WHERE user=? AND senha=?", (usr, senha))
        user = cur.fetchone()
        con.close()
        if user:
            session["user"] = user[0]
            return redirect(url_for("user", usuario=user[0]))
        else:
            session["error"] = "Nome de usuário ou senha incorretos"
            return redirect("/")
    return redirect("/")


@app.route("/user", methods=["GET"])
def user():
    usuario = session.get("user")
    usuario_url = request.args.get("usuario")

    if not usuario or usuario != usuario_url:
        session["error"] = "Acesso não autorizado"
        return redirect("/")

    con = sq.connect("usr")
    cur = con.cursor()
    cur.execute("SELECT usuario, menssagem FROM mural ORDER BY id DESC")
    mensagens = cur.fetchall()
    con.close()

    return render_template("user.html", usuario=usuario, mensagens=mensagens)


@app.route("/mensagens_json", methods=["GET"])
def mensagens_json():
    usuario = session.get("user")
    usuario_url = request.args.get("usuario")

    if not usuario or usuario != usuario_url:
        return jsonify({"erro": "Acesso não autorizado"}), 401

    con = sq.connect("usr")
    cur = con.cursor()
    cur.execute("SELECT id, usuario, menssagem FROM mural ORDER BY id DESC")
    linhas = cur.fetchall()
    con.close()

    dados = [
        {"id": linha[0], "usuario": linha[1], "menssagem": linha[2]}
        for linha in linhas
    ]
    return jsonify({"mensagens": dados})


@app.route("/deletar", methods=["POST"])
def delete_usr():
    alvo = session.pop("user", "")
    if alvo:
        con = sq.connect("usr")
        cur = con.cursor()
        cur.execute("DELETE FROM users WHERE user=?", (alvo,))
        con.commit()
        con.close()
    return redirect("/")


@app.route("/enviar_MSG", methods=["POST"])
def enviar_MSG():
    msg = request.form.get("msg")
    usuario = session.get("user")

    if not usuario:
        session["error"] = "Acesso não autorizado"
        return redirect("/")

    if msg:
        con = sq.connect("usr")
        cur = con.cursor()
        cur.execute("INSERT INTO mural (usuario, menssagem) VALUES (?, ?)", (usuario, msg))
        con.commit()
        con.close()

    return redirect(url_for("user", usuario=usuario))


if __name__ == "__main__":
    app.run(debug=True)