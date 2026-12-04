#simulador de login e senha com flask e sqlite3
import os
from dotenv import load_dotenv
import sqlite3 as sq
from flask import Flask, redirect, render_template, session, request, url_for
load_dotenv("senha.env")
secret_key = os.getenv("SECRET_KEY")


app = Flask(__name__)
app.secret_key = secret_key

# esse projeto vai direto ao github ent n precisa de senha forte, mas se for pra produção, use uma senha forte e segura

@app.route("/", methods=["get", "post"])
def index():
    texto = session.pop("sucesso", "")
    texto2 = session.pop("error", "")
    return render_template("index.html", texto=texto, texto2=texto2)

    # apenas o iniciador do site

@app.route("/gerar_usr", methods=["post"])
def gerar_usr():
    usr = request.form.get("usr")
    senha = request.form.get("senha")
    if usr and senha:
        con = sq.connect("usr")
        cur = con.cursor()
        cur.execute("select user from users")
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

    # gera o usuario e senha no banco de dados, caso o usuario ja exista, ele retorna uma mensagem de erro

@app.route("/entrar", methods=["post"])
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
            session["error"] = "nome de usuario ou senha incorretos"
            return redirect("/")

    # verifica se o usuario e senha existem no banco de dados, caso existam, ele redireciona para a pagina do usuario, caso contrario, ele retorna uma mensagem de erro 

@app.route("/user", methods=["get"])
def user():
    usuario = session.pop("user", "")
    session["user2"] = usuario
    
    if not usuario:
        return redirect("/")
    return render_template("user.html", usuario=usuario)

# pagina do usuario, caso o usuario nao esteja logado, ele redireciona para a pagina inicial

@app.route("/deletar", methods=["post"])
def delete_usr():
    con = sq.connect("usr")
    cur = con.cursor()

    alvo = session.pop("user2", "")

    cur.execute("DELETE FROM users WHERE user=?", (alvo,))
    con.commit()
    con.close()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
