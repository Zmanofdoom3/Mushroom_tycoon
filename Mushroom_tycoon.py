import tkinter as tk
from tkinter import ttk, messagebox
import math
import json
import os

TICK_INTERVAL_MS = 1000
SAVE_FILE = "save_data.json"
BUY_AMOUNTS = [1, 10, 25, 100]

def apply_foresty_theme(root):
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure("TFrame", background="#dcedc8")
    style.configure("TLabel", background="#dcedc8", foreground="#33691e",
                    font=("Comic Sans MS", 12, "bold"))
    style.configure("TButton",
                    background="#81c784",
                    foreground="white",
                    font=("Comic Sans MS", 11, "bold"),
                    padding=6)
    style.map("TButton",
              background=[('active', '#66bb6a')],
              foreground=[('active', 'white')])
    style.configure("TNotebook", background="#a5d6a7", borderwidth=0)
    style.configure("TNotebook.Tab",
                    background="#81c784",
                    foreground="white",
                    font=("Comic Sans MS", 12, "bold"),
                    padding=[12, 6])
    style.map("TNotebook.Tab",
              background=[("selected", "#4caf50")],
              foreground=[("selected", "white")])

PRODUCERS = [
    {"id": "spores", "name": "Spore Sprayers", "base_cost": 15, "mps": 0.1},
    {"id": "shrooms", "name": "Shroom Growers", "base_cost": 100, "mps": 1},
    {"id": "fungi_farms", "name": "Fungi Farms", "base_cost": 1100, "mps": 8},
    {"id": "mycelium_nodes", "name": "Mycelium Nodes", "base_cost": 12000, "mps": 47},
    {"id": "forest_spores", "name": "Forest Spores", "base_cost": 130000, "mps": 260},
    {"id": "glowing_caps", "name": "Glowing Caps", "base_cost": 1400000, "mps": 1400},
    {"id": "ancient_mushrooms", "name": "Ancient Mushrooms", "base_cost": 20000000, "mps": 7800},
    {"id": "mythical_spores", "name": "Mythical Spores", "base_cost": 330000000, "mps": 44000},
]

UPGRADES = [
    {"id": "click_power", "name": "Sharpened Click", "desc": "Increase click power by 1 per level", "cost": 50, "max_level": 25},
    {"id": "spore_efficiency", "name": "Spore Efficiency", "desc": "Increase spores MPS by 10% per level", "cost": 200, "max_level": 20},
    {"id": "shroom_quality", "name": "Shroom Quality", "desc": "Increase shroom growers MPS by 20% per level", "cost": 1000, "max_level": 15},
    {"id": "fungi_tech", "name": "Fungi Technology", "desc": "Increase fungi farms MPS by 25% per level", "cost": 4000, "max_level": 10},
    {"id": "mycelium_network", "name": "Mycelium Network", "desc": "Increase mycelium nodes MPS by 30% per level", "cost": 15000, "max_level": 10},
    {"id": "forest_spore_burst", "name": "Forest Spore Burst", "desc": "Increase forest spores MPS by 40% per level", "cost": 70000, "max_level": 8},
    {"id": "glowing_luminescence", "name": "Glowing Luminescence", "desc": "Increase glowing caps MPS by 50% per level", "cost": 500000, "max_level": 8},
    {"id": "ancient_wisdom", "name": "Ancient Wisdom", "desc": "Increase ancient mushrooms MPS by 60% per level", "cost": 5000000, "max_level": 5},
    {"id": "mythical_power", "name": "Mythical Power", "desc": "Increase mythical spores MPS by 75% per level", "cost": 70000000, "max_level": 5},
    {"id": "global_fertility", "name": "Global Fertility", "desc": "Increase all producers' MPS by 10% per level", "cost": 100000, "max_level": 15},
]

PRODUCER_SPECIFIC_UPGRADES = [
    {"id": "spores_speed", "producer_id": "spores", "name": "Spore Turbochargers", "desc": "Increase spores MPS by 50% per level", "cost": 3000, "max_level": 10},
    {"id": "shrooms_care", "producer_id": "shrooms", "name": "Shroom Caretakers", "desc": "Increase shroom growers MPS by 60% per level", "cost": 12000, "max_level": 8},
    {"id": "fungi_growth", "producer_id": "fungi_farms", "name": "Fungi Growth Hormones", "desc": "Increase fungi farms MPS by 70% per level", "cost": 55000, "max_level": 6},
    {"id": "mycelium_spread", "producer_id": "mycelium_nodes", "name": "Mycelium Spreaders", "desc": "Increase mycelium nodes MPS by 80% per level", "cost": 180000, "max_level": 5},
]

