from flask import Flask, render_template, request, redirect, url_for, session, flash, Response
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import json, os, csv, io
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("AOL_SECRET_KEY", "dev-secret-change-me")

USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")

# ---------------- util de usuários ----------------
def load_users():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_users(data):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ---------------- auth helper ----------------
def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            flash("Faça login para acessar essa página.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper

@app.context_processor
def inject_globals():
    return dict(site_name="Adventure of Life", current_user=session.get("user"))

# ==================================================
#                     PÚBLICAS
# ==================================================

@app.route("/")
def index():
    return render_template("index.html")

# ... no bloco de rotas protegidas de jogos:
@app.route("/jogo/flapglic")
@login_required
def jogo_flapglic():
    return render_template("jogo_flapglic.html")


@app.route("/aprender")
def aprender():
    return render_template("aprender.html")

@app.route("/familia")
def familia():
    return render_template("familia.html")

@app.route("/semaforo")
def semaforo():
    return render_template("semaforo.html")

@app.route("/historia")
def historia():
    return render_template("historia.html")

@app.route("/rotulometro")
def rotulometro():
    return render_template("rotulometro.html")

# --- NOVAS PÁGINAS PÚBLICAS (A4 / extras) ---
@app.route("/passaporte")
def passaporte():
    return render_template("passaporte.html")

@app.route("/certificado")
def certificado():
    return render_template("certificado.html")

@app.route("/album")
def album():
    return render_template("album.html")

@app.route("/guia")
def guia():
    return render_template("guia_hipo_hiper.html")

# ==================================================
#                       AUTH
# ==================================================

@app.route("/auth/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = (request.form.get("username") or "").strip().lower()
        p = request.form.get("password") or ""
        users = load_users()
        if u in users and check_password_hash(users[u]["password"], p):
            session["user"] = u
            flash("Login realizado com sucesso!")
            return redirect(url_for("index"))
        flash("Usuário ou senha inválidos.")
    return render_template("login.html")

@app.route("/auth/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        u = (request.form.get("username") or "").strip().lower()
        p = request.form.get("password") or ""
        c = request.form.get("confirm") or ""
        q = (request.form.get("question") or "").strip()
        a = (request.form.get("answer") or "").strip()
        if not u or not p or not q or not a:
            flash("Preencha usuário, senha e a pergunta secreta.")
            return render_template("register.html")
        if p != c:
            flash("As senhas não conferem.")
            return render_template("register.html")
        users = load_users()
        if u in users:
            flash("Esse usuário já existe.")
            return render_template("register.html")
        users[u] = {"password": generate_password_hash(p), "q": q, "a": generate_password_hash(a.lower())}
        save_users(users)
        flash("Cadastro criado! Faça login.")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/auth/forgot", methods=["GET","POST"])
def forgot():
    if request.method == "POST":
        u = (request.form.get("username") or "").strip().lower()
        users = load_users()
        if u in users:
            session["reset_user"] = u
            return redirect(url_for("reset"))
        flash("Usuário não encontrado.")
    return render_template("forgot.html")

@app.route("/auth/reset", methods=["GET","POST"])
def reset():
    u = session.get("reset_user")
    if not u:
        flash("Primeiro informe o usuário.")
        return redirect(url_for("forgot"))
    users = load_users()
    user = users.get(u)
    if not user:
        flash("Usuário não encontrado.")
        return redirect(url_for("forgot"))
    question = user.get("q", "Pergunta secreta")

    if request.method == "POST":
        ans = (request.form.get("answer") or "").strip().lower()
        npw = request.form.get("newpass") or ""
        conf = request.form.get("confirm") or ""
        if not ans or not npw:
            flash("Responda e informe a nova senha.")
            return render_template("reset.html", question=question)
        if npw != conf:
            flash("As senhas não conferem.")
            return render_template("reset.html", question=question)
        if not check_password_hash(user.get("a",""), ans):
            flash("Resposta secreta incorreta.")
            return render_template("reset.html", question=question)
        user["password"] = generate_password_hash(npw)
        save_users(users)
        session.pop("reset_user", None)
        flash("Senha redefinida! Faça login.")
        return redirect(url_for("login"))
    return render_template("reset.html", question=question)

@app.route("/auth/logout")
def logout():
    session.clear()
    flash("Você saiu da conta.")
    return redirect(url_for("index"))

# ==================================================
#                     PROTEGIDAS
# ==================================================

@app.route("/jogos")
@login_required
def jogos():
    return render_template("jogos.html")

@app.route("/jogo/prato")
@login_required
def jogo_prato():
    return render_template("jogo_prato.html")

@app.route("/jogo/quiz")
@login_required
def jogo_quiz():
    return render_template("jogo_quiz.html")

@app.route("/jogo/caca")
@login_required
def jogo_caca():
    return render_template("jogo_caca.html")

@app.route("/jogo/superinsulina")
@login_required
def jogo_superinsulina():
    return render_template("jogo_superinsulina.html")

@app.route("/controle")
@login_required
def controle():
    return render_template("controle.html")

@app.route("/camera")
@login_required
def camera():
    return render_template("camera.html")

@app.route("/relatorio")
@login_required
def relatorio():
    today = datetime.now().strftime("%d/%m/%Y")
    return render_template("relatorio.html", today=today)

# ==================================================
#                  API: export CSV
# ==================================================
@app.route("/api/export", methods=["POST"])
@login_required
def api_export():
    try:
        data = request.get_json(silent=True) or {}
        logs = data.get("logs", [])
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n", delimiter=";")
        w.writerow(["Data","Humor","Tipo","Glicose (mg/dL)","Classificação","Observação"])

        def classify(tipo, v):
            v = float(v) if v not in (None,"") else 0.0
            if tipo == "jejum":
                if v < 70: return "Baixa"
                if v <= 99: return "Boa"
                if v <= 125: return "Média"
                return "Alta"
            else:
                if v < 70: return "Baixa"
                if v <= 139: return "Boa"
                if v <= 199: return "Média"
                return "Alta"

        for r in logs:
            tipostr = "Jejum" if r.get("tipo") == "jejum" else "Pós 2h"
            v = r.get("valor","")
            w.writerow([r.get("date",""), r.get("humor",""), tipostr, v,
                        classify(r.get("tipo","jejum"), v if v != "" else 0),
                        r.get("obs","")])

        csv_bytes = buf.getvalue().encode("utf-8-sig")
        filename = f"registros_{session['user']}.csv"
        return Response(csv_bytes,
                        headers={"Content-Disposition": f"attachment; filename={filename}"},
                        mimetype="text/csv")
    except Exception as e:
        return {"error": str(e)}, 400

# --------------------------------------------------
@app.route("/placeholder")
def placeholder():
    return render_template("placeholder.html",
                           titulo="Em desenvolvimento",
                           texto="Este conteúdo será lançado em breve.")

# ==================================================
if __name__ == "__main__":
    # Para testar em tablets na rede local, troque para host="0.0.0.0"
    app.run(host="127.0.0.1", port=5000, debug=True)
