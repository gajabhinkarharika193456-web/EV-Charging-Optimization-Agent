"""
EV Charging Optimization Agent — Main Flask Application
IBM watsonx.ai powered with Granite models
"""

import os
import json
from datetime import datetime
from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for,
    flash,
)
from dotenv import load_dotenv
from modules.watsonx_client import (
    chat_with_agent,
    generate_charging_schedule,
    analyze_battery_health,
    estimate_charging_cost,
)
from modules.agent_instructions import get_instructions, update_instructions

# ── Load environment variables ───────────────────────────────────────────────
load_dotenv()

# ── Flask app factory ─────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "ev-default-secret-2024")

# ── Default user profile ──────────────────────────────────────────────────────
DEFAULT_PROFILE = {
    "name": "EV Owner",
    "email": "owner@example.com",
    "vehicle": "Tesla Model 3",
    "battery_capacity": 75,
    "daily_mileage": 40,
    "home_charger": "Level 2 (7.2 kW)",
    "electricity_rate": 0.12,
    "location": "San Francisco, CA",
    "target_soc": 80,
    "preferred_charging": "Off-peak (10 PM – 6 AM)",
}

# ── Sample charging stations data ─────────────────────────────────────────────
SAMPLE_STATIONS = [
    {
        "id": 1,
        "name": "GreenCharge Hub – Downtown",
        "address": "123 Market St, San Francisco, CA",
        "distance": "0.8 mi",
        "type": "DC Fast Charge",
        "power": "150 kW",
        "available": 3,
        "total": 6,
        "price": "$0.35/kWh",
        "amenities": ["Restrooms", "Coffee Shop", "WiFi"],
        "network": "Electrify America",
        "rating": 4.5,
    },
    {
        "id": 2,
        "name": "ChargePoint Station – Union Square",
        "address": "450 Post St, San Francisco, CA",
        "distance": "1.2 mi",
        "type": "Level 2",
        "power": "7.2 kW",
        "available": 8,
        "total": 10,
        "price": "$0.25/kWh",
        "amenities": ["Parking Garage", "Shopping", "Restaurants"],
        "network": "ChargePoint",
        "rating": 4.2,
    },
    {
        "id": 3,
        "name": "Tesla Supercharger – SoMa",
        "address": "88 Howard St, San Francisco, CA",
        "distance": "1.5 mi",
        "type": "DC Fast Charge",
        "power": "250 kW",
        "available": 10,
        "total": 16,
        "price": "$0.28/kWh",
        "amenities": ["Restrooms", "Nearby Dining", "Security Cameras"],
        "network": "Tesla",
        "rating": 4.8,
    },
    {
        "id": 4,
        "name": "EVgo Fast Charger – Mission Bay",
        "address": "1600 Owens St, San Francisco, CA",
        "distance": "2.1 mi",
        "type": "DC Fast Charge",
        "power": "100 kW",
        "available": 2,
        "total": 4,
        "price": "$0.32/kWh",
        "amenities": ["Shopping Center", "Restrooms"],
        "network": "EVgo",
        "rating": 4.0,
    },
    {
        "id": 5,
        "name": "Blink Level 2 – Castro District",
        "address": "2300 Market St, San Francisco, CA",
        "distance": "2.8 mi",
        "type": "Level 2",
        "power": "6.2 kW",
        "available": 4,
        "total": 6,
        "price": "$0.22/kWh",
        "amenities": ["Street Parking", "Nearby Cafes"],
        "network": "Blink",
        "rating": 3.8,
    },
]

# ── Dashboard metrics (simulated live data) ───────────────────────────────────
def get_dashboard_data(profile: dict) -> dict:
    """Return simulated real-time dashboard metrics."""
    return {
        "battery_soc": 67,
        "battery_health": 94,
        "estimated_range": 187,
        "battery_temp": 24,
        "charge_cycles": 312,
        "last_charge": "Yesterday, 11:45 PM",
        "last_charge_cost": 3.24,
        "last_charge_kwh": 27.0,
        "monthly_cost": 38.76,
        "monthly_kwh": 323.0,
        "co2_saved": 145.8,  # kg
        "trees_equivalent": 7,
        "home_rate": profile.get("electricity_rate", 0.12),
        "next_schedule": "Tonight 10:00 PM → 80%",
        "vehicle": profile.get("vehicle", "Electric Vehicle"),
        "charging_status": "Not Charging",
        "connector_type": "CCS2 / J1772",
        "software_version": "2024.42.3",
    }


