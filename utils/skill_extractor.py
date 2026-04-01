"""
skill_extractor.py
------------------
Extracts developer skills from GitHub repository metadata.
Sources: programming languages, repo topics, repo names, descriptions.
"""

import json
import os
import re
from collections import Counter
from typing import Optional



DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "skill_role_mapping.json")

with open(DATA_PATH, "r") as f:
    MAPPING = json.load(f)

SKILL_CATEGORIES: dict = MAPPING["skill_categories"]


SKILL_LOOKUP: dict[str, str] = {}
for cat, skills in SKILL_CATEGORIES.items():
    for s in skills:
        SKILL_LOOKUP[s.lower()] = s

# Extra keyword → canonical skill aliases not captured by categories
ALIASES: dict[str, str] = {
    "ml":           "Machine Learning",
    "ai":           "AI",
    "dl":           "Deep Learning",
    "cnn":          "Deep Learning",
    "rnn":          "Deep Learning",
    "llm":          "LLM / GenAI",
    "generative":   "LLM / GenAI",
    "langchain":    "LangChain",
    "openai":       "OpenAI",
    "gpt":          "LLM / GenAI",
    "bert":         "NLP",
    "nlp":          "NLP",
    "cv":           "Computer Vision",
    "detection":    "Computer Vision",
    "segmentation": "Computer Vision",
    "classification":"Machine Learning",
    "regression":   "Machine Learning",
    "clustering":   "Machine Learning",
    "api":          "REST",
    "restapi":      "REST",
    "rest-api":     "REST",
    "graphql":      "GraphQL",
    "microservice": "Microservices",
    "microservices":"Microservices",
    "serverless":   "Serverless",
    "scraping":     "Web Scraping",
    "webscraping":  "Web Scraping",
    "web-scraping": "Web Scraping",
    "automation":   "Automation",
    "cli":          "CLI Tools",
    "discord":      "Discord Bot",
    "discord-bot":  "Discord Bot",
    "telegram":     "Telegram Bot",
    "chatbot":      "Chatbot",
    "blockchain":   "Blockchain",
    "defi":         "DeFi",
    "nft":          "NFT",
    "smart-contract":"Smart Contracts",
    "iot":          "IoT",
    "embedded":     "Embedded",
    "arduino":      "Arduino",
    "raspberry":    "Raspberry Pi",
    "game":         "Game Development",
    "unity":        "Unity",
    "unreal":       "Unreal Engine",
    "data-science": "Data Science",
    "datascience":  "Data Science",
    "data-analysis":"Data Analysis",
    "visualization":"Data Visualization",
    "dashboard":    "Dashboard",
    "ci-cd":        "CI/CD",
    "cicd":         "CI/CD",
    "devops":       "DevOps",
    "infra":        "Infrastructure",
    "infrastructure":"Infrastructure",
    "monitoring":   "Monitoring",
    "testing":      "Testing",
    "unittest":     "Testing",
    "pytest":       "Testing",
}


def extract_skills(repos: list) -> list[str]:
    skill_counter: Counter = Counter()

    for repo in repos:
        if repo.get("fork", False):
            continue         
        lang = repo.get("language", "")
        if lang:
            canonical = _normalize_skill(lang)
            if canonical:
                skill_counter[canonical] += 3  

       
        for topic in repo.get("topics", []):
            canonical = _normalize_skill(topic)
            if canonical:
                skill_counter[canonical] += 2  

       
        name_tokens = _tokenize(repo.get("name", ""))
        for token in name_tokens:
            canonical = _normalize_skill(token)
            if canonical:
                skill_counter[canonical] += 1 
       
        desc_tokens = _tokenize(repo.get("description", ""))
        for token in desc_tokens:
            canonical = _normalize_skill(token)
            if canonical:
                skill_counter[canonical] += 1

    # Return skills sorted by frequency (most prominent first)
    return [skill for skill, _ in skill_counter.most_common()]


def categorize_skills(skills: list[str]) -> dict[str, list[str]]:

    categorized: dict[str, list[str]] = {cat: [] for cat in SKILL_CATEGORIES}
    categorized["Other"] = []

    for skill in skills:
        placed = False
        for category, cat_skills in SKILL_CATEGORIES.items():
            if skill in cat_skills:
                categorized[category].append(skill)
                placed = True
                break
        if not placed:
            categorized["Other"].append(skill)

  
    return {k: v for k, v in categorized.items() if v}


def get_primary_languages(repos: list, top_n: int = 5) -> list[tuple[str, int]]:
    lang_counter: Counter = Counter()
    for repo in repos:
        if not repo.get("fork", False) and repo.get("language"):
            lang_counter[repo["language"]] += 1
    return lang_counter.most_common(top_n)


def get_topic_frequency(repos: list) -> dict[str, int]:  
    topic_counter: Counter = Counter()
    for repo in repos:
        for topic in repo.get("topics", []):
            topic_counter[topic] += 1
    return dict(topic_counter.most_common(20))



def _normalize_skill(raw: str) -> Optional[str]:    
    if not raw:
        return None
    clean = raw.strip().lower()

    if clean in SKILL_LOOKUP:
        return SKILL_LOOKUP[clean]

    if clean in ALIASES:
        return ALIASES[clean]

    
    for key, canonical in SKILL_LOOKUP.items():
        if key in clean or clean in key:
            if len(clean) >= 3:  
                return canonical

    return None


def _tokenize(text: str) -> list[str]:    
    if not text:
        return []
    
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    tokens = re.split(r"[-_\s/.,]+", text.lower())
    return [t.strip() for t in tokens if len(t) >= 2]