PRESTIGE_UPGRADES = [
    {"id": "prestige_click", "name": "Spore Click Bonus", "desc": "Increase click power by 10% per level", "cost": 5, "max_level": 10},
    {"id": "prestige_mps", "name": "Spore Production Boost", "desc": "Increase all MPS by 15% per level", "cost": 10, "max_level": 10},
    {"id": "prestige_bonus", "name": "Mushroom Bonus", "desc": "Gain 5% more mushrooms on click and production", "cost": 15, "max_level": 5},
]

ACHIEVEMENTS = [
    {
        "id": "click_master",
        "name_levels": ["Tapper", "Finger Fungus", "Clickaholic", "Mushroom Maniac", "Spores of Fury"],
        "desc": "Click the mushroom X times",
        "thresholds": [1, 50, 500, 5000, 25000],
        "icon": "🍄",
    },
    {
        "id": "mushroom_hoarder",
        "name_levels": ["Spore Collector", "Mushroom Farmer", "Fungus Forager", "Shroom Baron", "Forest Overlord"],
        "desc": "Collect X mushrooms total",
        "thresholds": [100, 1000, 10000, 100000, 1000000],
        "icon": "🌰",
    },
    {
        "id": "producer_owner",
        "name_levels": ["Novice Cultivator", "Mushroom Mechanic", "Fungal Farmer", "Mycelium Master", "Spores Supreme"],
        "desc": "Own X producers total",
        "thresholds": [5, 25, 100, 500, 1000],
        "icon": "🏭",
    },
    {
        "id": "prestige_warrior",
        "name_levels": ["Initiate", "Spores Veteran", "Mushroom Elder", "Forest Sage", "Prestige God"],
        "desc": "Prestige X times",
        "thresholds": [1, 5, 10, 25, 50],
        "icon": "⭐",
    }
]

def format_num(num):
    if num < 1000:
        return f"{int(num)}"
    elif num < 1_000_000:
        return f"{num/1000:.1f}K"
    elif num < 1_000_000_000:
        return f"{num/1_000_000:.1f}M"
    else:
        return f"{num/1_000_000_000:.1f}B"

