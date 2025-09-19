import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

# ====== Configuration ======
UPLOAD_FOLDER = r"C:\Users\Dell\OneDrive - University of Information Technology\Documents\UiPath\Project\Input"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # create folder if not exists


# ====== Functions ======
def upload_photo():
    file_path = filedialog.askopenfilename(
        title="Select a Photo",
        filetypes=[("Image Files", "*.jpg;*.jpeg;*.png;*.gif;*.bmp")]
    )

    if not file_path:
        return

    try:
        file_name = os.path.basename(file_path)
        dest_path = os.path.join(UPLOAD_FOLDER, file_name)
        shutil.copy(file_path, dest_path)

        status_label.config(text=f"✅ '{file_name}' uploaded successfully!", fg="green")
        messagebox.showinfo("Success", f"Photo '{file_name}' uploaded successfully!")

    except Exception as e:
        status_label.config(text="❌ Upload failed!", fg="red")
        messagebox.showerror("Error", f"Failed to upload photo.\n{e}")


# ====== UI Setup ======
root = tk.Tk()
root.title("📷 Photo Uploader")

# window size & center
window_width, window_height = 400, 250
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
x = (screen_width // 2) - (window_width // 2)
y = (screen_height // 2) - (window_height // 2)
root.geometry(f"{window_width}x{window_height}+{x}+{y}")
root.resizable(False, False)
root.configure(bg="#f5f7fa")  # light background

# ====== Widgets ======
title_label = tk.Label(
    root,
    text="Upload Your Photo",
    font=("Segoe UI", 16, "bold"),
    bg="#f5f7fa",
    fg="#333",
)
title_label.pack(pady=20)

upload_btn = tk.Button(
    root,
    text="Choose Photo",
    command=upload_photo,
    font=("Segoe UI", 12, "bold"),
    bg="#4CAF50",
    fg="white",
    activebackground="#45a049",
    activeforeground="white",
    relief="flat",
    padx=15,
    pady=8,
)
upload_btn.pack(pady=10)

status_label = tk.Label(
    root,
    text="",
    font=("Segoe UI", 11),
    bg="#f5f7fa",
    fg="black",
)
status_label.pack(pady=20)

# Exit button
exit_btn = tk.Button(
    root,
    text="Exit",
    command=root.destroy,
    font=("Segoe UI", 11, "bold"),
    bg="#e74c3c",
    fg="white",
    activebackground="#c0392b",
    activeforeground="white",
    relief="flat",
    padx=12,
    pady=6,
)
exit_btn.pack(side="bottom", pady=10)

root.mainloop()
