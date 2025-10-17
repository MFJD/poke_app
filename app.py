from flask import Flask, render_template, request
import requests

app = Flask(__name__)

POKEAPI_URL = "https://pokeapi.co/api/v2/pokemon/"
TYPE_URL = "https://pokeapi.co/api/v2/type/"

# --- Fonction utilitaire ---
def get_pokemon_data(name_or_id):
    response = requests.get(f"{POKEAPI_URL}{name_or_id.lower()}")
    if response.status_code != 200:
        return None
    data = response.json()
    stats = {s["stat"]["name"]: s["base_stat"] for s in data["stats"]}
    types = [t["type"]["name"] for t in data["types"]]
    
    return {
        "name": data["name"],
        "id": data["id"],
        "stats": stats,
        "types": types,
        "sprite": data["sprites"]["front_default"]
    }

# --- Route principale ---
@app.route("/")
def index():
    return render_template("index.html")

# --- Q1: Statistiques d’un Pokémon ---
@app.route("/pokemon", methods=["GET", "POST"])
def pokemon():
    pokemon_data = None
    if request.method == "POST":
        name = request.form["name"]
        pokemon_data = get_pokemon_data(name)
    return render_template("pokemon.html", pokemon=pokemon_data)

# --- Q2: Comparaison de deux Pokémon ---
@app.route("/compare", methods=["GET", "POST"])
def compare():
    result = None
    if request.method == "POST":
        p1 = get_pokemon_data(request.form["pokemon1"])
        p2 = get_pokemon_data(request.form["pokemon2"])
        if p1 and p2:
            stronger_hp = p1["name"] if p1["stats"]["hp"] > p2["stats"]["hp"] else p2["name"]
            stronger_attack = p1["name"] if p1["stats"]["attack"] > p2["stats"]["attack"] else p2["name"]
            result = {
                "p1": p1,
                "p2": p2,
                "stronger_hp": stronger_hp,
                "stronger_attack": stronger_attack
            }
    return render_template("compare.html", result=result)

# --- Q3: Type Pokémon ---
@app.route("/type", methods=["GET", "POST"])
def type_info():
    info = None
    if request.method == "POST":
        type_name = request.form["type"]
        response = requests.get(f"{TYPE_URL}{type_name.lower()}")
        if response.status_code == 200:
            data = response.json()
            pokemons = [p["pokemon"]["name"] for p in data["pokemon"]]
            hp_list = []
            for name in pokemons[:30]:  # pour éviter les requêtes trop longues
                p_data = get_pokemon_data(name)
                if p_data:
                    hp_list.append(p_data["stats"]["hp"])
            avg_hp = sum(hp_list)/len(hp_list) if hp_list else 0
            info = {"type": type_name, "count": len(pokemons), "avg_hp": round(avg_hp, 2)}
    return render_template("type.html", info=info)

# --- Combat Pokémon ---
@app.route("/battle", methods=["GET", "POST"])
def battle():
    result = None
    if request.method == "POST":
        p1 = get_pokemon_data(request.form["pokemon1"])
        p2 = get_pokemon_data(request.form["pokemon2"])
        if p1 and p2:
            dmg1 = (p1["stats"]["attack"] * 5) - p2["stats"]["defense"] * 2
            dmg2 = (p2["stats"]["attack"] * 5) - p1["stats"]["defense"] * 2
            winner = p1["name"] if dmg1 > dmg2 else p2["name"]
            result = {"p1": p1, "p2": p2, "winner": winner, "dmg1": dmg1, "dmg2": dmg2}
    return render_template("battle.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)
