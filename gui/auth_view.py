import tkinter as tk
from tkinter import messagebox
from typing import Callable, Optional

from utils.firebase_client import FirebaseClient, FirebaseAuthError
from utils.validators import validate_email, validate_password_strength, validate_username
from utils.config import (
    BG_COLOR, FRAME_BG, BUTTON_BG, BUTTON_HOVER, ACCENT_COLOR, ACCENT_HOVER,
    TEXT_COLOR, TEXT_SECONDARY, FONT_TITLE, FONT_HEADER, FONT_BODY,
    COLOR_O, COLOR_X # Using O (Fuchsia) and X (Cyan) for glowing borders
)

class AuthView(tk.Frame):
    """
    Upgraded Authentication View with Neon/Glassmorphism-inspired aesthetic.
    """
    def __init__(self, parent: tk.Widget, on_auth_success: Callable[[dict], None]):
        super().__init__(parent, bg=BG_COLOR)
        self.on_auth_success = on_auth_success
        self.firebase = FirebaseClient()
        
        self.failed_attempts = 0
        self.lockout_time = 0
        
        self.create_widgets()

    def create_widgets(self):
        # Center the login box using empty flexible frames
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(2, weight=1)

        # The central "glass" box with curved corners using a Canvas
        self.canvas_bg = tk.Canvas(self, bg=BG_COLOR, highlightthickness=0)
        self.canvas_bg.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
        
        # We put the actual login frame inside the canvas using window_create
        self.login_box = tk.Frame(self.canvas_bg, bg=FRAME_BG, padx=40, pady=40)
        self.canvas_window = self.canvas_bg.create_window(0, 0, window=self.login_box, anchor="nw")
        
        # Draw rounded rectangle behind it
        self.login_box.bind("<Configure>", self._draw_rounded_bg)

        # Title
        self.title_label = tk.Label(
            self.login_box, text="Tic Tac Toe Login", font=("Segoe UI", 24, "bold"), fg=TEXT_COLOR, bg=FRAME_BG
        )
        self.title_label.pack(pady=(0, 30), anchor="w")
        
        # Username Frame (Only for Signup)
        self.username_container = tk.Frame(self.login_box, bg=FRAME_BG)
        tk.Label(self.username_container, text="Username", font=("Segoe UI", 11), fg=TEXT_SECONDARY, bg=FRAME_BG).pack(anchor="w", pady=(0, 5))
        # Username border frame (Grey)
        self.username_border = tk.Frame(self.username_container, bg=BUTTON_BG, padx=2, pady=2)
        self.username_border.pack(fill="x")
        self.username_entry = tk.Entry(self.username_border, bg="#1e293b", fg=TEXT_COLOR, font=("Segoe UI", 12), insertbackground=TEXT_COLOR, width=35, relief="flat")
        self.username_entry.pack(fill="x", ipady=8, padx=5)

        # Email Frame
        self.email_container = tk.Frame(self.login_box, bg=FRAME_BG)
        self.email_container.pack(fill="x", pady=(0, 20))
        tk.Label(self.email_container, text="Email", font=("Segoe UI", 11), fg=TEXT_SECONDARY, bg=FRAME_BG).pack(anchor="w", pady=(0, 5))
        
        # Email border frame (Neon Purple/Fuchsia)
        self.email_border = tk.Frame(self.email_container, bg=COLOR_O, padx=2, pady=2)
        self.email_border.pack(fill="x")
        self.email_entry = tk.Entry(self.email_border, bg="#1e293b", fg=TEXT_COLOR, font=("Segoe UI", 12), insertbackground=TEXT_COLOR, width=35, relief="flat")
        self.email_entry.pack(fill="x", ipady=8, padx=5)
        
        # Password Frame
        self.password_container = tk.Frame(self.login_box, bg=FRAME_BG)
        self.password_container.pack(fill="x", pady=(0, 5))
        tk.Label(self.password_container, text="Password", font=("Segoe UI", 11), fg=TEXT_SECONDARY, bg=FRAME_BG).pack(anchor="w", pady=(0, 5))
        
        # Password border frame (Neon Cyan)
        self.password_border = tk.Frame(self.password_container, bg=COLOR_X, padx=2, pady=2)
        self.password_border.pack(fill="x")
        # Inner frame to hold entry + toggle side by side
        self.password_inner = tk.Frame(self.password_border, bg="#1e293b")
        self.password_inner.pack(fill="x")
        self.password_entry = tk.Entry(self.password_inner, bg="#1e293b", fg=TEXT_COLOR, font=("Segoe UI", 12), insertbackground=TEXT_COLOR, show="*", relief="flat", bd=0)
        self.password_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(5, 0))
        self.password_entry.bind("<KeyRelease>", self._on_password_typing)
        
        # Show/Hide Password Toggle Button (inside the input box)
        self.btn_show_pass = tk.Button(
            self.password_inner, text="👁", bg="#1e293b", fg=TEXT_SECONDARY,
            activebackground="#1e293b", activeforeground=TEXT_COLOR,
            font=("Segoe UI", 12), relief="flat", command=self._toggle_password_visibility,
            cursor="hand2", bd=0
        )
        self.btn_show_pass.pack(side="right", padx=(0, 5))
        
        # Password Hint
        self.password_hint_label = tk.Label(self.login_box, text="", font=("Segoe UI", 9), fg="red", bg=FRAME_BG, wraplength=300, justify="left")
        self.password_hint_label.pack(fill="x", pady=(5, 5))
        
        # Forgot Password Link
        self.btn_forgot_pass = tk.Button(
            self.login_box, text="Forgot Password?", bg=FRAME_BG, fg="#818cf8",
            activebackground=FRAME_BG, activeforeground="#a5b4fc",
            font=("Segoe UI", 9, "underline"), relief="flat", command=self._handle_forgot_password, cursor="hand2"
        )
        self.btn_forgot_pass.pack(anchor="e", pady=(0, 10))
        
        # Solid Purple Login Button
        self.btn_login = tk.Button(
            self.login_box, text="Login", bg="#8b5cf6", fg="white", # Violet 500
            activebackground="#7c3aed", activeforeground="white", # Violet 600
            font=("Segoe UI", 12, "bold"), relief="flat", command=self._handle_login, cursor="hand2"
        )
        self.btn_login.pack(fill="x", ipady=8, pady=(0, 15))
        
        # Outlined "Create new account" Button
        # To make an outlined button in Tkinter, we use a padded frame
        self.toggle_border = tk.Frame(self.login_box, bg="#475569", padx=1, pady=1) # Slate 600 outline
        self.toggle_border.pack(fill="x")
        self.btn_toggle_mode = tk.Button(
            self.toggle_border, text="Create new account", bg=FRAME_BG, fg=TEXT_SECONDARY,
            activebackground=BUTTON_BG, activeforeground=TEXT_COLOR,
            font=("Segoe UI", 11), relief="flat", command=self._toggle_mode, cursor="hand2"
        )
        self.btn_toggle_mode.pack(fill="x", ipady=6)
        
        self.is_signup = False
        
        # Status Label
        self.status_label = tk.Label(self.login_box, text="", font=("Segoe UI", 10), fg="red", bg=FRAME_BG, wraplength=300)
        self.status_label.pack(pady=(15, 0))

    def _draw_rounded_bg(self, event):
        self.canvas_bg.delete("rounded")
        w = event.width
        h = event.height
        r = 25 # Corner radius
        
        # Resize canvas to match the frame
        self.canvas_bg.config(width=w, height=h)
        
        self.canvas_bg.create_polygon(
            r, 0, r, 0, w-r, 0, w-r, 0, w, 0, w, r, w, r, w, h-r, w, h-r, w, h, w-r, h, w-r, h, r, h, r, h, 0, h, 0, h-r, 0, h-r, 0, r, 0, r, 0, 0,
            fill=FRAME_BG, smooth=True, tags="rounded"
        )
        # Put the frame window on top of the drawing
        self.canvas_bg.tag_lower("rounded")

    def _toggle_mode(self):
        self.is_signup = not self.is_signup
        self.status_label.config(text="")
        self.password_hint_label.config(text="")
        
        if self.is_signup:
            self.title_label.config(text="Create Account")
            self.btn_login.config(text="Sign Up", command=self._handle_signup)
            self.btn_toggle_mode.config(text="Already have an account? Login")
            self.username_container.pack(before=self.email_container, fill="x", pady=(0, 20))
            self.btn_forgot_pass.pack_forget() # Hide forgot password in signup mode
            self._on_password_typing(None) # Trigger initial hint state
        else:
            self.title_label.config(text="Tic Tac Toe Login")
            self.btn_login.config(text="Login", command=self._handle_login)
            self.btn_toggle_mode.config(text="Create new account")
            self.username_container.pack_forget()
            self.btn_forgot_pass.pack(after=self.password_hint_label, anchor="e", pady=(0, 10))

    def _toggle_password_visibility(self):
        if self.password_entry.cget("show") == "*":
            self.password_entry.config(show="")
            self.btn_show_pass.config(text="🙈")
        else:
            self.password_entry.config(show="*")
            self.btn_show_pass.config(text="👁")

    def _handle_forgot_password(self):
        email = self.email_entry.get().strip()
        
        if not validate_email(email):
            self.status_label.config(text="Please enter your email above first.", fg="#ef4444")
            return
        
        self.status_label.config(text="Sending reset link...", fg=TEXT_SECONDARY)
        self.update()
        
        try:
            self.firebase.send_password_reset_email(email)
            self.status_label.config(text=f"Password reset email sent to {email}! Check your inbox.", fg="#10b981")
        except FirebaseAuthError as e:
            self.status_label.config(text=f"Reset failed: {str(e)}", fg="#ef4444")

    def _on_password_typing(self, event):
        if not self.is_signup:
            self.password_hint_label.config(text="")
            return
            
        password = self.password_entry.get()
        if not password:
            self.password_hint_label.config(text="Need 8-12 chars, upper, lower, num, symbol.", fg="#ef4444")
            return
            
        valid, msg = validate_password_strength(password)
        if valid:
            self.password_hint_label.config(text="Strong password!", fg="#10b981") # Emerald 500
        else:
            self.password_hint_label.config(text=f"Weak: {msg}", fg="#ef4444") # Red 500

    def _handle_login(self):
        if self.failed_attempts >= 5:
            messagebox.showwarning("Locked Out", "Too many failed attempts. Please try again later.")
            return

        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not validate_email(email):
            self.status_label.config(text="Invalid email format.", fg="#ef4444")
            return
            
        if not password:
            self.status_label.config(text="Password cannot be empty.", fg="#ef4444")
            return
            
        self.status_label.config(text="Logging in...", fg=TEXT_SECONDARY)
        self.update()
        
        try:
            user_data = self.firebase.sign_in_with_email_and_password(email, password)
            self.failed_attempts = 0
            self.status_label.config(text="Login successful!", fg="#10b981")
            user_data['username'] = email.split('@')[0]
            self.on_auth_success(user_data)
        except FirebaseAuthError as e:
            self.failed_attempts += 1
            err_msg = str(e)
            if "EMAIL_NOT_VERIFIED" in err_msg:
                self.status_label.config(text="Please verify your email before logging in.", fg="#ef4444")
            else:
                self.status_label.config(text=f"Login failed: {err_msg}", fg="#ef4444")
                
            if self.failed_attempts >= 5:
                self.btn_login.config(state="disabled")
                self.status_label.config(text="Too many failed attempts. Login disabled.", fg="#ef4444")

    def _handle_signup(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        username = self.username_entry.get().strip()
        
        valid_user, user_msg = validate_username(username)
        if not valid_user:
            self.status_label.config(text=user_msg, fg="#ef4444")
            return
            
        if not validate_email(email):
            self.status_label.config(text="Invalid email format.", fg="#ef4444")
            return
            
        valid_pass, pass_msg = validate_password_strength(password)
        if not valid_pass:
            self.status_label.config(text=pass_msg, fg="#ef4444")
            return
            
        self.status_label.config(text="Creating account...", fg=TEXT_SECONDARY)
        self.update()
        
        try:
            self.firebase.sign_up_with_email_and_password(email, password)
            self.status_label.config(text="Account created! Please check your email to verify.", fg="#10b981")
            self._toggle_mode() # Switch back to login
        except FirebaseAuthError as e:
            self.status_label.config(text=f"Signup failed: {str(e)}", fg="#ef4444")
