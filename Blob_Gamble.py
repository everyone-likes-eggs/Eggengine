#------------------------------------------
#-----Blob-Gamble--------------------------
#------------------------------------------
#-----Created by Alexander Deng------------
#------------------------------------------
#--------Version 1.2.2---------------------
#------------------------------------------

import random
import tkinter as tk

# Game Data (Now includes "shine" so you can customize the highlight per blob!)
BLOB_TYPES = {
    "Blue_Blob": {
        "rarity": "Regular",
        "CoinsWon": 20,
        "enemyHp": 2,
        "color": "#1E90FF",
        "shine": "#87CEFA",  # Light sky blue shine
    },
    "Orange_Blob": {
        "rarity": "Regular",
        "CoinsWon": 30,
        "enemyHp": 3,
        "color": "#ee7621",
        "shine": "#ffb366",  # Soft light orange shine
    },
    "Green_Blob": {
        "rarity": "Common",
        "CoinsWon": 40,
        "enemyHp": 4,
        "color": "#008b00",  # Updated dark green
        "shine": "#66cd00",  # Bright green shine
    },
    "Purple_Blob": {
        "rarity": "Common",
        "CoinsWon": 50,
        "enemyHp": 5,
        "color": "#9b59b6",
        "shine": "#d7bde2",  # Soft lavender shine
    },
    "Shiny_Blue_Blob": {
        "rarity": "Rare",
        "CoinsWon": 25,
        "enemyHp": 10,
        "color": "#6495ed",
        "shine": "#e0f6ff",  # Extra bright icy shine
    },
    "Shiny_Orange_Blob": {
        "rarity": "Rare",
        "CoinsWon": 35,
        "enemyHp": 30,
        "color": "#ff8c00",
        "shine": "#fff0b3",  # Extra bright golden shine
    },
    "King_Blob": {
        "rarity": "Legendary",
        "CoinsWon": 5000,
        "enemyHp": 500,
        "color": "#2488E5",
        "shine": "#87CEFA",
    },
    "Angel_Blob": {
        "rarity": "Mythical",
        "CoinsWon": 10000,
        "enemyHp": 7000,
        "color": "#ffaeb9",
        "shine": "#ffb6c1",
    },
}

RARITY_WEIGHTS = {
    "Blue_Blob": 50,
    "Orange_Blob": 25,
    "Green_Blob": 15,
    "Purple_Blob": 13,
    "Shiny_Blue_Blob": 3,
    "Shiny_Orange_Blob": 3,
    "King_Blob": 0.05,
    "Angel_Blob": 0.01,
}

# Rarities affected by luck boosts
LUCK_AFFECTED_RARITIES = {"Rare", "Legendary", "Mythical"}


class BlobGambleApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Blob Gamble")
        self.root.geometry("400x640")
        self.root.configure(bg="#2c3e50")

        self.total_coins = 0
        self.luck_multiplier = 1.0

        # Header / Total Coins & Luck
        self.coins_header = tk.Label(
            root,
            text="Total Coins: 0",
            font=("Arial", 16, "bold"),
            bg="#2c3e50",
            fg="#f1c40f",
        )
        self.coins_header.pack(pady=(15, 2))

        self.luck_header = tk.Label(
            root,
            text="Luck Multiplier: 1.0x",
            font=("Arial", 11, "bold"),
            bg="#2c3e50",
            fg="#2ecc71",
        )
        self.luck_header.pack(pady=(0, 10))

        # Canvas to draw the custom Blobs (200x200 for crisp detail)
        self.canvas = tk.Canvas(
            root, width=200, height=200, bg="#34495e", highlightthickness=0
        )
        self.canvas.pack(pady=10)
        
        # Default placeholder circle before first roll
        self.canvas.create_oval(
            45, 50, 155, 150, fill="#7f8c8d", outline="#1A1A1A", width=2
        )

        # Blob Info Labels
        self.name_label = tk.Label(
            root,
            text="Press Roll to start!",
            font=("Arial", 14, "bold"),
            bg="#2c3e50",
            fg="white",
        )
        self.name_label.pack(pady=5)

        self.rarity_label = tk.Label(
            root, text="Rarity: -", font=("Arial", 12), bg="#2c3e50", fg="#bdc3c7"
        )
        self.rarity_label.pack(pady=2)

        self.stats_label = tk.Label(
            root,
            text="Coins Won: - | Enemy HP: -",
            font=("Arial", 11),
            bg="#2c3e50",
            fg="#bdc3c7",
        )
        self.stats_label.pack(pady=2)

        # Main Action Buttons
        btn_frame = tk.Frame(root, bg="#2c3e50")
        btn_frame.pack(pady=15)

        self.roll_btn = tk.Button(
            btn_frame,
            text="Roll Blob",
            font=("Arial", 12, "bold"),
            bg="#27ae60",
            fg="white",
            width=12,
            command=self.roll_blob,
        )
        self.roll_btn.grid(row=0, column=0, padx=10)

        self.quit_btn = tk.Button(
            btn_frame,
            text="Quit",
            font=("Arial", 12, "bold"),
            bg="#c0392b",
            fg="white",
            width=10,
            command=root.destroy,
        )
        self.quit_btn.grid(row=0, column=1, padx=10)

        # --- LUCK SHOP SECTION ---
        shop_frame = tk.LabelFrame(
            root,
            text=" Luck Shop ",
            font=("Arial", 12, "bold"),
            bg="#34495e",
            fg="#f1c40f",
            padx=10,
            pady=10,
        )
        shop_frame.pack(pady=10, padx=20, fill="x")

        self.shop_status = tk.Label(
            shop_frame,
            text="Boost rare drop chances!",
            font=("Arial", 9),
            bg="#34495e",
            fg="#ecf0f1",
        )
        self.shop_status.pack(pady=(0, 8))

        # Upgrade Tier 1
        self.buy_luck_1 = tk.Button(
            shop_frame,
            text="+0.5x Luck (Cost: 100 Coins)",
            font=("Arial", 10, "bold"),
            bg="#2980b9",
            fg="white",
            command=lambda: self.buy_luck(cost=100, bonus=0.5),
        )
        self.buy_luck_1.pack(fill="x", pady=3)

        # Upgrade Tier 2
        self.buy_luck_2 = tk.Button(
            shop_frame,
            text="+2.0x Luck (Cost: 350 Coins)",
            font=("Arial", 10, "bold"),
            bg="#8e44ad",
            fg="white",
            command=lambda: self.buy_luck(cost=350, bonus=2.0),
        )
        self.buy_luck_2.pack(fill="x", pady=3)

    def draw_regular_slime(self, fill_color, shine_color):
        """Draws the standard teardrop slime scaled to fit the 200x200 game canvas."""
        self.canvas.delete("all")
        s = 200 / 300  # Scale factor from 300x300 to 200x200

        # 1. Main Body
        raw_body = [
            150, 25, 162, 100, 235, 130, 255, 200, 215, 245,
            150, 250, 85, 245, 45, 200, 65, 130, 138, 100
        ]
        body_points = [coord * s for coord in raw_body]
        self.canvas.create_polygon(
            body_points, fill=fill_color, outline="#00008B", width=2, smooth=True
        )

        # 2. Glossy Highlight (Uses each blob's custom shine_color!)
        raw_highlight = [118, 114, 125, 118, 104, 146, 84, 142]
        highlight_points = [coord * s for coord in raw_highlight]
        self.canvas.create_polygon(
            highlight_points, fill=shine_color, outline="", smooth=True
        )

        # 3. Eyes
        self.canvas.create_oval(104*s, 152*s, 146*s, 194*s, fill="white", outline="black", width=2)
        self.canvas.create_oval(120*s, 166*s, 136*s, 182*s, fill="black")

        self.canvas.create_oval(154*s, 152*s, 196*s, 194*s, fill="white", outline="black", width=2)
        self.canvas.create_oval(164*s, 166*s, 180*s, 182*s, fill="black")

        # 4. Iconic Wide Smile
        self.canvas.create_arc(
            95*s, 155*s, 205*s, 225*s,
            start=200, extent=140, style=tk.ARC, outline="#DC143C", width=4
        )

    def draw_king_slime(self, fill_color, shine_color):
        """Draws the detailed King Slime (or God Blob) scaled to fit the 200x200 game canvas."""
        self.canvas.delete("all")
        s = 0.5  # Scale factor from ~380x400 to 200x200
        ox = 5   # Slight horizontal centering offset

        def p(coords):
            return [c * s + (ox if i % 2 == 0 else 0) for i, c in enumerate(coords)]

        # 1. Crown Dome
        self.canvas.create_oval(95*s+ox, 58*s, 285*s+ox, 195*s, fill="#48A868", outline="#1A1A1A", width=2)
        self.canvas.create_polygon(
            p([142, 66, 110, 92, 98, 145, 130, 145, 140, 95]),
            fill="#6A5ACD", outline="#1A1A1A", width=1, smooth=True
        )
        self.canvas.create_polygon(
            p([238, 66, 270, 92, 282, 145, 250, 145, 240, 95]),
            fill="#6A5ACD", outline="#1A1A1A", width=1, smooth=True
        )
        self.canvas.create_oval(145*s+ox, 62*s, 235*s+ox, 185*s, fill="#48A868", outline="#1A1A1A", width=1)

        # 2. Gold Spire
        self.canvas.create_oval(152*s+ox, 52*s, 228*s+ox, 68*s, fill="#DAA520", outline="#1A1A1A", width=1)
        self.canvas.create_oval(168*s+ox, 42*s, 212*s+ox, 58*s, fill="#FFD700", outline="#1A1A1A", width=1)
        self.canvas.create_polygon(
            p([182, 46, 190, 10, 198, 46]),
            fill="#FFD700", outline="#1A1A1A", width=1
        )

        # 3. Massive Body
        body_points = p([
            190, 135, 270, 148, 345, 200, 365, 290, 305, 368,
            190, 380, 75, 368, 15, 290, 35, 200, 110, 148
        ])
        self.canvas.create_polygon(
            body_points, fill=fill_color, outline="#1A1A1A", width=2, smooth=True
        )

        # 4. Glossy Highlights (Uses shine_color!)
        self.canvas.create_oval(62*s+ox, 195*s, 92*s+ox, 220*s, fill=shine_color, outline="")
        self.canvas.create_polygon(
            p([295, 330, 318, 305, 330, 315, 308, 342]),
            fill=shine_color, outline="", smooth=True
        )

        # 5. Gold Crown Rim & Spikes
        crown_points = p([
            90, 145, 78, 112, 110, 128, 120, 98, 155, 122, 190, 88,
            225, 122, 260, 98, 270, 128, 302, 112, 290, 145
        ])
        self.canvas.create_polygon(
            crown_points, fill="#E5B822", outline="#1A1A1A", width=1, joinstyle=tk.ROUND
        )
        self.canvas.create_polygon(
            p([88, 142, 190, 132, 292, 142, 294, 156, 190, 146, 86, 156]),
            fill="#E5B822", outline="#1A1A1A", width=1, smooth=True
        )

        spike_tips = [
            (78, 112, 7), (120, 98, 8), (190, 88, 9), (260, 98, 8), (302, 112, 7)
        ]
        for x, y, r in spike_tips:
            cx, cy, cr = x*s+ox, y*s, r*s
            self.canvas.create_oval(cx - cr, cy - cr, cx + cr, cy + cr, fill="#FFD700", outline="#1A1A1A", width=1)

        # 6. Circular Eyes
        self.canvas.create_oval(160*s+ox, 162*s, 186*s+ox, 188*s, fill="white", outline="#1A1A1A", width=1)
        self.canvas.create_oval(170*s+ox, 172*s, 176*s+ox, 178*s, fill="black")

        self.canvas.create_oval(194*s+ox, 162*s, 220*s+ox, 188*s, fill="white", outline="#1A1A1A", width=1)
        self.canvas.create_oval(204*s+ox, 172*s, 210*s+ox, 178*s, fill="black")

        # 7. Open Pink Mouth & Dimples
        mouth_points = p([
            146, 195, 168, 204, 190, 206, 212, 204,
            234, 195, 218, 218, 190, 224, 162, 218
        ])
        self.canvas.create_polygon(mouth_points, fill="#1A1A1A", outline="#1A1A1A", width=1, smooth=True)

        tongue_points = p([152, 203, 190, 210, 228, 203, 214, 218, 190, 223, 166, 218])
        self.canvas.create_polygon(tongue_points, fill="#E87A7A", outline="", smooth=True)
        self.canvas.create_polygon(mouth_points, fill="", outline="#1A1A1A", width=1, smooth=True)

        self.canvas.create_arc(120*s+ox, 176*s, 146*s+ox, 214*s, start=290, extent=140, style=tk.ARC, outline="#1A1A1A", width=1)
        self.canvas.create_arc(234*s+ox, 176*s, 260*s+ox, 214*s, start=110, extent=140, style=tk.ARC, outline="#1A1A1A", width=1)


    def draw_angel_slime(self, fill_color, shine_color):
        """Draws an Angel Slime with feathered wings behind it and a floating halo."""
        self.canvas.delete("all")
        s = 200 / 300  # Scale factor from 300x300 to 200x200

        # 0. Feathered Wings (Drawn BEFORE the body so they sit behind the slime)
        # Left Wing
        raw_left_wing = [
            80, 145,   # Shoulder attachment
            25, 95,    # Upper wing tip
            15, 125,   # Top feather edge
            40, 140,   # Feather notch 1
            18, 155,   # Middle feather tip
            45, 165,   # Feather notch 2
            30, 180,   # Bottom feather tip
            75, 185    # Lower attachment
        ]
        self.canvas.create_polygon(
            [c * s for c in raw_left_wing],
            fill="#FFFFFF", outline="#87CEFA", width=2, smooth=True
        )

        # Right Wing
        raw_right_wing = [
            220, 145,  # Shoulder attachment
            275, 95,   # Upper wing tip
            285, 125,  # Top feather edge
            260, 140,  # Feather notch 1
            282, 155,  # Middle feather tip
            255, 165,  # Feather notch 2
            270, 180,  # Bottom feather tip
            225, 185   # Lower attachment
        ]
        self.canvas.create_polygon(
            [c * s for c in raw_right_wing],
            fill="#FFFFFF", outline="#87CEFA", width=2, smooth=True
        )

        # 1. Main Body (Shifted down slightly so the halo has room at the top)
        raw_body = [
            150, 42, 162, 112, 235, 140, 255, 208, 215, 252,
            150, 257, 85, 252, 45, 208, 65, 140, 138, 112
        ]
        body_points = [coord * s for coord in raw_body]
        self.canvas.create_polygon(
            body_points, fill=fill_color, outline="#00008B", width=2, smooth=True
        )

        # 2. Glossy Highlight
        raw_highlight = [118, 126, 125, 130, 104, 158, 84, 154]
        highlight_points = [coord * s for coord in raw_highlight]
        self.canvas.create_polygon(
            highlight_points, fill=shine_color, outline="", smooth=True
        )

        # 3. Eyes
        self.canvas.create_oval(104*s, 162*s, 146*s, 204*s, fill="white", outline="black", width=2)
        self.canvas.create_oval(120*s, 176*s, 136*s, 192*s, fill="black")

        self.canvas.create_oval(154*s, 162*s, 196*s, 204*s, fill="white", outline="black", width=2)
        self.canvas.create_oval(164*s, 176*s, 180*s, 192*s, fill="black")

        # 4. Iconic Wide Smile
        self.canvas.create_arc(
            95*s, 165*s, 205*s, 235*s,
            start=200, extent=140, style=tk.ARC, outline="#DC143C", width=4
        )

        # 5. Floating Golden Halo (Drawn above the top tip)
        self.canvas.create_oval(
            115*s, 14*s, 185*s, 30*s,
            fill="", outline="#FFD700", width=4
        )
        # Thin inner highlight on the halo
        self.canvas.create_oval(
            117*s, 15*s, 183*s, 29*s,
            fill="", outline="#FFFACD", width=1
        )
        
      
       
  


       
    def buy_luck(self, cost, bonus):
        if self.total_coins >= cost:
            self.total_coins -= cost
            self.luck_multiplier = round(self.luck_multiplier + bonus, 2)

            self.coins_header.config(text=f"Total Coins: {self.total_coins}")
            self.luck_header.config(text=f"Luck Multiplier: {self.luck_multiplier}x")
            self.shop_status.config(
                text=f"Purchased +{bonus}x Luck!", fg="#2ecc71"
            )
        else:
            needed = cost - self.total_coins
            self.shop_status.config(
                text=f"Not enough coins! Need {needed} more.", fg="#e74c3c"
            )

    def roll_blob(self):
        blob_names = list(RARITY_WEIGHTS.keys())
        adjusted_weights = []

        for name in blob_names:
            base_weight = RARITY_WEIGHTS[name]
            rarity = BLOB_TYPES[name]["rarity"]
            if rarity in LUCK_AFFECTED_RARITIES:
                adjusted_weights.append(base_weight * self.luck_multiplier)
            else:
                adjusted_weights.append(base_weight)

        chosen_blob = random.choices(blob_names, weights=adjusted_weights, k=1)[0]
        blob_info = BLOB_TYPES[chosen_blob]

        rarity = blob_info["rarity"]
        enemy_hp = blob_info["enemyHp"]
        coins_won = blob_info["CoinsWon"]
        color = blob_info["color"]
        shine = blob_info["shine"]

        # Update total coins
        self.total_coins += coins_won
        self.coins_header.config(text=f"Total Coins: {self.total_coins}")

        # Draw the custom Slime shape with its custom body and shine colors
        if chosen_blob in "King_Blob":
            self.draw_king_slime(color, shine)
        elif chosen_blob in "Angel_Blob":
            self.draw_angel_slime(color,shine)
        else:
            self.draw_regular_slime(color, shine)

        # Update Labels
        display_name = chosen_blob.replace("_", " ")
        self.name_label.config(text=f"A {display_name} appeared!", fg=color)
        self.rarity_label.config(text=f"Rarity: {rarity}")
        self.stats_label.config(
            text=f"Coins Won: +{coins_won}  |  Enemy HP: {enemy_hp}"
        )


def main():
    root = tk.Tk()
    app = BlobGambleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

