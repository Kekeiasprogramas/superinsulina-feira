import os
from flask import Flask, render_template

app = Flask(__name__, static_folder="static", template_folder="templates")

# Home -> index.html if exists, else go to jogos or superinsulina
@app.route("/")
def home():
    try:
        return render_template("index.html")
    except Exception:
        return render_template("jogo_superinsulina.html")

# Direct routes to games
@app.route("/jogo/superinsulina")
def jogo_superinsulina():
    return render_template("jogo_superinsulina.html")

# Optional: generic route for other templates if someone hits /<name>
@app.route("/<name>")
def any_page(name):
    # try to render a template by name
    t = f"{name}.html" if not name.endswith(".html") else name
    try:
        return render_template(t)
    except Exception:
        return "Página não encontrada", 404

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)