from flask import Flask, render_template, request, jsonify
import osmnx as ox
import networkx as nx
from geopy.geocoders import Nominatim
import threading
import webview

app = Flask(__name__)

# ----------------------------
# Load Pune Road Network
# ----------------------------
print("Loading Pune road network... please wait (1-2 minutes first time)")
G = ox.graph_from_place("Pune, India", network_type="drive")
print("Pune road network loaded ✅")

# Initialize geocoder
geolocator = Nominatim(user_agent="pune_route_finder")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/find-route", methods=["POST"])
def find_route():
    data = request.get_json()
    source = data["source"]
    destination = data["destination"]

    try:
        # Convert place names to coordinates
        orig = geolocator.geocode(source + ", Pune, India")
        dest = geolocator.geocode(destination + ", Pune, India")

        if not orig or not dest:
            return jsonify({"error": "Invalid location name"}), 400

        # Find nearest nodes in OSM graph
        orig_node = ox.distance.nearest_nodes(G, orig.longitude, orig.latitude)
        dest_node = ox.distance.nearest_nodes(G, dest.longitude, dest.latitude)

        # Find shortest route
        route = nx.shortest_path(G, orig_node, dest_node, weight="length")
        distance = nx.shortest_path_length(G, orig_node, dest_node, weight="length") / 1000  # in km

        # Convert route nodes to coordinates for frontend
        route_coords = [(G.nodes[node]['y'], G.nodes[node]['x']) for node in route]

        return jsonify({"path": route_coords, "distance": round(distance, 2)})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ----------------------------
# Desktop app launcher
# ----------------------------
def start_flask():
    app.run(debug=False, use_reloader=False)

if __name__ == "__main__":
    threading.Thread(target=start_flask).start()
    webview.create_window("Pune Route Finder", "http://127.0.0.1:5000")
    webview.start()
