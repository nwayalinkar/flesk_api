import os
import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

DOG_API_BASE = "https://dog.ceo/api"
def fetch_from_api(endpoint):
    try:
        url = f"{DOG_API_BASE}/{endpoint}"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        if data.get("status") == "success":
            return {"success": True, "data": data.get("message")}
        else:
            return {"success": False, "error": "API returned an unsuccessful status."}

    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out. Please try again."}
    except requests.exceptions.HTTPError as err:
        if response.status_code == 404:
            return {"success": False, "error": "Breed or resource not found."}
        return {"success": False, "error": f"HTTP Error occurred: {err}"}
    except requests.exceptions.RequestException as err:
        return {"success": False, "error": f"Network error occurred: {err}"}

@app.route("/", methods=["GET"])
def index():
    query_breed = request.args.get("breed", "").strip().lower()

    if query_breed:
        endpoint = f"breed/{query_breed}/images/random"
        default_title = query_breed.capitalize()
    else:
        endpoint = "breeds/image/random"
        default_title = "Random Dog"

    api_result = fetch_from_api(endpoint)

    if api_result["success"]:
        image_url = api_result["data"]
        if not query_breed and image_url:
            raw = image_url.split("/")[4]
            display_name = " ".join(reversed(raw.split("-"))).title()
        else:
            display_name = default_title
        error_msg = None
    else:
        image_url = None
        display_name = "Error"
        error_msg = api_result["error"]

    return render_template(
        "index.html",
        image_url=image_url,
        current_breed=display_name,
        error_msg=error_msg,
    )

@app.route("/api/v1/breeds", methods=["GET"])

def list_all_breeds():
    limit = request.args.get("limit", type=int)

    api_result = fetch_from_api("breeds/list/all")

    if not api_result["success"]:
        return jsonify({"status": "error", "message": api_result["error"]}), 500

    raw_breeds = api_result["data"]
    breed_list = list(raw_breeds.keys())

    if limit and limit > 0:
        breed_list = breed_list[:limit]

    return jsonify({
        "status": "success",
        "total": len(breed_list),
        "breeds": breed_list,
    }), 200


@app.route("/api/v1/breed/<breed_name>", methods=["GET"])
def get_breed_detail(breed_name):
    
    clean_breed = breed_name.strip().lower()
    api_result = fetch_from_api(f"breed/{clean_breed}/images/random/3")

    if not api_result["success"]:
        return jsonify({
            "status": "error",
            "message": f"Breed '{breed_name}' not found or service unavailable.",
        }), 404

    return jsonify({
        "status": "success",
        "breed": clean_breed.capitalize(),
        "images": api_result["data"],
    }), 200

@app.errorhandler(404)
def page_not_found(e):
    return jsonify({"status": "error", "message": "Endpoint not found"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)