class GameState:
    def __init__(self):
        self.mushrooms = 0.0
        self.total_mushrooms_earned = 0.0
        self.total_clicks = 0
        self.producers = {p["id"]: {"count": 0} for p in PRODUCERS}
        self.upgrades = {u["id"]: 0 for u in UPGRADES}
        self.producer_upgrades = {u["id"]: 0 for u in PRODUCER_SPECIFIC_UPGRADES}
        self.prestige_upgrades = {p["id"]: 0 for p in PRESTIGE_UPGRADES}
        self.prestige_points = 0
        self.prestige_count = 0
        self.achievements_unlocked = {}

    def click(self):
        power = self.get_click_power()
        bonus_multiplier = 1 + 0.05 * self.prestige_upgrades.get("prestige_bonus", 0)
        total_power = power * bonus_multiplier
        self.mushrooms += total_power
        self.total_mushrooms_earned += total_power
        self.total_clicks += 1
        return total_power

    def get_click_power(self):
        base = 1 + self.upgrades.get("click_power", 0)
        prestige_bonus = base * 0.1 * self.prestige_upgrades.get("prestige_click", 0)
        return base + prestige_bonus

    def get_mps(self):
        total = 0.0
        global_bonus = 1 + 0.10 * self.upgrades.get("global_fertility", 0)
        prestige_mps_bonus = 1 + 0.15 * self.prestige_upgrades.get("prestige_mps", 0)
        prestige_bonus = 1 + 0.05 * self.prestige_upgrades.get("prestige_bonus", 0)

        for p in PRODUCERS:
            count = self.producers[p["id"]]["count"]
            if count == 0:
                continue
            base_mps = p["mps"] * count

            # Base upgrades
            if p["id"] == "spores":
                base_mps *= 1 + 0.10 * self.upgrades.get("spore_efficiency", 0)
            elif p["id"] == "shrooms":
                base_mps *= 1 + 0.20 * self.upgrades.get("shroom_quality", 0)
            elif p["id"] == "fungi_farms":
                base_mps *= 1 + 0.25 * self.upgrades.get("fungi_tech", 0)
            elif p["id"] == "mycelium_nodes":
                base_mps *= 1 + 0.30 * self.upgrades.get("mycelium_network", 0)
            elif p["id"] == "forest_spores":
                base_mps *= 1 + 0.40 * self.upgrades.get("forest_spore_burst", 0)
            elif p["id"] == "glowing_caps":
                base_mps *= 1 + 0.50 * self.upgrades.get("glowing_luminescence", 0)
            elif p["id"] == "ancient_mushrooms":
                base_mps *= 1 + 0.60 * self.upgrades.get("ancient_wisdom", 0)
            elif p["id"] == "mythical_spores":
                base_mps *= 1 + 0.75 * self.upgrades.get("mythical_power", 0)

            # Producer-specific upgrades
            for upg in PRODUCER_SPECIFIC_UPGRADES:
                if upg["producer_id"] == p["id"]:
                    lvl = self.producer_upgrades.get(upg["id"], 0)
                    base_mps *= 1 + 0.5 * lvl  # 50% per level

            # Global and prestige bonuses
            base_mps *= global_bonus * prestige_mps_bonus * prestige_bonus
            total += base_mps

        return total

    def buy_producer(self, pid, amount):
        p = next((p for p in PRODUCERS if p["id"] == pid), None)
        if not p:
            return False
        cost = 0
        current_count = self.producers[pid]["count"]
        for i in range(amount):
            cost += p["base_cost"] * (1.15 ** (current_count + i))
        cost = math.ceil(cost)
        if self.mushrooms >= cost:
            self.mushrooms -= cost
            self.producers[pid]["count"] += amount
            return True
        return False

    def buy_upgrade(self, uid, amount):
        u = next((u for u in UPGRADES if u["id"] == uid), None)
        if not u:
            return False
        current_level = self.upgrades[uid]
        if current_level >= u["max_level"]:
            return False
        buy_amount = min(amount, u["max_level"] - current_level)
        cost = 0
        for lvl in range(current_level, current_level + buy_amount):
            cost += u["cost"] * (1.5 ** lvl)
        cost = math.ceil(cost)
        if self.mushrooms >= cost:
            self.mushrooms -= cost
            self.upgrades[uid] += buy_amount
            return True
        return False

    def buy_producer_upgrade(self, uid, amount):
        u = next((u for u in PRODUCER_SPECIFIC_UPGRADES if u["id"] == uid), None)
        if not u:
            return False
        current_level = self.producer_upgrades[uid]
        if current_level >= u["max_level"]:
            return False
        buy_amount = min(amount, u["max_level"] - current_level)
        cost = 0
        for lvl in range(current_level, current_level + buy_amount):
            cost += u["cost"] * (1.6 ** lvl)
        cost = math.ceil(cost)
        if self.mushrooms >= cost:
            self.mushrooms -= cost
            self.producer_upgrades[uid] += buy_amount
            return True
        return False

    def buy_prestige_upgrade(self, uid, amount):
        u = next((u for u in PRESTIGE_UPGRADES if u["id"] == uid), None)
        if not u:
            return False
        current_level = self.prestige_upgrades[uid]
        if current_level >= u["max_level"]:
            return False
        buy_amount = min(amount, u["max_level"] - current_level)
        cost = 0
        for lvl in range(current_level, current_level + buy_amount):
            cost += u["cost"] * (1.7 ** lvl)
        cost = math.ceil(cost)
        if self.prestige_points >= cost:
            self.prestige_points -= cost
            self.prestige_upgrades[uid] += buy_amount
            return True
        return False

    def calculate_prestige_points(self):
        return int(self.total_mushrooms_earned ** 0.5 / 10)

    def prestige(self):
        pts = self.calculate_prestige_points()
        if pts < 1:
            return False
        self.prestige_points += pts
        self.mushrooms = 0
        self.producers = {p["id"]: {"count": 0} for p in PRODUCERS}
        self.upgrades = {u["id"]: 0 for u in UPGRADES}
        self.producer_upgrades = {u["id"]: 0 for u in PRODUCER_SPECIFIC_UPGRADES}
        self.prestige_count += 1
        return True

    def check_achievements(self):
        unlocked_new = False
        for a in ACHIEVEMENTS:
            current_level = self.achievements_unlocked.get(a["id"], -1)
            next_level = current_level + 1
            if next_level >= len(a["thresholds"]):
                continue
            threshold = a["thresholds"][next_level]
            if a["id"] == "click_master" and self.total_clicks >= threshold:
                self.achievements_unlocked[a["id"]] = next_level
                unlocked_new = True
            elif a["id"] == "mushroom_hoarder" and self.total_mushrooms_earned >= threshold:
                self.achievements_unlocked[a["id"]] = next_level
                unlocked_new = True
            elif a["id"] == "producer_owner" and sum(p["count"] for p in self.producers.values()) >= threshold:
                self.achievements_unlocked[a["id"]] = next_level
                unlocked_new = True
            elif a["id"] == "prestige_warrior" and self.prestige_count >= threshold:
                self.achievements_unlocked[a["id"]] = next_level
                unlocked_new = True
        return unlocked_new

    def save(self):
        data = {
            "mushrooms": self.mushrooms,
            "total_mushrooms_earned": self.total_mushrooms_earned,
            "total_clicks": self.total_clicks,
            "producers": self.producers,
            "upgrades": self.upgrades,
            "producer_upgrades": self.producer_upgrades,
            "prestige_upgrades": self.prestige_upgrades,
            "prestige_points": self.prestige_points,
            "prestige_count": self.prestige_count,
            "achievements_unlocked": self.achievements_unlocked,
        }
        try:
            with open(SAVE_FILE, "w") as f:
                json.dump(data, f)
        except Exception as e:
            print("Failed saving:", e)

    def load(self):
        if not os.path.isfile(SAVE_FILE):
            return
        try:
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
            self.mushrooms = data.get("mushrooms", 0)
            self.total_mushrooms_earned = data.get("total_mushrooms_earned", 0)
            self.total_clicks = data.get("total_clicks", 0)
            
            # Load saved producers but ensure all current producers exist
            loaded_producers = data.get("producers", {})
            # Initialize with default values first
            self.producers = {p["id"]: {"count": 0} for p in PRODUCERS}
            # Then update with any saved values
            for producer_id, producer_data in loaded_producers.items():
                if producer_id in self.producers:
                    self.producers[producer_id] = producer_data
            
            # Apply the same fix to upgrades
            loaded_upgrades = data.get("upgrades", {})
            self.upgrades = {u["id"]: 0 for u in UPGRADES}
            for upgrade_id, level in loaded_upgrades.items():
                if upgrade_id in self.upgrades:
                    self.upgrades[upgrade_id] = level
            
            # Apply the same fix to producer upgrades
            loaded_producer_upgrades = data.get("producer_upgrades", {})
            self.producer_upgrades = {u["id"]: 0 for u in PRODUCER_SPECIFIC_UPGRADES}
            for upgrade_id, level in loaded_producer_upgrades.items():
                if upgrade_id in self.producer_upgrades:
                    self.producer_upgrades[upgrade_id] = level
            
            # Apply the same fix to prestige upgrades
            loaded_prestige_upgrades = data.get("prestige_upgrades", {})
            self.prestige_upgrades = {p["id"]: 0 for p in PRESTIGE_UPGRADES}
            for upgrade_id, level in loaded_prestige_upgrades.items():
                if upgrade_id in self.prestige_upgrades:
                    self.prestige_upgrades[upgrade_id] = level
            self.prestige_points = data.get("prestige_points", 0)
            self.prestige_count = data.get("prestige_count", 0)
            
            # Apply the same fix to achievements_unlocked
            loaded_achievements = data.get("achievements_unlocked", {})
            # Make sure it's a dictionary
            if isinstance(loaded_achievements, dict):
                self.achievements_unlocked = loaded_achievements
            else:
                # If it's not a dictionary (e.g., it's a list or some other type), initialize it as an empty dict
                self.achievements_unlocked = {}
        except Exception as e:
            print("Failed loading:", e)

    def reset(self):
        self.__init__()
        self.save()

class MushroomTycoonApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mushroom Tycoon")
        self.geometry("900x700")
        apply_foresty_theme(self)

        self.state = GameState()
        self.state.load()

        self.status_var = tk.StringVar()
        self.status_var.set("Welcome to Mushroom Tycoon!")

        self.upgrade_buy_amount_var = tk.IntVar(value=1)
        self.prestige_buy_amount_var = tk.IntVar(value=1)
        self.achievement_filter_var = tk.StringVar(value="all")

        self.click_visuals = []

        self.create_widgets()
        self.update_ui()

        self.achievement_popup_queue = []

        self.game_tick()

    def create_widgets(self):
        # Top info frame
        info_frame = ttk.Frame(self)
        info_frame.pack(fill="x", pady=10)

        self.mushroom_label = ttk.Label(info_frame, text="Mushrooms: 0")
        self.mushroom_label.pack(side="left", padx=10)

        self.mps_label = ttk.Label(info_frame, text="Mushrooms per second: 0")
        self.mps_label.pack(side="left", padx=10)

        self.status_label = ttk.Label(info_frame, textvariable=self.status_var)
        self.status_label.pack(side="right", padx=10)

        # Tabs
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(expand=True, fill="both")

        self.tab_click = ttk.Frame(self.tabs)
        self.tab_producers = ttk.Frame(self.tabs)
        self.tab_producer_upgrades = ttk.Frame(self.tabs)
        self.tab_upgrades = ttk.Frame(self.tabs)
        self.tab_prestige = ttk.Frame(self.tabs)
        self.tab_achievements = ttk.Frame(self.tabs)
        self.tab_settings = ttk.Frame(self.tabs)

        self.tabs.add(self.tab_click, text="Click")
        self.tabs.add(self.tab_producers, text="Producers")
        self.tabs.add(self.tab_producer_upgrades, text="Producer Upgrades")
        self.tabs.add(self.tab_upgrades, text="Upgrades")
        self.tabs.add(self.tab_prestige, text="Prestige")
        self.tabs.add(self.tab_achievements, text="Achievements")
        self.tabs.add(self.tab_settings, text="Settings")

        self.create_click_tab()
        self.create_producers_tab()
        self.create_producer_upgrades_tab()
        self.create_upgrades_tab()
        self.create_prestige_tab()
        self.create_achievements_tab()
        self.create_settings_tab()

    def create_click_tab(self):
        frame = self.tab_click
        self.click_button = ttk.Button(frame, text="Pick Mushroom 🍄", command=self.on_click_mushroom)
        self.click_button.pack(pady=25)

        self.click_canvas = tk.Canvas(frame, width=400, height=200, bg="#c5e1a5", highlightthickness=0)
        self.click_canvas.pack()

        self.mushroom_img_id = self.click_canvas.create_text(200, 100, text="🍄", font=("Arial", 80))

    def create_producers_tab(self):
        frame = self.tab_producers
        self.producer_frames = {}

        for p in PRODUCERS:
            pf = ttk.Frame(frame)
            pf.pack(fill="x", padx=10, pady=6)

            name_label = ttk.Label(pf, text=p["name"])
            name_label.pack(side="left")

            count_label = ttk.Label(pf, text=f"Owned: {self.state.producers[p['id']]['count']}", width=14)
            count_label.pack(side="left", padx=10)

            next_cost = math.ceil(p["base_cost"] * (1.15 ** self.state.producers[p["id"]]["count"]))
            cost_label = ttk.Label(pf, text=f"Cost: {format_num(next_cost)}")
            cost_label.pack(side="left", padx=10)

            buy_amount_cb = ttk.Combobox(pf, values=BUY_AMOUNTS, width=4, state="readonly")
            buy_amount_cb.set(1)
            buy_amount_cb.pack(side="left", padx=10)

            def make_buy(pid, count_label=count_label, cost_label=cost_label, buy_amount_cb=buy_amount_cb):
                def buy():
                    amount = int(buy_amount_cb.get())
                    if self.state.buy_producer(pid, amount):
                        self.status_var.set(f"Bought {amount} {next(p for p in PRODUCERS if p['id'] == pid)['name']}(s)")
                        count_label.config(text=f"Owned: {self.state.producers[pid]['count']}")
                        next_cost = math.ceil(next(p for p in PRODUCERS if p["id"] == pid)["base_cost"] * (1.15 ** self.state.producers[pid]["count"]))
                        cost_label.config(text=f"Cost: {format_num(next_cost)}")
                        self.update_ui()
                    else:
                        self.status_var.set("Not enough mushrooms!")
                return buy

            buy_btn = ttk.Button(pf, text="Buy", command=make_buy(p["id"]))
            buy_btn.pack(side="left", padx=10)

            self.producer_frames[p["id"]] = (count_label, cost_label, buy_amount_cb)

    def create_producer_upgrades_tab(self):
        frame = self.tab_producer_upgrades
        self.producer_upgrade_frames = {}

        for u in PRODUCER_SPECIFIC_UPGRADES:
            uf = ttk.Frame(frame)
            uf.pack(fill="x", padx=10, pady=6)
            name_label = ttk.Label(uf, text=f"{u['name']} ({next(p['name'] for p in PRODUCERS if p['id'] == u['producer_id'])})")
            name_label.pack(side="left")

            lvl_label = ttk.Label(uf, text=f"Level: {self.state.producer_upgrades[u['id']]}/{u['max_level']}", width=12)
            lvl_label.pack(side="left", padx=10)

            current_level = self.state.producer_upgrades[u["id"]]
            cost = 0
            for lvl in range(current_level, min(current_level + 1, u["max_level"])):
                cost += u["cost"] * (1.6 ** lvl)
            cost = math.ceil(cost)
            cost_label = ttk.Label(uf, text=f"Cost: {format_num(cost)}")
            cost_label.pack(side="left", padx=10)

            buy_btn = ttk.Button(uf, text="Buy", command=self.make_buy_producer_upgrade(u["id"], lvl_label, cost_label))
            buy_btn.pack(side="left", padx=10)

            self.producer_upgrade_frames[u["id"]] = (lvl_label, cost_label, buy_btn)

    def make_buy_producer_upgrade(self, uid, lvl_label, cost_label):
        def buy():
            if self.state.buy_producer_upgrade(uid, 1):
                lvl = self.state.producer_upgrades[uid]
                lvl_label.config(text=f"Level: {lvl}/{next(u for u in PRODUCER_SPECIFIC_UPGRADES if u['id'] == uid)['max_level']}")
                u = next(u for u in PRODUCER_SPECIFIC_UPGRADES if u["id"] == uid)
                new_cost = 0
                current_level = self.state.producer_upgrades[uid]
                for lvl_i in range(current_level, min(current_level + 1, u["max_level"])):
                    new_cost += u["cost"] * (1.6 ** lvl_i)
                cost_label.config(text=f"Cost: {format_num(math.ceil(new_cost))}")
                self.status_var.set(f"Bought 1 producer upgrade!")
                self.update_ui()
            else:
                self.status_var.set("Not enough mushrooms or max level reached")
        return buy

    def create_upgrades_tab(self):
        frame = self.tab_upgrades
        self.upgrade_frames = {}

        buy_amount_label = ttk.Label(frame, text="Buy Amount:")
        buy_amount_label.pack(anchor="w", padx=10, pady=5)
        buy_amount_cb = ttk.Combobox(frame, values=BUY_AMOUNTS, width=4, state="readonly",
                                    textvariable=self.upgrade_buy_amount_var)
        buy_amount_cb.pack(anchor="w", padx=10)

        for u in UPGRADES:
            uf = ttk.Frame(frame)
            uf.pack(fill="x", padx=10, pady=6)
            name_label = ttk.Label(uf, text=u["name"])
            name_label.pack(side="left")

            lvl_label = ttk.Label(uf, text=f"Level: {self.state.upgrades[u['id']]}/{u['max_level']}", width=12)
            lvl_label.pack(side="left", padx=10)

            current_level = self.state.upgrades[u["id"]]
            cost = 0
            for lvl in range(current_level, min(current_level + self.upgrade_buy_amount_var.get(), u["max_level"])):
                cost += u["cost"] * (1.5 ** lvl)
            cost = math.ceil(cost)
            cost_label = ttk.Label(uf, text=f"Cost: {format_num(cost)}")
            cost_label.pack(side="left", padx=10)

            buy_btn = ttk.Button(uf, text="Buy", command=self.make_buy_upgrade(u["id"], lvl_label, cost_label))
            buy_btn.pack(side="left", padx=10)

            self.upgrade_frames[u["id"]] = (lvl_label, cost_label)

    def make_buy_upgrade(self, uid, lvl_label, cost_label):
        def buy():
            amount = self.upgrade_buy_amount_var.get()
            if self.state.buy_upgrade(uid, amount):
                lvl = self.state.upgrades[uid]
                lvl_label.config(text=f"Level: {lvl}/{next(u for u in UPGRADES if u['id'] == uid)['max_level']}")
                u = next(u for u in UPGRADES if u["id"] == uid)
                new_cost = 0
                current_level = self.state.upgrades[uid]
                for lvl_i in range(current_level, min(current_level + amount, u["max_level"])):
                    new_cost += u["cost"] * (1.5 ** lvl_i)
                cost_label.config(text=f"Cost: {format_num(math.ceil(new_cost))}")
                self.status_var.set(f"Bought {amount} upgrade(s)!")
                self.update_ui()
            else:
                self.status_var.set("Not enough mushrooms or max level reached")
        return buy

    def create_prestige_tab(self):
        frame = self.tab_prestige

        self.prestige_points_label = ttk.Label(frame, text=f"Prestige Points: {self.state.prestige_points}")
        self.prestige_points_label.pack(pady=12)

        buy_amount_label = ttk.Label(frame, text="Buy Amount:")
        buy_amount_label.pack(anchor="w", padx=10, pady=5)
        buy_amount_cb = ttk.Combobox(frame, values=BUY_AMOUNTS, width=4, state="readonly",
                                    textvariable=self.prestige_buy_amount_var)
        buy_amount_cb.pack(anchor="w", padx=10)

        self.prestige_upgrade_frames = {}

        for p in PRESTIGE_UPGRADES:
            pf = ttk.Frame(frame)
            pf.pack(fill="x", padx=10, pady=6)
            name_label = ttk.Label(pf, text=p["name"])
            name_label.pack(side="left")

            lvl_label = ttk.Label(pf, text=f"Level: {self.state.prestige_upgrades[p['id']]}/{p['max_level']}", width=12)
            lvl_label.pack(side="left", padx=10)

            current_level = self.state.prestige_upgrades[p["id"]]
            cost = 0
            for lvl in range(current_level, min(current_level + self.prestige_buy_amount_var.get(), p["max_level"])):
                cost += p["cost"] * (1.7 ** lvl)
            cost = math.ceil(cost)
            cost_label = ttk.Label(pf, text=f"Cost: {format_num(cost)}")
            cost_label.pack(side="left", padx=10)

            buy_btn = ttk.Button(pf, text="Buy", command=self.make_buy_prestige_upgrade(p["id"], lvl_label, cost_label))
            buy_btn.pack(side="left", padx=10)

            self.prestige_upgrade_frames[p["id"]] = (lvl_label, cost_label)

        prestige_btn = ttk.Button(frame, text="Prestige Now", command=self.do_prestige)
        prestige_btn.pack(pady=20)

    def make_buy_prestige_upgrade(self, uid, lvl_label, cost_label):
        def buy():
            amount = self.prestige_buy_amount_var.get()
            if self.state.buy_prestige_upgrade(uid, amount):
                lvl = self.state.prestige_upgrades[uid]
                lvl_label.config(text=f"Level: {lvl}/{next(p for p in PRESTIGE_UPGRADES if p['id'] == uid)['max_level']}")
                p = next(p for p in PRESTIGE_UPGRADES if p["id"] == uid)
                new_cost = 0
                current_level = self.state.prestige_upgrades[uid]
                for lvl_i in range(current_level, min(current_level + amount, p["max_level"])):
                    new_cost += p["cost"] * (1.7 ** lvl_i)
                cost_label.config(text=f"Cost: {format_num(math.ceil(new_cost))}")
                self.status_var.set(f"Bought {amount} prestige upgrade(s)!")
                self.update_ui()
            else:
                self.status_var.set("Not enough prestige points or max level reached")
        return buy

    def create_achievements_tab(self):
        frame = self.tab_achievements

        filter_frame = ttk.Frame(frame)
        filter_frame.pack(fill="x", pady=5)
        ttk.Label(filter_frame, text="Filter achievements:").pack(side="left", padx=5)
        filter_cb = ttk.Combobox(filter_frame, values=["all", "unlocked", "locked"], state="readonly", width=10,
                                 textvariable=self.achievement_filter_var)
        filter_cb.pack(side="left")
        filter_cb.bind("<<ComboboxSelected>>", lambda e: self.update_achievements_list())

        self.achievements_listbox = tk.Listbox(frame, font=("Comic Sans MS", 12))
        self.achievements_listbox.pack(fill="both", expand=True, padx=10, pady=10)

        self.update_achievements_list()

    def update_achievements_list(self):
        filter_opt = self.achievement_filter_var.get()
        self.achievements_listbox.delete(0, tk.END)
        for a in ACHIEVEMENTS:
            current_level = self.state.achievements_unlocked.get(a["id"], -1)
            unlocked = current_level >= 0
            if filter_opt == "unlocked" and not unlocked:
                continue
            if filter_opt == "locked" and unlocked:
                continue

            icon = a["icon"]
            if unlocked:
                level_name = a["name_levels"][current_level]
                status = "✔"
                display_name = f"{icon} {level_name}"
            else:
                status = "✘"
                display_name = f"{icon} ???"

            desc = a["desc"]
            if unlocked:
                if current_level + 1 < len(a["thresholds"]):
                    next_thresh = a["thresholds"][current_level + 1]
                    desc += f" (Next at {format_num(next_thresh)})"
                else:
                    desc += " (Max level reached)"
            self.achievements_listbox.insert(tk.END, f"{status} {display_name}: {desc}")

    def on_click_mushroom(self):
        power = self.state.click()
        self.status_var.set(f"Clicked mushroom! +{format_num(power)} mushrooms")
        self.spawn_click_visual()
        self.update_ui()

    def spawn_click_visual(self):
        x = 200
        y = 150
        text_id = self.click_canvas.create_text(x, y, text="🍄", font=("Arial", 24), fill="#558b2f")
        self.click_visuals.append({"id": text_id, "x": x, "y": y, "life": 30})
        self.animate_click_visuals()

    def animate_click_visuals(self):
        remove_ids = []
        for v in self.click_visuals:
            v["y"] -= 3
            v["life"] -= 1
            self.click_canvas.coords(v["id"], v["x"], v["y"])
            if v["life"] <= 0:
                remove_ids.append(v)
        for v in remove_ids:
            self.click_canvas.delete(v["id"])
            self.click_visuals.remove(v)
        if self.click_visuals:
            self.click_canvas.after(50, self.animate_click_visuals)

    def update_ui(self):
        self.mushroom_label.config(text=f"Mushrooms: {format_num(self.state.mushrooms)}")
        mps_val = self.state.get_mps()
        self.mps_label.config(text=f"Mushrooms per second: {format_num(mps_val)}")
        self.prestige_points_label.config(text=f"Prestige Points: {self.state.prestige_points}")

        for pid, (count_label, cost_label, buy_amount_cb) in self.producer_frames.items():
            count_label.config(text=f"Owned: {self.state.producers[pid]['count']}")
            next_cost = math.ceil(next(p for p in PRODUCERS if p["id"] == pid)["base_cost"] * (1.15 ** self.state.producers[pid]["count"]))
            cost_label.config(text=f"Cost: {format_num(next_cost)}")

        for uid, (lvl_label, cost_label) in self.upgrade_frames.items():
            u = next(u for u in UPGRADES if u["id"] == uid)
            lvl = self.state.upgrades[uid]
            lvl_label.config(text=f"Level: {lvl}/{u['max_level']}")
            cost = 0
            for lvl_i in range(lvl, min(lvl + self.upgrade_buy_amount_var.get(), u["max_level"])):
                cost += u["cost"] * (1.5 ** lvl_i)
            cost_label.config(text=f"Cost: {format_num(math.ceil(cost))}")

        for uid, (lvl_label, cost_label, _) in self.producer_upgrade_frames.items():
            u = next(u for u in PRODUCER_SPECIFIC_UPGRADES if u["id"] == uid)
            lvl = self.state.producer_upgrades[uid]
            lvl_label.config(text=f"Level: {lvl}/{u['max_level']}")
            cost = 0
            for lvl_i in range(lvl, min(lvl + 1, u["max_level"])):
                cost += u["cost"] * (1.6 ** lvl_i)
            cost_label.config(text=f"Cost: {format_num(math.ceil(cost))}")

        for uid, (lvl_label, cost_label) in self.prestige_upgrade_frames.items():
            p = next(p for p in PRESTIGE_UPGRADES if p["id"] == uid)
            lvl = self.state.prestige_upgrades[uid]
            lvl_label.config(text=f"Level: {lvl}/{p['max_level']}")
            cost = 0
            for lvl_i in range(lvl, min(lvl + self.prestige_buy_amount_var.get(), p["max_level"])):
                cost += p["cost"] * (1.7 ** lvl_i)
            cost_label.config(text=f"Cost: {format_num(math.ceil(cost))}")

        self.update_achievements_list()

        # Check for achievements and show popup if unlocked
        if self.state.check_achievements() and not self.achievement_popup_queue:
            self.show_achievement_popup()

    def show_achievement_popup(self):
        unlocked = []
        for a in ACHIEVEMENTS:
            level = self.state.achievements_unlocked.get(a["id"], -1)
            if level >= 0 and (a["id"], level) not in self.achievement_popup_queue:
                self.achievement_popup_queue.append((a["id"], level))
                unlocked.append((a["id"], level))
        if not unlocked:
            return

        aid, level = self.achievement_popup_queue.pop(0)
        a = next(a for a in ACHIEVEMENTS if a["id"] == aid)

        popup = tk.Toplevel(self)
        popup.title("Achievement Unlocked!")
        popup.geometry("350x130")
        popup.config(bg="#a5d6a7")

        icon_label = tk.Label(popup, text=a["icon"], font=("Arial", 40), bg="#a5d6a7")
        icon_label.pack(pady=5)

        name = a["name_levels"][level]
        name_label = tk.Label(popup, text=f"{name}!", font=("Comic Sans MS", 16, "bold"), bg="#a5d6a7", fg="#33691e")
        name_label.pack()

        desc_label = tk.Label(popup, text=a["desc"], font=("Comic Sans MS", 12), bg="#a5d6a7", fg="#2e7d32")
        desc_label.pack()

        def close_popup():
            popup.destroy()
            if self.achievement_popup_queue:
                self.show_achievement_popup()

        popup.after(4000, close_popup)

    def do_prestige(self):
        if self.state.prestige():
            self.status_var.set(f"Prestiged! You have {self.state.prestige_points} prestige points.")
            self.update_ui()
        else:
            self.status_var.set("Not enough mushrooms to prestige!")

    def game_tick(self):
        mps = self.state.get_mps()
        self.state.mushrooms += mps
        self.state.total_mushrooms_earned += mps
        self.update_ui()
        self.state.save()
        self.after(TICK_INTERVAL_MS, self.game_tick)

    def create_settings_tab(self):
        frame = self.tab_settings
        wipe_btn = ttk.Button(frame, text="Wipe Save Data", command=self.confirm_wipe_save)
        wipe_btn.pack(pady=25)

    def confirm_wipe_save(self):
        if messagebox.askyesno("Confirm", "Are you sure you want to wipe all save data? This cannot be undone!"):
            self.state.reset()
            self.status_var.set("Save data wiped!")
            self.update_ui()

if __name__ == "__main__":
    app = MushroomTycoonApp()
    app.mainloop()
