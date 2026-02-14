# =====================================================
# MAGIC AI WATER QUALITY SYSTEM
# Voice ONLY for UNSAFE Water
# =====================================================

import tkinter as tk
from tkinter import messagebox
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import pyttsx3
import warnings

warnings.filterwarnings("ignore")

# =====================================================
# FEMALE VOICE SETUP
# =====================================================

engine = pyttsx3.init()

voices = engine.getProperty('voices')

# Try selecting female voice
for voice in voices:
    if "female" in voice.name.lower() or "zira" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break
else:
    if len(voices) > 1:
        engine.setProperty('voice', voices[1].id)

engine.setProperty('rate', 135)
engine.setProperty('volume', 1.0)

def speak(message):
    engine.say(message)
    engine.runAndWait()

# =====================================================
# LOAD DATA & TRAIN MODEL
# =====================================================

data = pd.read_csv("water_potability.csv")
data.fillna(data.mean(), inplace=True)

X = data.drop("Potability", axis=1)
y = data["Potability"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier()
model.fit(X_train, y_train)

# =====================================================
# AI EXPLANATION FUNCTION
# =====================================================

def explain_water_quality(values):
    reasons = []

    ph = values["ph"].values[0]
    hardness = values["Hardness"].values[0]
    turbidity = values["Turbidity"].values[0]
    solids = values["Solids"].values[0]

    if ph < 6.5:
        reasons.append("The pH level is too acidic")
    elif ph > 8.5:
        reasons.append("The pH level is too alkaline")

    if hardness > 300:
        reasons.append("Water hardness is very high")

    if turbidity > 5:
        reasons.append("Turbidity is high and water looks cloudy")

    if solids > 1000:
        reasons.append("Total dissolved solids are too high")

    if len(reasons) == 0:
        return "Water parameters crossed safe limits."

    return ". ".join(reasons) + "."

# =====================================================
# CREATE WINDOW
# =====================================================

root = tk.Tk()
root.title("Magic AI Water Monitoring System")
root.geometry("600x720")
root.configure(bg="#e6f7ff")

# =====================================================
# FLASHING ALERT
# =====================================================

flashing = False

def flash_alert():
    global flashing
    if flashing:
        current_color = result_label.cget("fg")
        new_color = "red" if current_color == "white" else "white"
        result_label.config(fg=new_color)
        root.after(500, flash_alert)

# =====================================================
# PREDICTION FUNCTION
# =====================================================

def predict_water():
    global flashing

    try:
        values = pd.DataFrame([{
            "ph": float(entry_ph.get()),
            "Hardness": float(entry_hardness.get()),
            "Solids": float(entry_solids.get()),
            "Chloramines": float(entry_chloramines.get()),
            "Sulfate": float(entry_sulfate.get()),
            "Conductivity": float(entry_conductivity.get()),
            "Organic_carbon": float(entry_organic.get()),
            "Trihalomethanes": float(entry_trihalo.get()),
            "Turbidity": float(entry_turbidity.get())
        }])

        prediction = model.predict(values)

        flashing = False
        result_label.config(fg="black")

        explanation = explain_water_quality(values)

        # ================= SAFE =================
        if prediction[0] == 1:
            result_label.config(
                text="✅ Water is SAFE for Drinking",
                fg="green"
            )

            messagebox.showinfo(
                "Water Quality Status",
                "Water is SAFE for drinking.\n\nAI Analysis:\n" + explanation
            )

        # ================= UNSAFE =================
        else:
            result_label.config(
                text="🚨 ALERT! Water is NOT SAFE",
                fg="red"
            )

            flashing = True
            flash_alert()
            root.bell()

            messagebox.showwarning(
                "Unsafe Water Detected!",
                "⚠ Water is NOT SAFE for drinking!\n\nAI Reasons:\n" + explanation
            )

            # 🔊 SPEAK ONLY WHEN UNSAFE
            speak("Warning! Water is not safe for drinking. " + explanation)

    except:
        messagebox.showerror(
            "Input Error",
            "Please enter valid numeric values!"
        )

# =====================================================
# UI DESIGN
# =====================================================

title = tk.Label(root,
                 text="MAGIC AI SMART WATER MONITORING SYSTEM",
                 font=("Arial", 16, "bold"),
                 bg="#e6f7ff",
                 fg="#003366")
title.pack(pady=15)

frame = tk.Frame(root, bg="#e6f7ff")
frame.pack()

def create_label_entry(row, text):
    label = tk.Label(frame,
                     text=text,
                     font=("Arial", 11),
                     bg="#e6f7ff")
    label.grid(row=row, column=0, pady=6, sticky="w")

    entry = tk.Entry(frame, width=22)
    entry.grid(row=row, column=1, pady=6, padx=10)
    return entry

entry_ph = create_label_entry(0, "pH")
entry_hardness = create_label_entry(1, "Hardness")
entry_solids = create_label_entry(2, "Solids")
entry_chloramines = create_label_entry(3, "Chloramines")
entry_sulfate = create_label_entry(4, "Sulfate")
entry_conductivity = create_label_entry(5, "Conductivity")
entry_organic = create_label_entry(6, "Organic Carbon")
entry_trihalo = create_label_entry(7, "Trihalomethanes")
entry_turbidity = create_label_entry(8, "Turbidity")

predict_btn = tk.Button(root,
                        text="Check Water Quality",
                        command=predict_water,
                        bg="#007acc",
                        fg="white",
                        font=("Arial", 13, "bold"),
                        width=24)
predict_btn.pack(pady=25)

result_label = tk.Label(root,
                        text="",
                        font=("Arial", 15, "bold"),
                        bg="#e6f7ff")
result_label.pack(pady=20)

footer = tk.Label(root,
                  text="Developed by Vijayalakshmi | MCA Final Year Project",
                  font=("Arial", 9),
                  bg="#e6f7ff",
                  fg="gray")
footer.pack(side="bottom", pady=10)

root.mainloop()
