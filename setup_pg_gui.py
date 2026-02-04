"""GUI to input PostgreSQL password and setup database"""
import tkinter as tk
from tkinter import messagebox, ttk
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import threading

def setup_database(username, password, progress_label, root):
    try:
        progress_label.config(text="Connecting to PostgreSQL...")
        root.update()
        
        # Connect as superuser
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user=username,
            password=password,
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        progress_label.config(text="Connected! Setting up OmniFair user...")
        root.update()
        
        # Check if omnifair user exists
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = 'omnifair'")
        user_exists = cursor.fetchone()
        
        if not user_exists:
            cursor.execute("CREATE USER omnifair WITH PASSWORD 'omnifair_password'")
        else:
            cursor.execute("ALTER USER omnifair WITH PASSWORD 'omnifair_password'")
        
        progress_label.config(text="Creating database...")
        root.update()
        
        # Check if omnifair database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'omnifair'")
        db_exists = cursor.fetchone()
        
        if not db_exists:
            cursor.execute("CREATE DATABASE omnifair OWNER omnifair")
        else:
            cursor.execute("ALTER DATABASE omnifair OWNER TO omnifair")
        
        # Grant privileges
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE omnifair TO omnifair")
        
        cursor.close()
        conn.close()
        
        # Test connection with omnifair user
        progress_label.config(text="Testing OmniFair user...")
        root.update()
        
        test_conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="omnifair",
            password="omnifair_password",
            database="omnifair"
        )
        test_conn.close()
        
        progress_label.config(text="✓ Setup Complete!")
        root.update()
        
        messagebox.showinfo("Success", "PostgreSQL setup complete!\n\nUser: omnifair\nDatabase: omnifair\n\nYou can now close this window.")
        root.quit()
        
    except Exception as e:
        progress_label.config(text="✗ Setup Failed")
        messagebox.showerror("Error", f"Failed to setup database:\n\n{str(e)}\n\nPlease check your credentials and try again.")

def on_submit(username_entry, password_entry, progress_label, root):
    username = username_entry.get().strip()
    password = password_entry.get()
    
    if not username or not password:
        messagebox.showwarning("Missing Information", "Please enter both username and password.")
        return
    
    # Run setup in background thread to keep GUI responsive
    thread = threading.Thread(target=setup_database, args=(username, password, progress_label, root))
    thread.daemon = True
    thread.start()

def main():
    root = tk.Tk()
    root.title("OmniFair PostgreSQL Setup")
    root.geometry("400x250")
    root.resizable(False, False)
    
    # Main frame
    frame = ttk.Frame(root, padding="20")
    frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    # Title
    title_label = ttk.Label(frame, text="PostgreSQL Setup for OmniFair", font=("Arial", 12, "bold"))
    title_label.grid(row=0, column=0, columnspan=2, pady=(0, 15))
    
    # Instructions
    instr_label = ttk.Label(frame, text="Enter PostgreSQL superuser credentials:", font=("Arial", 9))
    instr_label.grid(row=1, column=0, columnspan=2, pady=(0, 10))
    
    # Username
    ttk.Label(frame, text="Username:").grid(row=2, column=0, sticky=tk.W, pady=5)
    username_entry = ttk.Entry(frame, width=25)
    username_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
    username_entry.insert(0, "postgres")
    
    # Password
    ttk.Label(frame, text="Password:").grid(row=3, column=0, sticky=tk.W, pady=5)
    password_entry = ttk.Entry(frame, width=25, show="*")
    password_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
    
    # Progress label
    progress_label = ttk.Label(frame, text="", font=("Arial", 9), foreground="blue")
    progress_label.grid(row=4, column=0, columnspan=2, pady=10)
    
    # Submit button
    submit_btn = ttk.Button(frame, text="Setup Database", command=lambda: on_submit(username_entry, password_entry, progress_label, root))
    submit_btn.grid(row=5, column=0, columnspan=2, pady=10)
    
    # Focus password field
    password_entry.focus()
    
    # Bind Enter key
    root.bind('<Return>', lambda e: on_submit(username_entry, password_entry, progress_label, root))
    
    root.mainloop()

if __name__ == "__main__":
    main()
