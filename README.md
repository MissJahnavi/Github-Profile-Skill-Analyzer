# 🧬 GitHub Developer Skill Analyzer

> A professional **developer intelligence platform** that analyzes any GitHub profile and generates a complete skill report, career recommendations, and portfolio score.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 **Skill Extraction** | Detects skills from repo languages, topics, names, and descriptions |
| 🗂️ **Skill Categorization** | Groups skills into: Languages, ML/AI, Backend, Frontend, Cloud/DevOps, Tools |
| 🎯 **Role Recommendations** | Matches your stack against 12+ role definitions (ML Engineer, Backend Dev, etc.) |
| 📊 **Portfolio Score** | Composite 0–100 score based on quantity, quality, diversity, and community signal |
| 🏅 **Experience Level** | Predicts Beginner → Expert based on repos, stars, followers, and account age |
| 📦 **Repo Analysis** | Individual quality scores for every repository |
| 📈 **Interactive Charts** | Bar charts, radar chart, pie chart, scatter plot — all powered by Plotly |

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/your-username/github-skill-analyzer.git
cd github-skill-analyzer
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## 🔑 GitHub API Token (Recommended)

Without a token, GitHub limits you to **60 requests/hour**.  
With a token: **5,000 requests/hour**.

Generate a token at: [github.com/settings/tokens](https://github.com/settings/tokens)  
(Only `public_repo` read scope is needed.)

Paste the token in the **optional token field** in the UI.

---

## 🗂️ Project Structure

```
github-skill-analyzer/
│
├── app.py                        # Streamlit dashboard (main entry point)
│
├── utils/
│   ├── __init__.py
│   ├── github_api.py             # GitHub REST API client
│   ├── skill_extractor.py        # Skill detection & categorization engine
│   ├── repo_analyzer.py          # Repository quality scoring
│   └── role_predictor.py         # Experience level & career role predictor
│
├── data/
│   └── skill_role_mapping.json   # Skill categories & role definitions
│
├── requirements.txt
└── README.md
```

---

## 🏗️ Architecture

```
User Input (GitHub Username)
         │
         ▼
  github_api.py
  ┌─────────────────────────┐
  │ GET /users/{username}   │ → Profile data
  │ GET /users/{u}/repos    │ → Repository list
  └─────────────────────────┘
         │
         ▼
  skill_extractor.py
  ┌────────────────────────────────┐
  │ Extract from: languages,       │ → Detected skills list
  │ topics, repo names, desc       │ → Categorized skills dict
  └────────────────────────────────┘
         │
         ▼
  repo_analyzer.py
  ┌────────────────────────────────┐
  │ Score each repo (0–100)        │ → Scored repo list
  │ Compute portfolio metrics      │ → Portfolio score + insights
  └────────────────────────────────┘
         │
         ▼
  role_predictor.py
  ┌────────────────────────────────┐
  │ Predict experience level       │ → Level badge + explanation
  │ Match skills → roles           │ → Top role recommendations
  └────────────────────────────────┘
         │
         ▼
  app.py (Streamlit UI)
  → Renders full dashboard with charts and metrics
```

---

## 📐 Scoring Methodology

### Repository Quality Score (0–100)
| Signal | Weight |
|---|---|
| Stars (log scale) | 25% |
| Forks (log scale) | 15% |
| Recency (push date decay) | 20% |
| Has description | 10% |
| Has topics/tags | 10% |
| Has license | 8% |
| Not archived | 7% |
| Non-trivial size | 5% |

### Portfolio Score (0–100)
| Component | Max Points |
|---|---|
| Repository quantity (log scale) | 40 |
| Average repo quality | 30 |
| Skill diversity | 20 |
| Community signal (stars + forks) | 10 |

### Experience Level
Scored from account age, repo count, stars, followers, and documentation quality.  
Maps to: **Beginner** · **Intermediate** · **Advanced** · **Expert**

---

## 🛠️ Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io)
- **Charts**: [Plotly](https://plotly.com/python/)
- **Data**: [Pandas](https://pandas.pydata.org/) · [NumPy](https://numpy.org/)
- **API**: [GitHub REST API v3](https://docs.github.com/en/rest)
- **Language**: Python 3.9+

---

## 📄 License

MIT License — free to use, modify, and distribute.