def get_energy_insights() -> dict:
    """Return simulated energy consumption insights."""
    return {
        "weekly_data": {
            "labels": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            "kwh": [8.2, 12.5, 9.0, 15.3, 10.8, 22.1, 18.6],
            "cost": [0.98, 1.50, 1.08, 1.84, 1.30, 2.65, 2.23],
        },
        "monthly_data": {
            "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
            "kwh": [280, 260, 310, 290, 320, 350, 380, 370, 330, 300, 275, 290],
            "cost": [33.6, 31.2, 37.2, 34.8, 38.4, 42.0, 45.6, 44.4, 39.6, 36.0, 33.0, 34.8],
        },
        "charging_breakdown": {
            "home_offpeak": 68,
            "home_peak": 12,
            "public_l2": 12,
            "dcfc": 8,
        },
        "efficiency_score": 87,
        "avg_efficiency": "4.2 miles/kWh",
        "best_day": "Wednesday",
        "peak_usage_hour": "11:00 PM",
        "carbon_intensity": "85 g CO₂/kWh (Grid Mix)",
    }


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Landing / home page."""
    profile = session.get("user_profile", DEFAULT_PROFILE)
    return render_template("index.html", profile=profile)


@app.route("/dashboard")
def dashboard():
    """Main charging dashboard with live metrics."""
    profile = session.get("user_profile", DEFAULT_PROFILE)
    data = get_dashboard_data(profile)
    return render_template("dashboard.html", profile=profile, data=data)


@app.route("/chatbot")
def chatbot():
    """AI chatbot interface."""
    profile = session.get("user_profile", DEFAULT_PROFILE)
    if "chat_history" not in session:
        session["chat_history"] = []
    return render_template("chatbot.html", profile=profile, history=session["chat_history"])


@app.route("/api/chat", methods=["POST"])
def api_chat():
    """API endpoint for AI chat messages."""
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"success": False, "response": "Please enter a message."}), 400

    profile = session.get("user_profile", DEFAULT_PROFILE)
    history = session.get("chat_history", [])

    result = chat_with_agent(user_message, history, profile)

    if result["success"]:
        session["chat_history"] = result["history"]
        session.modified = True

    return jsonify(
        {
            "success": result["success"],
            "response": result["response"],
            "timestamp": datetime.now().strftime("%I:%M %p"),
        }
    )


@app.route("/api/chat/clear", methods=["POST"])
def clear_chat():
    """Clear chat history."""
    session["chat_history"] = []
    session.modified = True
    return jsonify({"success": True, "message": "Chat history cleared."})


@app.route("/stations")
def stations():
    """Charging station locator page."""
    profile = session.get("user_profile", DEFAULT_PROFILE)
    return render_template(
        "stations.html", profile=profile, stations=SAMPLE_STATIONS
    )


@app.route("/api/stations/search", methods=["POST"])
def search_stations():
    """Search and get AI recommendations for nearby charging stations."""
    data = request.get_json()
    location = data.get("location", "current location")
    filter_type = data.get("type", "all")

    filtered = SAMPLE_STATIONS
    if filter_type != "all":
        filtered = [s for s in SAMPLE_STATIONS if filter_type.lower() in s["type"].lower()]

    profile = session.get("user_profile", DEFAULT_PROFILE)
    prompt = f"""
The user is looking for EV charging stations near {location}.
Filter: {filter_type} chargers.
Available stations: {json.dumps(filtered, indent=2)}

Based on the user's vehicle ({profile.get('vehicle', 'EV')}) and typical usage,
recommend the best 2-3 stations with specific reasons why each is suitable.
Include estimated charging time and cost.
"""
    result = chat_with_agent(prompt, [], profile)

    return jsonify(
        {
            "success": True,
            "stations": filtered,
            "ai_recommendation": result.get("response", ""),
        }
    )


@app.route("/battery")
def battery():
    """Battery health monitoring page."""
    profile = session.get("user_profile", DEFAULT_PROFILE)
    data = get_dashboard_data(profile)
    return render_template("battery.html", profile=profile, data=data)


@app.route("/api/battery/analyze", methods=["POST"])
def analyze_battery():
    """AI battery health analysis endpoint."""
    data = request.get_json()
    profile = session.get("user_profile", DEFAULT_PROFILE)
    result = analyze_battery_health(data, profile)
    return jsonify(result)


@app.route("/schedule")
def schedule():
    """Charging schedule planner page."""
    profile = session.get("user_profile", DEFAULT_PROFILE)
    return render_template("schedule.html", profile=profile)


@app.route("/api/schedule/generate", methods=["POST"])
def generate_schedule():
    """AI charging schedule generation endpoint."""
    data = request.get_json()
    profile = session.get("user_profile", DEFAULT_PROFILE)

    # Merge profile defaults with form data
    params = {
        "current_soc": data.get("current_soc", 50),
        "target_soc": data.get("target_soc", profile.get("target_soc", 80)),
        "departure_time": data.get("departure_time", "08:00 AM"),
        "vehicle": profile.get("vehicle", "Electric Vehicle"),
        "battery_capacity": profile.get("battery_capacity", 75),
        "charger_type": profile.get("home_charger", "Level 2 (7.2 kW)"),
        "electricity_rate": profile.get("electricity_rate", 0.12),
        "charging_window": data.get("charging_window", "Off-peak (10 PM – 6 AM)"),
    }

    result = generate_charging_schedule(params, profile)
    return jsonify(result)


@app.route("/insights")
def insights():
    """Energy consumption insights page."""
    profile = session.get("user_profile", DEFAULT_PROFILE)
    energy_data = get_energy_insights()
    return render_template("insights.html", profile=profile, energy_data=energy_data)


@app.route("/api/insights/analyze", methods=["POST"])
def analyze_insights():
    """AI energy insights analysis endpoint."""
    data = request.get_json()
    profile = session.get("user_profile", DEFAULT_PROFILE)
    energy = get_energy_insights()

    prompt = f"""
