import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox


def upload_images():
    files = filedialog.askopenfilenames(title="Upload Images", filetypes=[("Image Files", "*.png *.jpg *.jpeg")])
    if files:
        for file in files:
            ttk.Label(input_files_frame, text=file.split("/")[-1], bootstyle="secondary").pack(fill="x", pady=5)


def clear_files():
    for widget in input_files_frame.winfo_children():
        widget.destroy()


def process_files():
    # Example action for processing files
    messagebox.showinfo("Process", "Files processed successfully!")


def download_files():
    # Example action for downloading files
    messagebox.showinfo("Download", "Processed files downloaded successfully!")


# Create main window
root = ttk.Window(themename="cosmo")
root.title("Modern File Processing App")
root.geometry("900x600")

# Top buttons (Upload & Capture)
top_frame = ttk.Frame(root, padding=10)
top_frame.pack(fill="x", pady=10)

btn_upload_images = ttk.Button(top_frame, text="Upload Images", bootstyle=PRIMARY, command=upload_images)
btn_upload_images.grid(row=0, column=0, padx=10)

btn_upload_videos = ttk.Button(top_frame, text="Upload Videos", bootstyle=PRIMARY)
btn_upload_videos.grid(row=0, column=1, padx=10)

btn_take_photo = ttk.Button(top_frame, text="Take Photo", bootstyle=PRIMARY)
btn_take_photo.grid(row=0, column=2, padx=10)

btn_start_capture = ttk.Button(top_frame, text="Start Capture", bootstyle=PRIMARY)
btn_start_capture.grid(row=0, column=3, padx=10)

# Main content frame
content_frame = ttk.Frame(root, padding=10)
content_frame.pack(fill="both", expand=True)

# Input Files Section
input_frame = ttk.Frame(content_frame, bootstyle="light", padding=10)
input_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

ttk.Label(input_frame, text="Input Files", font=("Segoe UI", 14), bootstyle="default").pack(anchor="w", pady=10)

input_files_frame = ttk.Frame(input_frame, bootstyle="secondary", padding=5)
input_files_frame.pack(fill="both", expand=True)

btn_clear_all = ttk.Button(input_frame, text="Clear All", bootstyle=DANGER, command=clear_files)
btn_clear_all.pack(side="bottom", pady=10)

# Processing Controls Section
output_frame = ttk.Frame(content_frame, bootstyle="light", padding=10)
output_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

ttk.Label(output_frame, text="Processing Controls", font=("Segoe UI", 14), bootstyle="default").pack(anchor="w", pady=10)

processed_files_frame = ttk.Frame(output_frame, bootstyle="secondary", padding=5)
processed_files_frame.pack(fill="both", expand=True)

btn_process_files = ttk.Button(output_frame, text="Process Files", bootstyle=SUCCESS, command=process_files)
btn_process_files.pack(side="top", pady=10)

btn_download_all = ttk.Button(output_frame, text="Download All", bootstyle=PRIMARY, command=download_files)
btn_download_all.pack(side="bottom", pady=10)

# Configure grid weights
content_frame.columnconfigure(0, weight=1)
content_frame.columnconfigure(1, weight=1)

# Run the app
root.mainloop()
