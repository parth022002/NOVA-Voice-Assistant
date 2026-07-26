import json
import time
import os
from typing import List, Dict, Any

class MemoryGraphEngine:
    def __init__(self, storage_path: str = "engine/memory_data.json"):
        self.storage_path = storage_path
        self.nodes = []
        self.edges = []
        self.user_profile = {
            "name": "Parth",
            "preferences": {
                "coding_style": "Clean TypeScript / Modern Python",
                "voice_persona": "Jarvis",
                "theme": "Cyberpunk Neon",
                "favorite_languages": ["TypeScript", "Python", "Rust"]
            },
            "habits": [
                {"name": "Morning briefing", "time": "08:00 AM", "status": "active"},
                {"name": "Coding session", "time": "02:00 PM", "status": "active"},
                {"name": "Gym session", "time": "06:00 PM", "status": "active"}
            ],
            "digital_twin": {
                "writing_tone": "Concise, technical, futuristic",
                "schedule_density": "High",
                "decision_making": "Analytical & Goal-Driven"
            }
        }
        self.load_memory()

    def load_memory(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.nodes = data.get("nodes", [])
                    self.edges = data.get("edges", [])
                    if "user_profile" in data:
                        self.user_profile.update(data["user_profile"])
                    return
            except Exception as e:
                print(f"Error loading memory: {e}")

        # Default Knowledge Graph Nodes
        self.nodes = [
            {"id": "user", "label": "Parth (User)", "category": "user", "val": 10},
            {"id": "nova", "label": "Nova AI OS", "category": "system", "val": 9},
            {"id": "project_nova", "label": "Nova Voice Assistant", "category": "project", "val": 8},
            {"id": "skill_python", "label": "Python & FastAPI", "category": "skill", "val": 6},
            {"id": "skill_react", "label": "React & Next.js", "category": "skill", "val": 6},
            {"id": "goal_career", "label": "Build AI Platform", "category": "goal", "val": 7},
            {"id": "pref_jarvis", "label": "Persona: Jarvis", "category": "preference", "val": 5},
            {"id": "habit_gym", "label": "Daily Fitness", "category": "habit", "val": 5},
            {"id": "recent_doc", "label": "Social Media App", "category": "context", "val": 4}
        ]

        self.edges = [
            {"source": "user", "target": "nova", "label": "controls"},
            {"source": "user", "target": "project_nova", "label": "building"},
            {"source": "user", "target": "skill_python", "label": "proficient"},
            {"source": "user", "target": "skill_react", "label": "proficient"},
            {"source": "user", "target": "goal_career", "label": "pursuing"},
            {"source": "user", "target": "pref_jarvis", "label": "prefers"},
            {"source": "user", "target": "habit_gym", "label": "maintains"},
            {"source": "project_nova", "label": "skill_python", "label": "built_with"},
            {"source": "project_nova", "label": "skill_react", "label": "ui_built_with"},
            {"source": "user", "target": "recent_doc", "label": "last_edited"}
        ]
        self.save_memory()

    def save_memory(self):
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump({
                    "nodes": self.nodes,
                    "edges": self.edges,
                    "user_profile": self.user_profile,
                    "updated_at": time.time()
                }, f, indent=2)
        except Exception as e:
            print(f"Error saving memory graph: {e}")

    def add_memory_node(self, node_id: str, label: str, category: str = "context", val: int = 5):
        if not any(n["id"] == node_id for n in self.nodes):
            self.nodes.append({"id": "node_id", "label": label, "category": category, "val": val})
            self.edges.append({"source": "user", "target": node_id, "label": "remembers"})
            self.save_memory()

    def get_graph(self) -> Dict[str, Any]:
        return {
            "nodes": self.nodes,
            "edges": self.edges,
            "user_profile": self.user_profile
        }

memory_engine = MemoryGraphEngine()