Analyze this EV energy consumption data for {profile.get('vehicle', 'an electric vehicle')}:
- Monthly Average: {sum(energy['monthly_data']['kwh']) / 12:.0f} kWh
- Monthly Average Cost: ${sum(energy['monthly_data']['cost']) / 12:.2f}
- Charging Breakdown: {json.dumps(energy['charging_breakdown'])}%
- Efficiency Score: {energy['efficiency_score']}/100
- Average Efficiency: {energy['avg_efficiency']}
- Analysis period: {data.get('period', 'Last 30 days')}

Provide:
1. Consumption trend analysis
2. Cost optimization opportunities  
3. Efficiency improvement tips
4. Comparison with typical EV benchmarks
5. Eco-impact summary
"""
    result = chat_with_agent(prompt, [], profile)
    return jsonify(result)


@app.route("/api/cost/estimate", methods=["POST"])
def cost_estimate():
    """AI charging cost estimation endpoint."""
    data = request.get_json()
    profile = session.get("user_profile", DEFAULT_PROFILE)

    params = {
        "energy_kwh": data.get("energy_kwh", 30),
        "home_rate": profile.get("electricity_rate", 0.12),
        "public_l2_rate": data.get("public_l2_rate", 0.25),
        "dcfc_rate": data.get("dcfc_rate", 0.35),
        "offpeak_rate": data.get("offpeak_rate", 0.08),
    }

    result = estimate_charging_cost(params)
    return jsonify(result)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    """User profile management page."""
    current_profile = session.get("user_profile", DEFAULT_PROFILE.copy())

    if request.method == "POST":
        form_data = request.form.to_dict()

        # Type coercions
        for float_field in ["battery_capacity", "daily_mileage", "electricity_rate", "target_soc"]:
            if float_field in form_data:
                try:
                    form_data[float_field] = float(form_data[float_field])
                except ValueError:
                    pass

        current_profile.update(form_data)
        session["user_profile"] = current_profile
        session.modified = True
        flash("Profile updated successfully!", "success")
        return redirect(url_for("profile"))

    return render_template("profile.html", profile=current_profile)


@app.route("/agent-config", methods=["GET", "POST"])
def agent_config():
    """Agent instructions configuration page."""
    if request.method == "POST":
        new_instructions = request.form.get("instructions", "")
        if new_instructions.strip():
            update_instructions(new_instructions)
            flash("Agent instructions updated successfully!", "success")
        else:
            flash("Instructions cannot be empty.", "danger")
        return redirect(url_for("agent_config"))

    current_profile      = session.get("user_profile", DEFAULT_PROFILE)
    current_instructions = get_instructions()
    return render_template("agent_config.html", instructions=current_instructions, profile=current_profile)


@app.route("/api/agent/instructions", methods=["GET"])
def get_agent_instructions():
    """API to get current agent instructions."""
    return jsonify({"instructions": get_instructions()})


@app.route("/api/agent/instructions", methods=["POST"])
def update_agent_instructions():
    """API to update agent instructions."""
    data = request.get_json()
    new_instructions = data.get("instructions", "")
    if not new_instructions.strip():
        return jsonify({"success": False, "error": "Instructions cannot be empty."}), 400
    updated = update_instructions(new_instructions)
    return jsonify({"success": True, "instructions": updated})


# ── Error handlers ────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, message="Internal server error."), 500


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.getenv("APP_PORT", 5000))
    host = os.getenv("APP_HOST", "0.0.0.0")
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    print(f"\n🔋 EV Charging Optimization Agent starting on http://{host}:{port}\n")
    app.run(host=host, port=port, debug=debug)
