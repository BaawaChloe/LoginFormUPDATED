import tkinter as tk
from tkinter import messagebox
from supabase import create_client
from tkinter import *
from tkinter import ttk, messagebox


SUPABASE_URL = "https://rfompiprnbplunnodzys.supabase.co"
SUPABASE_KEY = "sb_publishable_SmjiijjJNTopYxtWErihQQ_Snx_CwKB"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


current_user = None
factor_id = None


window = tk.Tk()
window.title("Secure Login System")
window.geometry("420x500")
window.configure(bg="#222222")
window.resizable(False, False)


def clear_screen():
    for widget in window.winfo_children():
        widget.destroy()


def get_value(data, key, default=None):
    if isinstance(data, dict):
        return data.get(key, default)

    return getattr(data, key, default)



def title(text):
    tk.Label(
        window,
        text=text,
        font=("Arial", 20, "bold"),
        bg="#222222",
        fg="white"
    ).pack(pady=25)


# LOGIN SCREEN
def login_screen():
    clear_screen()
    title("LOGIN SYSTEM")

    tk.Label(window, text="Email",
             bg="#222222", fg="white").pack()

    email = tk.Entry(window, font=("Arial", 12), width=30)
    email.pack(pady=8)

    tk.Label(window, text="Password",
             bg="#222222", fg="white").pack()

    password = tk.Entry(window, show="*", font=("Arial", 12), width=30)
    password.pack(pady=8)

    def login():
        global current_user, factor_id

        user_email = email.get().strip()
        user_password = password.get()
        factor_id = None

        if user_email == "" or user_password == "":
            messagebox.showwarning("Warning", "Fill in all fields!")
            return

        try:
            response = supabase.auth.sign_in_with_password({
                "email": user_email,
                "password": user_password
            })

            current_user = response.user

            # CHECK MFA FACTORS
            factors_response = supabase.auth.mfa.list_factors()

            # The Python SDK returns an MFA response object directly.
            # Its verified TOTP factors are in the .totp attribute.
            totp_factors = get_value(factors_response, "totp", [])

            verified_factors = []

            for factor in totp_factors:
                if get_value(factor, "status") == "verified":
                    verified_factors.append(factor)

            if len(verified_factors) > 0:
                factor_id = get_value(verified_factors[0], "id")
                mfa_screen()

            else:
                setup_mfa()

        except Exception as error:
            messagebox.showerror("Login Failed", str(error))

    tk.Button(
        window,
        text="LOGIN",
        width=25,
        bg="#3498db",
        fg="white",
        command=login
    ).pack(pady=20)

    tk.Button(
        window,
        text="REGISTER ACCOUNT",
        width=25,
        command=register_screen
    ).pack()


# REGISTER SCREEN
def register_screen():
    clear_screen()
    title("CREATE ACCOUNT")

    tk.Label(window, text="Username",
             bg="#222222", fg="white").pack()

    username = tk.Entry(window, width=30, font=("Arial", 12))
    username.pack(pady=5)

    tk.Label(window, text="Email",
             bg="#222222", fg="white").pack()

    email = tk.Entry(window, width=30, font=("Arial", 12))
    email.pack(pady=5)

    tk.Label(window, text="Password",
             bg="#222222", fg="white").pack()

    password = tk.Entry(window, show="*", width=30, font=("Arial", 12))
    password.pack(pady=5)

    def register():
        user = username.get().strip()
        user_email = email.get().strip()
        user_password = password.get()

        if user == "" or user_email == "" or user_password == "":
            messagebox.showwarning("Warning", "Fill in all fields!")
            return

        if len(user_password) < 8:
            messagebox.showwarning(
                "Warning", "Password must be at least 8 characters!"
            )
            return

        try:
            response = supabase.auth.sign_up({
                "email": user_email,
                "password": user_password,
                "options": {
                    "data": {
                        "username": user
                    }
                }
            })

            messagebox.showinfo(
                "Registration",
                "Account created!\n\n"
                "Please check your email and verify your account "
                "before logging in."
            )

            login_screen()

        except Exception as error:
            messagebox.showerror("Registration Failed", str(error))

    tk.Button(
        window,
        text="REGISTER",
        width=25,
        bg="#27ae60",
        fg="white",
        command=register
    ).pack(pady=20)

    tk.Button(
        window,
        text="BACK TO LOGIN",
        width=25,
        command=login_screen
    ).pack()


