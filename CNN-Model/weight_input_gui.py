import tkinter as tk
from tkinter import ttk, messagebox, font
import json
import requests
import os
import threading
import time
import webbrowser
from datetime import datetime

class LoadingIndicator:
    """Simple loading indicator for GUI operations"""
    def __init__(self, parent):
        self.parent = parent
        self.loading_window = None
        self.is_loading = False
        
    def show(self, message="Loading..."):
        """Show loading indicator"""
        if self.is_loading:
            return
            
        self.is_loading = True
        self.loading_window = tk.Toplevel(self.parent)
        self.loading_window.title("Please Wait")
        self.loading_window.geometry("300x150")
        self.loading_window.transient(self.parent)
        self.loading_window.grab_set()
        
        # Center the loading window
        self.loading_window.update_idletasks()
        x = (self.loading_window.winfo_screenwidth() // 2) - (300 // 2)
        y = (self.loading_window.winfo_screenheight() // 2) - (150 // 2)
        self.loading_window.geometry(f"300x150+{x}+{y}")
        
        # Content frame
        content_frame = tk.Frame(self.loading_window, bg='#f0f0f0')
        content_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Loading spinner (using progressbar)
        self.progress = ttk.Progressbar(content_frame, mode='indeterminate', length=200)
        self.progress.pack(pady=20)
        self.progress.start(10)
        
        # Loading message
        self.message_label = tk.Label(content_frame, text=message, font=('Arial', 12),
                                     bg='#f0f0f0', fg='#2c3e50')
        self.message_label.pack(pady=10)
        
        # Status label
        self.status_label = tk.Label(content_frame, text="Connecting to server...", font=('Arial', 10),
                                    bg='#f0f0f0', fg='#7f8c8d')
        self.status_label.pack()
        
        self.loading_window.update()
        
    def update_status(self, status):
        """Update loading status message"""
        if self.is_loading and self.status_label:
            self.status_label.config(text=status)
            self.loading_window.update()
            
    def hide(self):
        """Hide loading indicator"""
        if self.is_loading and self.loading_window:
            self.progress.stop()
            self.loading_window.grab_release()
            self.loading_window.destroy()
            self.loading_window = None
            self.is_loading = False

class WasteWeightInputApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Waste Weight Input System")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # API Configuration
        self.base_url = "http://localhost:8000"
        self.auth_token = None
        self.user_data = None
        
        # Loading indicator
        self.loader = LoadingIndicator(self.root)
        
        # Data
        self.categories = []
        self.weight_entries = {}
        
        # Load categories from detection data
        self.load_categories()
        
        # Always start with login screen
        self.show_login_screen()
        
    def load_categories(self):
        """Load unique categories from detection data file"""
        try:
            if os.path.exists("waste_detection_data.json"):
                with open("waste_detection_data.json", "r") as file:
                    data = json.load(file)
                    self.categories = data.get("unique_categories", [])
                    print(f"📊 Loaded {len(self.categories)} categories: {self.categories}")
            else:
                print("⚠️  No detection data found. Please run the camera app first to detect waste categories.")
                self.categories = []
        except Exception as e:
            print(f"❌ Error loading categories: {e}")
            self.categories = []
    
    def clear_screen(self):
        """Clear all widgets from the screen"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_login_screen(self):
        """Display the login/register interface"""
        self.clear_screen()
        
        # Main frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Title
        title_label = tk.Label(main_frame, text="Waste Weight Input System", 
                              font=('Arial', 24, 'bold'), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=(0, 30))
        
        # Login/Register Notebook
        notebook = ttk.Notebook(main_frame)
        notebook.pack(expand=True, fill='both', pady=20)
        
        # Login Frame
        login_frame = tk.Frame(notebook, bg='#ffffff', padx=40, pady=40)
        notebook.add(login_frame, text="Login")
        
        self.create_login_form(login_frame)
        
        # Register Frame
        register_frame = tk.Frame(notebook, bg='#ffffff', padx=40, pady=40)
        notebook.add(register_frame, text="Register")
        
        self.create_register_form(register_frame)
        
    def create_login_form(self, parent):
        """Create login form"""
        # Title
        tk.Label(parent, text="Login to Your Account", font=('Arial', 18, 'bold'), 
                bg='#ffffff', fg='#2c3e50').pack(pady=(0, 30))
        
        # Username/Email
        tk.Label(parent, text="Username/Email:", font=('Arial', 12), 
                bg='#ffffff', fg='#34495e').pack(anchor='w', pady=(0, 5))
        self.login_username = tk.Entry(parent, font=('Arial', 12), width=30, relief='solid', bd=1)
        self.login_username.pack(pady=(0, 15), ipady=8)
        self.login_username.insert(0, "user@example.com")
        
        # Password
        tk.Label(parent, text="Password:", font=('Arial', 12), 
                bg='#ffffff', fg='#34495e').pack(anchor='w', pady=(0, 5))
        self.login_password = tk.Entry(parent, font=('Arial', 12), width=30, show='*', relief='solid', bd=1)
        self.login_password.pack(pady=(0, 20), ipady=8)
        self.login_password.insert(0, "yourpassword")
        
        # Login Button
        login_btn = tk.Button(parent, text="Login", font=('Arial', 12, 'bold'), 
                             bg='#3498db', fg='white', width=25, pady=10,
                             command=self.login_user, relief='flat')
        login_btn.pack(pady=10)
        
        # Separator
        separator = tk.Frame(parent, height=2, bg='#bdc3c7')
        separator.pack(fill='x', pady=15)
        
        # Status Label
        self.login_status = tk.Label(parent, text="", font=('Arial', 10), bg='#ffffff', wraplength=300)
        self.login_status.pack(pady=(15, 0))
        
    def create_register_form(self, parent):
        """Create registration form"""
        # Title
        tk.Label(parent, text="Create New Account", font=('Arial', 18, 'bold'), 
                bg='#ffffff', fg='#2c3e50').pack(pady=(0, 30))
        
        # Email
        tk.Label(parent, text="Email:", font=('Arial', 12), 
                bg='#ffffff', fg='#34495e').pack(anchor='w', pady=(0, 5))
        self.register_email = tk.Entry(parent, font=('Arial', 12), width=30, relief='solid', bd=1)
        self.register_email.pack(pady=(0, 15), ipady=8)
        self.register_email.insert(0, "user@example.com")
        
        # Password
        tk.Label(parent, text="Password:", font=('Arial', 12), 
                bg='#ffffff', fg='#34495e').pack(anchor='w', pady=(0, 5))
        self.register_password = tk.Entry(parent, font=('Arial', 12), width=30, show='*', relief='solid', bd=1)
        self.register_password.pack(pady=(0, 15), ipady=8)
        self.register_password.insert(0, "yourpassword")
        
        # Role
        tk.Label(parent, text="Role:", font=('Arial', 12), 
                bg='#ffffff', fg='#34495e').pack(anchor='w', pady=(0, 5))
        self.register_role = ttk.Combobox(parent, font=('Arial', 12), width=27, 
                                         values=["buyer", "seller"], state="readonly")
        self.register_role.pack(pady=(0, 20), ipady=8)
        self.register_role.set("seller")
        
        # Register Button
        register_btn = tk.Button(parent, text="Register", font=('Arial', 12, 'bold'), 
                               bg='#27ae60', fg='white', width=25, pady=10,
                               command=self.register_user, relief='flat')
        register_btn.pack(pady=10)
        
        # Status Label
        self.register_status = tk.Label(parent, text="", font=('Arial', 10), bg='#ffffff')
        self.register_status.pack(pady=(10, 0))
    
    def login_user(self):
        """Handle user login with loading indicator"""
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()
        
        if not username or not password:
            try:
                self.login_status.config(text="Please fill in all fields", fg='red')
            except:
                print("❌ Please fill in all fields")
            return
        
        # Show loading indicator
        self.loader.show("Authenticating...")
        
        # Disable login button during processing
        try:
            login_btn = self.login_username.master.winfo_children()[-3]  # Get login button
            login_btn.config(state='disabled')
        except:
            pass
        
        # Run login in thread to prevent GUI freezing
        threading.Thread(target=self._do_login, args=(username, password), daemon=True).start()
    
    def _do_login(self, username, password):
        """Perform actual login request in background thread"""
        print(f"🔑 _do_login called with username: {username}")
        try:
            self.loader.update_status("Connecting to server...")
            time.sleep(0.5)  # Brief pause for user feedback
            
            # Prepare login data as form-data (matching your API image)
            login_data = {
                'username': username,
                'password': password
            }
            
            self.loader.update_status("Sending credentials...")
            print(f"🌐 Attempting login to {self.base_url}/auth/login")
            
            # Login API call (from your image: POST /auth/login with form-data)
            response = requests.post(f"{self.base_url}/auth/login", 
                                   data=login_data,
                                   headers={'Content-Type': 'application/x-www-form-urlencoded'},
                                   timeout=30)

            print(f"📡 API Response Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                # Store the token from the API response
                self.auth_token = result.get('access_token') or result.get('token')
                self.user_data = result.get('user', {})
                
                print(f"✅ Login successful! Token received: {self.auth_token[:20]}..." if self.auth_token else "✅ Login successful!")
                
                # Update UI in main thread
                self.root.after(0, self._login_success)
            else:
                error_msg = response.json().get('detail', f'Login failed (Status: {response.status_code})')
                print(f"❌ Login failed: {error_msg}")
                self.root.after(0, lambda: self._login_error(f"Login failed: {error_msg}"))
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection error - cannot connect to API server")
            
            # FOR TESTING: If username is "test", simulate successful login
            if username.lower() == "test":
                print("🧪 TEST MODE: Simulating successful login")
                self.auth_token = "test_token_12345"
                self.user_data = {"email": "test@example.com", "role": "seller"}
                self.root.after(0, self._login_success)
            else:
                self.root.after(0, lambda: self._login_error("Cannot connect to server at localhost:8000.\nPlease make sure your API server is running.\n\n💡 TIP: Use username 'test' to test the interface without a server."))
        except requests.exceptions.Timeout:
            print("❌ Timeout error")
            self.root.after(0, lambda: self._login_error("Connection timeout. Server is not responding."))
        except Exception as e:
            print(f"❌ Exception during login: {str(e)}")
            self.root.after(0, lambda: self._login_error(f"Error: {str(e)}"))
    
    def _login_success(self):
        """Handle successful login (runs in main thread)"""
        print("🔄 _login_success called - starting screen transition")
        self.loader.hide()
        try:
            self.login_status.config(text="✅ Login successful!", fg='green')
        except:
            print("✅ Login successful!")
        
        # Re-enable login button
        try:
            login_btn = self.login_username.master.winfo_children()[-3]
            login_btn.config(state='normal')
        except:
            pass
        
        print("🚀 Calling show_weight_input_screen in 1 second...")
        self.root.after(1000, self.show_weight_input_screen)
    
    def _login_error(self, error_msg):
        """Handle login error (runs in main thread)"""
        self.loader.hide()
        try:
            self.login_status.config(text=f"❌ {error_msg}", fg='red')
        except:
            print(f"❌ {error_msg}")
        
        # Re-enable login button
        try:
            login_btn = self.login_username.master.winfo_children()[-3]
            login_btn.config(state='normal')
        except:
            pass
    
    def register_user(self):
        """Handle user registration"""
        email = self.register_email.get().strip()
        password = self.register_password.get().strip()
        role = self.register_role.get()
        
        if not email or not password or not role:
            self.register_status.config(text="Please fill in all fields", fg='red')
            return
        
        try:
            # Prepare registration data as JSON (matching your API image)
            register_data = {
                "email": email,
                "password": password,
                "role": role
            }
            
            self.register_status.config(text="Registering...", fg='blue')
            self.root.update()
            
            # Register API call (from your image: POST /auth/register with JSON body)
            response = requests.post(f"{self.base_url}/auth/register", 
                                   json=register_data,
                                   headers={'Content-Type': 'application/json'},
                                   timeout=30)
            
            if response.status_code in [201, 200]:
                self.register_status.config(text="✅ Registration successful! Please login.", fg='green')
                print(f"✅ User registered successfully: {email}")
            else:
                error_data = response.json() if response.headers.get('content-type') == 'application/json' else {}
                error_msg = error_data.get('detail', f'Registration failed (Status: {response.status_code})')
                self.register_status.config(text=f"❌ Error: {error_msg}", fg='red')
                
        except requests.exceptions.ConnectionError:
            self.register_status.config(text="❌ Cannot connect to server at localhost:8000", fg='red')
        except requests.exceptions.Timeout:
            self.register_status.config(text="❌ Connection timeout", fg='red')
        except Exception as e:
            self.register_status.config(text=f"❌ Error: {str(e)}", fg='red')
    
    def show_weight_input_screen(self):
        """Display the weight input interface"""
        print("🎯 show_weight_input_screen called!")
        print(f"📊 Categories available: {self.categories}")
        
        self.clear_screen()
        
        if not self.categories:
            print("⚠️ No categories found - showing error message")
            # Show message if no categories available
            message_frame = tk.Frame(self.root, bg='#f0f0f0')
            message_frame.pack(expand=True, fill='both', padx=20, pady=20)
            
            tk.Label(message_frame, text="⚠️  No Categories Detected", 
                    font=('Arial', 24, 'bold'), bg='#f0f0f0', fg='#e74c3c').pack(pady=50)
            
            tk.Label(message_frame, text="Please run the camera application first to detect waste categories.\n" +
                                       "Categories will be automatically loaded from the detection data.",
                    font=('Arial', 14), bg='#f0f0f0', fg='#7f8c8d', justify='center').pack(pady=20)
            
            tk.Button(message_frame, text="Close Application", font=('Arial', 12, 'bold'),
                     bg='#95a5a6', fg='white', width=20, pady=10,
                     command=self.root.quit, relief='flat').pack(pady=30)
            return
        
        print("✅ Creating weight input interface with categories")
        # Main container
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header
        header_frame = tk.Frame(main_frame, bg='#f0f0f0')
        header_frame.pack(fill='x', pady=(0, 20))
        
        # Title and user info
        title_label = tk.Label(header_frame, text="Waste Categories - Weight Input", 
                              font=('Arial', 20, 'bold'), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(side='left')
        
        # User info display
        user_info = f"👤 {self.user_data.get('email', 'User')} | Role: {self.user_data.get('role', 'N/A')}"
        user_label = tk.Label(header_frame, text=user_info, 
                             font=('Arial', 10), bg='#f0f0f0', fg='#7f8c8d')
        user_label.pack(side='right', anchor='ne')
        
        # Categories info
        info_label = tk.Label(main_frame, text=f"📊 Detected Categories: {len(self.categories)} | Enter weight (kg) for each category",
                             font=('Arial', 12), bg='#f0f0f0', fg='#34495e')
        info_label.pack(pady=(0, 20))
        
        # Categories frame - simpler approach without canvas scrolling for now
        categories_frame = tk.Frame(main_frame, bg='#ffffff', relief='solid', bd=1)
        categories_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Create categories grid directly
        self.create_categories_grid(categories_frame)
        
        # Bottom frame with buttons
        bottom_frame = tk.Frame(main_frame, bg='#f0f0f0')
        bottom_frame.pack(fill='x', pady=(20, 0))
        
        # Status label
        self.status_label = tk.Label(bottom_frame, text="", font=('Arial', 11), bg='#f0f0f0')
        self.status_label.pack(pady=(0, 10))
        
        # Buttons frame
        buttons_frame = tk.Frame(bottom_frame, bg='#f0f0f0')
        buttons_frame.pack()
        
        # Save button
        save_btn = tk.Button(buttons_frame, text="💾 Save Weights", font=('Arial', 12, 'bold'),
                           bg='#27ae60', fg='white', width=15, pady=10,
                           command=self.save_weights, relief='flat')
        save_btn.pack(side='left', padx=(0, 10))
        
        # Clear button
        clear_btn = tk.Button(buttons_frame, text="🔄 Clear All", font=('Arial', 12, 'bold'),
                            bg='#f39c12', fg='white', width=15, pady=10,
                            command=self.clear_weights, relief='flat')
        clear_btn.pack(side='left', padx=(0, 10))
        
        # Logout button
        logout_btn = tk.Button(buttons_frame, text="🚪 Logout", font=('Arial', 12, 'bold'),
                             bg='#e74c3c', fg='white', width=15, pady=10,
                             command=self.logout, relief='flat')
        logout_btn.pack(side='left')
        
    def create_categories_grid(self, parent):
        """Create a grid of categories with weight input fields"""
        self.weight_entries = {}
        
        print(f"🔧 Creating grid for {len(self.categories)} categories: {self.categories}")
        
        # Header row
        header_frame = tk.Frame(parent, bg='#34495e', height=40)
        header_frame.pack(fill='x', padx=5, pady=5)
        
        tk.Label(header_frame, text="Category", font=('Arial', 12, 'bold'), 
                bg='#34495e', fg='white').pack(side='left', padx=20, pady=10)
        tk.Label(header_frame, text="Weight (kg)", font=('Arial', 12, 'bold'), 
                bg='#34495e', fg='white').pack(side='right', padx=20, pady=10)
        
        # Categories rows
        for i, category in enumerate(self.categories):
            print(f"📦 Creating row for category: {category}")
            
            # Row frame with alternating colors
            bg_color = '#f8f9fa' if i % 2 == 0 else '#ffffff'
            row_frame = tk.Frame(parent, bg=bg_color, height=50)
            row_frame.pack(fill='x', padx=5, pady=2)
            
            # Left side - Category name
            left_frame = tk.Frame(row_frame, bg=bg_color)
            left_frame.pack(side='left', fill='y', padx=10, pady=5)
            
            category_emoji = self.get_category_emoji(category)
            category_text = f"{category_emoji} {category.upper()}"
            
            category_label = tk.Label(left_frame, text=category_text, font=('Arial', 12, 'bold'),
                                    bg=bg_color, fg='#2c3e50')
            category_label.pack(anchor='w', pady=10)
            
            # Right side - Weight input
            right_frame = tk.Frame(row_frame, bg=bg_color)
            right_frame.pack(side='right', fill='y', padx=10, pady=5)
            
            # Weight entry with validation
            weight_var = tk.StringVar()
            weight_entry = tk.Entry(right_frame, textvariable=weight_var, font=('Arial', 11),
                                  width=12, justify='center', relief='solid', bd=1,
                                  bg='white', fg='black')
            weight_entry.pack(side='left', padx=(0, 5), pady=10)
            
            # Unit label
            tk.Label(right_frame, text="kg", font=('Arial', 11, 'bold'), 
                    bg=bg_color, fg='#7f8c8d').pack(side='left', pady=10)
            
            # Store reference
            self.weight_entries[category] = weight_var
            
            # Bind validation
            weight_entry.bind('<KeyRelease>', lambda e, cat=category: self.validate_weight(cat))
            
        print(f"✅ Grid created successfully with {len(self.weight_entries)} input fields")
    
    def get_category_emoji(self, category):
        """Get appropriate emoji for category"""
        emoji_map = {
            'HDPE': '🔴',
            'LDPE': '🟠', 
            'PC': '🔵',
            'PE': '🟢',
            'PET': '🔴',
            'PP': '🟡',
            'PS': '⚪',
            'metal': '⚙️',
            'paper': '📄',
            'plastic': '♻️',
            'glass': '🥤',
            'organic': '🍃'
        }
        return emoji_map.get(category.upper(), '📦')
    
    def validate_weight(self, category):
        """Validate weight input"""
        try:
            value = self.weight_entries[category].get()
            if value and float(value) < 0:
                self.weight_entries[category].set("0")
        except ValueError:
            # Remove invalid characters
            clean_value = ''.join(c for c in value if c.isdigit() or c == '.')
            self.weight_entries[category].set(clean_value)
    
    def clear_weights(self):
        """Clear all weight inputs"""
        for var in self.weight_entries.values():
            var.set("")
        self.status_label.config(text="✅ All weights cleared", fg='#27ae60')
    
    def save_weights(self):
        """Save weights to API"""
        # Collect weight data
        items = []
        total_weight = 0
        
        for category, weight_var in self.weight_entries.items():
            weight_str = weight_var.get().strip()
            if weight_str:
                try:
                    weight = float(weight_str)
                    if weight > 0:
                        items.append({
                            "category": category,
                            "weight": weight
                        })
                        total_weight += weight
                except ValueError:
                    self.status_label.config(text=f"❌ Invalid weight for {category}", fg='red')
                    return
        
        if not items:
            self.status_label.config(text="⚠️  Please enter at least one weight", fg='#f39c12')
            return
        
        # Prepare API data
        api_data = {
            "items": items
        }
        
        try:
            self.status_label.config(text="💾 Saving weights...", fg='blue')
            self.root.update()
            
            # Use the token received from login for authorization
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.auth_token}'
            }
            
            print(f"🔐 Using token for API call: {self.auth_token[:20]}..." if self.auth_token else "🔐 No token available")
            
            # POST to /weights/add with JSON data and Bearer token
            response = requests.post(f"{self.base_url}/weights/add", 
                                   json=api_data, 
                                   headers=headers,
                                   timeout=30)
            
            if response.status_code in [200, 201]:
                success_msg = f"✅ Successfully saved {len(items)} categories (Total: {total_weight:.2f} kg)"
                self.status_label.config(text=success_msg, fg='#27ae60')
                
                print(f"✅ Weights saved successfully to API!")
                print(f"📊 Data sent: {api_data}")
                
                # Show success dialog with options
                choice = messagebox.askyesnocancel("Success", 
                                           f"Weights saved successfully!\n\n"
                                           f"Categories: {len(items)}\n"
                                           f"Total Weight: {total_weight:.2f} kg\n\n"
                                           f"Click 'Yes' to open dashboard in browser\n"
                                           f"Click 'No' to input more weights\n"
                                           f"Click 'Cancel' to close application")
                
                if choice is True:  # Yes - Open browser
                    print("🌐 Opening browser to http://localhost:5173/")
                    try:
                        webbrowser.open("http://localhost:5173/")
                        self.status_label.config(text="🌐 Dashboard opened in browser", fg='#3498db')
                        # Close application after opening browser
                        self.root.after(2000, self.root.quit)
                    except Exception as e:
                        print(f"❌ Failed to open browser: {e}")
                        messagebox.showerror("Browser Error", f"Could not open browser: {e}")
                elif choice is False:  # No - Continue with more weights
                    self.clear_weights()
                elif choice is None:  # Cancel - Close application
                    self.root.quit()
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('detail', f'Failed to save weights (Status: {response.status_code})')
                except:
                    error_msg = f'Failed to save weights (Status: {response.status_code})'
                self.status_label.config(text=f"❌ API Error: {error_msg}", fg='red')
                
        except requests.exceptions.ConnectionError:
            # If we have a test token, simulate successful save for testing
            if self.auth_token == "test_token_12345":
                print("🧪 TEST MODE: Simulating successful weight save")
                success_msg = f"🧪 TEST: Saved {len(items)} categories (Total: {total_weight:.2f} kg)"
                self.status_label.config(text=success_msg, fg='#f39c12')
                
                # Show success dialog with options (same as real API)
                choice = messagebox.askyesnocancel("Test Mode - Success", 
                                           f"TEST MODE: Weights would be saved!\n\n"
                                           f"Categories: {len(items)}\n"
                                           f"Total Weight: {total_weight:.2f} kg\n\n"
                                           f"Click 'Yes' to open dashboard in browser\n"
                                           f"Click 'No' to input more weights\n"
                                           f"Click 'Cancel' to close application")
                
                if choice is True:  # Yes - Open browser
                    print("🌐 Opening browser to http://localhost:5173/")
                    try:
                        webbrowser.open("http://localhost:5173/")
                        self.status_label.config(text="🌐 Dashboard opened in browser", fg='#3498db')
                        # Close application after opening browser
                        self.root.after(2000, self.root.quit)
                    except Exception as e:
                        print(f"❌ Failed to open browser: {e}")
                        messagebox.showerror("Browser Error", f"Could not open browser: {e}")
                elif choice is False:  # No - Continue with more weights
                    self.clear_weights()
                elif choice is None:  # Cancel - Close application
                    self.root.quit()
            else:
                self.status_label.config(text="❌ Cannot connect to server at localhost:8000", fg='red')
        except requests.exceptions.Timeout:
            self.status_label.config(text="❌ Request timeout", fg='red')
        except Exception as e:
            self.status_label.config(text=f"❌ Error: {str(e)}", fg='red')
    
    def logout(self):
        """Logout and return to login screen"""
        self.auth_token = None
        self.user_data = None
        self.show_login_screen()
    
    def run(self):
        """Start the application"""
        # Make sure window is visible and on top
        self.root.withdraw()  # Hide window first
        self.root.update_idletasks()
        
        # Center the window
        x = (self.root.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.root.winfo_screenheight() // 2) - (600 // 2)
        self.root.geometry(f"800x600+{x}+{y}")
        
        # Make window visible and bring to front
        self.root.deiconify()  # Show window
        self.root.lift()       # Bring to front
        self.root.focus_force()  # Give focus
        self.root.attributes('-topmost', True)   # Temporary topmost
        self.root.after(1000, lambda: self.root.attributes('-topmost', False))  # Remove topmost after 1 second
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        print("🚀 Starting Waste Weight Input GUI...")
        print(f"📊 Loaded {len(self.categories)} categories from detection data")
        print("🖥️  GUI window should now be visible on your screen!")
        print("🔐 Please complete authentication to access weight input")
        
        self.root.mainloop()
    
    def on_closing(self):
        """Handle application closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit the application?"):
            self.root.quit()

def main():
    """Main function to run the application"""
    print("=" * 60)
    print("🎯 WASTE WEIGHT INPUT SYSTEM")
    print("=" * 60)
    print("📱 Starting GUI application...")
    print("🔐 Authentication required before weight input")
    print("📊 Categories loaded from detection data")
    print("💾 Weights will be saved to API endpoint")
    print("=" * 60)
    
    try:
        app = WasteWeightInputApp()
        app.run()
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()
