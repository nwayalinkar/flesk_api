import requests
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__, template_folder="my_pets")


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        selected_breed = request.form.get("breed").strip().lower()
        return redirect(url_for("show_breed", breed_name=selected_breed))
        
    url = "https://dog.ceo/api/breeds/image/random"
    response = requests.get(url).json()
    image_url = response.get("message")
    display_name = "Random Dog"
    if image_url:
        breed_raw = image_url.split("/")[4]
        display_name = " ".join(reversed(breed_raw.split("-"))).title()
    return render_template(
        "index.html", image_url=image_url, current_breed=display_name
    )
    
@app.route("/breed/<breed_name>")
def show_breed(breed_name):
    url = f"https://dog.ceo/api/breed/{breed_name}/images/random"
    response = requests.get(url).json()
    if response.get("status") == "success":
        image_url = response.get("message")
        display_name = breed_name.capitalize()
    else:
        image_url = None
        display_name = f"Breed '{breed_name}' not found!"

    return render_template(
        "index.html", image_url=image_url, current_breed=display_name
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)