# MFA SETUP SCREEN
def setup_mfa():
    global factor_id

    clear_screen()
    title("SET UP MFA")

    tk.Label(
        window,
        text="Secure your account with an\nAuthenticator App.",
        bg="#222222",
        fg="white",
        font=("Arial", 11)
    ).pack(pady=10)

    try:
        response = supabase.auth.mfa.enroll({
            "factor_type": "totp",
            "friendly_name": "My Authenticator"
        })

        # The enroll response also exposes its fields directly (no .data).
        factor_id = get_value(response, "id")
        totp = get_value(response, "totp")
        secret = get_value(totp, "secret")

        if not factor_id or not secret:
            raise Exception("Supabase did not return the MFA factor ID or secret.")

        tk.Label(
            window,
            text="Your MFA Secret Key:",
            bg="#222222",
            fg="white"
        ).pack(pady=10)

        secret_entry = tk.Entry(
            window,
            width=35,
            justify="center"
        )
        secret_entry.insert(0, secret)
        secret_entry.configure(state="readonly")
        secret_entry.pack(pady=5)

        tk.Button(
            window,
            text="COPY SECRET",
            command=lambda: copy_secret(secret)
        ).pack(pady=5)

        tk.Label(
            window,
            text="1. Open Google Authenticator.\n"
                 "2. Add a new account manually.\n"
                 "3. Enter the secret key above.\n"
                 "4. Enter the 6-digit code below.",
            bg="#222222",
            fg="white",
            justify="left"
        ).pack(pady=15)

        tk.Label(
            window,
            text="Verification Code",
            bg="#222222",
            fg="white"
        ).pack()

        code = tk.Entry(window, width=20, justify="center")
        code.pack(pady=8)

        def verify_setup():
            verification_code = code.get().strip()

            if len(verification_code) != 6 or not verification_code.isdigit():
                messagebox.showwarning("Invalid Code", "Enter the 6-digit code from your authenticator app.")
                return

            try:
                supabase.auth.mfa.challenge_and_verify({
                    "factor_id": factor_id,
                    "code": verification_code
                })

                messagebox.showinfo(
                    "Success",
                    "MFA successfully activated!"
                )

                dashboard()

            except Exception as error:
                messagebox.showerror("MFA Failed", str(error))

        tk.Button(
            window,
            text="VERIFY MFA",
            width=25,
            bg="#27ae60",
            fg="white",
            command=verify_setup
        ).pack(pady=15)

    except Exception as error:
        messagebox.showerror("MFA Setup Error", str(error))
        login_screen()



def copy_secret(secret):
    window.clipboard_clear()
    window.clipboard_append(secret)
    messagebox.showinfo("Copied", "MFA secret copied!")


# MFA LOGIN SCREEN
def mfa_screen():
    clear_screen()
    title("MFA VERIFICATION")

    tk.Label(
        window,
        text="Enter the 6-digit code\nfrom your Authenticator App.",
        bg="#222222",
        fg="white"
    ).pack(pady=15)

    code = tk.Entry(
        window,
        width=20,
        font=("Arial", 16),
        justify="center"
    )
    code.pack(pady=15)

    def verify():
        global factor_id

        verification_code = code.get().strip()

        if len(verification_code) != 6 or not verification_code.isdigit():
            messagebox.showwarning("Invalid Code", "Enter the 6-digit code from your authenticator app.")
            return

        try:
            supabase.auth.mfa.challenge_and_verify({
                "factor_id": factor_id,
                "code": verification_code
            })

            messagebox.showinfo(
                "Success",
                "MFA Verification Successful!"
            )

            dashboard()

        except Exception as error:
            messagebox.showerror("Verification Failed", str(error))

    tk.Button(
        window,
        text="VERIFY CODE",
        width=25,
        bg="#3498db",
        fg="white",
        command=verify
    ).pack(pady=15)

    tk.Button(
        window,
        text="CANCEL",
        width=25,
        command=cancel_login
    ).pack()


# CANCEL LOGIN
def cancel_login():
    global current_user, factor_id

    try:
        supabase.auth.sign_out()
    except Exception as error:
        messagebox.showerror("Logout Failed", str(error))
    finally:
        current_user = None
        factor_id = None
        login_screen()


# DASHBOARD
def dashboard():
    clear_screen()

    title("DASHBOARD")

    user_email = get_value(current_user, "email", "User")

    tk.Label(
        window,
        text="Welcome!",
        font=("Arial", 18, "bold"),
        bg="#222222",
        fg="#3498db"
    ).pack(pady=15)

    tk.Label(
        window,
        text=user_email,
        font=("Arial", 12),
        bg="#222222",
        fg="white"
    ).pack(pady=10)

    tk.Label(
        window,
        text="Your account is secured with MFA.",
        bg="#222222",
        fg="#27ae60"
    ).pack(pady=10)

    def logout():
        global current_user, factor_id

        try:
            supabase.auth.sign_out()

            current_user = None
            factor_id = None

            messagebox.showinfo("Logout", "Successfully logged out!")

            login_screen()

        except Exception as error:
            messagebox.showerror("Logout Failed", str(error))

    tk.Button(
        window,
        text="LOGOUT",
        width=25,
        bg="#e74c3c",
        fg="white",
        command=logout
    ).pack(pady=30)


# START PROGRAM
login_screen()
window.mainloop()