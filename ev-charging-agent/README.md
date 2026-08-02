# ⚡ VoltAssist — AI-Powered EV Charging Optimization Agent

> Built with **Python Flask** + **IBM watsonx.ai Granite 3.3 8B Instruct**

VoltAssist is a production-ready, AI-powered web application that helps electric vehicle owners
optimize charging schedules, monitor battery health, locate charging stations, analyze energy
consumption, and receive personalized EV advice — all powered by IBM watsonx.ai's Granite models.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🤖 **AI Chatbot** | Conversational interface powered by IBM Granite via watsonx.ai |
| 📊 **Charging Dashboard** | Real-time battery SoC, health, range, cost & CO₂ metrics |
| 🗺️ **Station Locator** | Nearby EV charging stations with AI recommendations |
| 🔋 **Battery Health Monitor** | AI-powered analysis of battery degradation & care tips |
| 📅 **Schedule Planner** | Off-peak optimized charging schedules with cost estimates |
| 📈 **Energy Insights** | Weekly/monthly consumption charts, cost breakdowns |
| 💰 **Cost Estimator** | Compare home vs. public vs. DCFC charging costs |
| 👤 **Profile Management** | Personalize vehicle, battery, charger & rate details |
| ⚙️ **Agent Config** | Editable AI instructions to customize agent behavior |

---

## 📁 Project Structure

```
ev-charging-agent/
├── app.py                      # Flask main application
├── requirements.txt            # Python dependencies
├── .env                        # Secrets (not in version control)
├── .env.sample                 # Example environment file
├── modules/
│   ├── __init__.py
│   ├── agent_instructions.py   # Editable AI agent instructions
│   └── watsonx_client.py       # IBM watsonx.ai Granite integration
├── templates/
│   ├── base.html               # Sidebar layout + Bootstrap base
│   ├── index.html              # Landing page with hero section
│   ├── dashboard.html          # Charging dashboard
│   ├── chatbot.html            # AI chatbot interface
│   ├── stations.html           # Station locator
│   ├── battery.html            # Battery health monitor
│   ├── schedule.html           # Schedule planner
│   ├── insights.html           # Energy consumption insights
│   ├── profile.html            # User profile management
│   ├── agent_config.html       # Agent instructions editor
│   └── error.html              # Error pages
├── static/
│   ├── css/style.css           # Custom styles
│   └── js/app.js               # Client-side JavaScript
└── README.md
```

---

## 🔧 Prerequisites

- Python 3.9+
- IBM Cloud account with watsonx.ai access
- IBM Cloud API Key (stored in `.env`)
- IBM watsonx.ai Project ID

---

## ⚙️ Setup & Installation

### 1. Clone / Navigate to project
```bash
cd ev-charging-agent
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
# Copy the sample and fill in your credentials
cp .env.sample .env
```

Edit `.env`:
```env
IBM_API_KEY=your_ibm_cloud_api_key
IBM_PROJECT_ID=your_project_id
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
FLASK_SECRET_KEY=your-random-secret-key
```

### 5. Run the application
```bash
python app.py
```

Open: **http://localhost:5000**

---

## 🧠 IBM watsonx.ai Configuration

| Parameter | Value |
|---|---|
| Model | `ibm/granite-3-3-8b-instruct` |
| Max Tokens | 1,024 |
| Temperature | 0.7 |
| Top-P | 0.9 |
| Top-K | 50 |
| Repetition Penalty | 1.1 |
| Endpoint | `https://us-south.ml.cloud.ibm.com` |

---

## ✏️ Customizing the AI Agent

The agent's behavior is fully configurable in [`modules/agent_instructions.py`](modules/agent_instructions.py).

You can also edit instructions at runtime via the **Agent Config** page (`/agent-config`) in the web UI.

### Key customization areas:
- **Identity & Role** — Change the agent's name and persona
- **Tone & Communication Style** — Adjust formality, verbosity, format
- **EV Expertise Areas** — Fine-tune domain knowledge rules
- **Safety Rules** — Add/remove safety guardrails
- **Response Formatting** — Control output structure and length

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/chat` | Send chat message to AI |
| `POST` | `/api/chat/clear` | Clear conversation history |
| `POST` | `/api/stations/search` | Search stations with AI rec |
| `POST` | `/api/battery/analyze` | AI battery health analysis |
| `POST` | `/api/schedule/generate` | Generate charging schedule |
| `POST` | `/api/insights/analyze` | AI energy analysis |
| `POST` | `/api/cost/estimate` | Charging cost estimation |
| `GET`  | `/api/agent/instructions` | Get current agent instructions |
| `POST` | `/api/agent/instructions` | Update agent instructions |

---

## 🐳 Docker Deployment

### Build and run:
```bash
docker build -t voltassist .
docker run -p 5000:5000 --env-file .env voltassist
```

---

## ☁️ IBM Cloud Code Engine Deployment

```bash
# Install IBM Cloud CLI + Code Engine plugin
ibmcloud login --apikey $IBM_API_KEY
ibmcloud ce project create --name voltassist

# Deploy from container
ibmcloud ce app create \
  --name voltassist \
  --image <your-registry>/voltassist:latest \
  --port 5000 \
  --env-from-secret voltassist-secrets \
  --min-scale 1 --max-scale 3
```

---

## 🔒 Security Notes

- **Never commit `.env`** to version control (it's in `.gitignore`)
- Use IBM Cloud Secrets Manager for production credentials
- Set `FLASK_DEBUG=False` in production
- Use HTTPS in production (add `gunicorn` + `nginx` or IBM Cloud HTTPS termination)

---

## 🚀 Production with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `flask` | Web framework |
| `flask-session` | Server-side session management |
| `python-dotenv` | Environment variable loading |
| `ibm-watsonx-ai` | IBM watsonx.ai SDK |
| `requests` | HTTP client |
| `gunicorn` | Production WSGI server |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit changes: `git commit -m 'Add feature'`
4. Push: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — See [LICENSE](LICENSE) for details.

---

*Built with ❤️ using IBM watsonx.ai Granite models*
