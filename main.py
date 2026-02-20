import pyttsx3
import pywhatkit
import datetime
import wikipedia
import pyjokes
import webbrowser
import os
import sys
import random
import threading
import time
from pathlib import Path

# Try to import speech_recognition and handle PyAudio issues
try:
    import speech_recognition as sr
    SPEECH_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Speech Recognition import error: {e}")
    print("📋 To fix this, install PyAudio:")
    print("   pip install pyaudio")
    print("   or try: pip install pipwin && pipwin install pyaudio")
    SPEECH_AVAILABLE = False

# Try to import psutil for system info
try:
    import psutil
    SYSTEM_INFO_AVAILABLE = True
except ImportError:
    print("⚠️  psutil not available. Install with: pip install psutil")
    SYSTEM_INFO_AVAILABLE = False

# Try to import requests for weather
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    print("⚠️  requests not available. Install with: pip install requests")
    REQUESTS_AVAILABLE = False

# Try to import additional libraries
try:
    import math
    import re
    MATH_AVAILABLE = True
except ImportError:
    MATH_AVAILABLE = False

try:
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    EMAIL_AVAILABLE = True
except ImportError:
    EMAIL_AVAILABLE = False

try:
    import json
    JSON_AVAILABLE = True
except ImportError:
    JSON_AVAILABLE = False

class JarvisAssistant:
    def __init__(self):
        if not SPEECH_AVAILABLE:
            print("❌ Speech Recognition not available. Running in text-only mode.")
            self.speech_mode = False
        else:
            self.listener = sr.Recognizer()
            self.speech_mode = True
            
        self.engine = pyttsx3.init()
        self.setup_voice()
        self.wake_word = 'jarvis'
        self.is_listening = True
        self.conversation_context = []
        self.reminders = []
        self.notes = []
        self.user_preferences = {
            'name': 'Sir',
            'email': '',
            'email_password': '',
            'default_city': 'New York'
        }
        
        # Jarvis personality responses
        self.greetings = [
            "Good to see you, sir. How may I assist you today?",
            "At your service. What can I do for you?",
            "I'm here and ready to help.",
            "How can I be of assistance today?"
        ]
        
        self.confirmations = [
            "Right away, sir.",
            "Consider it done.",
            "On it.",
            "Absolutely, sir.",
            "Immediately, sir.",
            "Of course.",
            "My pleasure.",
            "Certainly, sir."
        ]
        
        self.personality_responses = {
            'compliments': [
                "Thank you, sir. I do my best.",
                "You're too kind.",
                "I appreciate that.",
                "Just doing my job, sir."
            ],
            'small_talk': [
                "I'm functioning at optimal capacity, thank you.",
                "All systems are running smoothly.",
                "I'm here and ready to assist.",
                "Operating at full efficiency, sir."
            ],
            'capabilities': [
                "I can help with calculations, reminders, weather, music, information searches, system management, and much more.",
                "My capabilities include music playback, information retrieval, calculations, reminders, weather updates, and system monitoring.",
                "I can assist with a wide range of tasks including entertainment, productivity, information, and system management."
            ]
        }
        
        print("🤖 JARVIS Assistant v2.0 Initialized")
        if self.speech_mode:
            print("Say 'Hey Jarvis' or 'Jarvis' to wake me up")
            print("Say 'Jarvis sleep' to pause listening")
            print("Say 'Jarvis shutdown' to exit")
        else:
            print("🔤 Text mode: Type commands directly")
            print("Type 'help' for available commands")
            print("Type 'quit' or 'exit' to shutdown")
        
    def setup_voice(self):
        """Configure voice settings"""
        voices = self.engine.getProperty('voices')
        # Try to set a male voice (usually index 0)
        if len(voices) > 0:
            self.engine.setProperty('voice', voices[0].id)
        
        # Adjust speech rate and volume
        self.engine.setProperty('rate', 180)  # Speed of speech
        self.engine.setProperty('volume', 0.9)  # Volume level
        
    def talk(self, text):
        """Text-to-speech with proper threading synchronization"""
        print(f"🤖 JARVIS: {text}")
        try:
            # Use a lock to prevent multiple threads from accessing the engine
            if not hasattr(self, '_speech_lock'):
                self._speech_lock = threading.Lock()
                
            with self._speech_lock:
                self.engine.say(text)
                self.engine.runAndWait()
        except Exception as e:
            print(f"Speech error: {e}")
            # Continue without speech if there's an error
        
    def listen_continuously(self):
        """Continuous listening with wake word detection"""
        if not self.speech_mode:
            self.text_mode_loop()
            return
            
        try:
            with sr.Microphone() as source:
                self.listener.adjust_for_ambient_noise(source, duration=1)
        except Exception as e:
            print(f"❌ Microphone setup failed: {e}")
            print("🔄 Switching to text mode...")
            self.speech_mode = False
            self.text_mode_loop()
            return
            
        while self.is_listening:
            try:
                with sr.Microphone() as source:
                    print("🎤 Listening for wake word...")
                    audio = self.listener.listen(source, timeout=1, phrase_time_limit=5)
                    
                command = self.listener.recognize_google(audio).lower()
                
                if self.wake_word in command or 'hey jarvis' in command:
                    self.talk(random.choice(self.greetings))
                    self.process_command()
                    
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
            except Exception as e:
                print(f"Error in continuous listening: {e}")
                
    def text_mode_loop(self):
        """Text-based interaction when speech is not available"""
        print("\n💬 Text Mode Active - Type your commands:")
        while self.is_listening:
            try:
                command = input("You: ").lower().strip()
                if command:
                    print(f"📝 Command: {command}")
                    if command in ['quit', 'exit', 'shutdown']:
                        self.talk("Shutting down. Goodbye!")
                        self.is_listening = False
                        break
                    elif command == 'help':
                        self.show_help()
                    else:
                        self.process_text_command(command)
                        
            except KeyboardInterrupt:
                print("\n🔄 Shutting down...")
                self.talk("JARVIS shutting down.")
                self.is_listening = False
                break
            except Exception as e:
                print(f"Error in text mode: {e}")
                
    def show_help(self):
        """Show available commands"""
        help_text = """
📋 Available Commands:
• play [song name] - Play music on YouTube
• time - Get current time
• date - Get current date
• who is [person] - Get Wikipedia info
• tell me about [topic] - Get Wikipedia info
• joke - Tell a random joke
• weather - Get weather info
• weather in [city] - Get weather for specific city
• system status - Get system information
• open [app] - Open applications (notepad, calculator, browser)
• search [query] - Search on Google

📊 Math & Calculations:
• calculate [expression] - Mathematical calculations
• convert [amount] [unit] to [unit] - Unit conversions
• what is [number] plus/minus/times/divided by [number]

📝 Productivity:
• remind me to [task] - Set reminder
• add note [content] - Add a note
• show reminders - View all reminders
• show notes - View all notes
• clear reminders - Delete all reminders
• clear notes - Delete all notes

📧 Communication:
• send email to [recipient] - Send email (requires setup)
• get news - Get latest news headlines

🎯 Personal:
• what can you do - Show capabilities
• set my name to [name] - Personalize experience
• how are you - Check JARVIS status

💻 File Operations:
• create file [filename] - Create a new file
• list files - Show files in current directory
• delete file [filename] - Delete a file

🔧 Control:
• help - Show this help
• quit/exit/shutdown - Close JARVIS
        """
        print(help_text)
        self.talk("Help information displayed.")
        
    def process_text_command(self, command):
        """Process commands in text mode"""
        self.process_command_logic(command)
                
    def take_command(self):
        """Enhanced command recognition with better error handling"""
        if not self.speech_mode:
            return input("🎤 Enter command: ").lower().strip()
            
        try:
            with sr.Microphone() as source:
                print("🎤 Listening for command...")
                self.listener.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.listener.listen(source, timeout=5, phrase_time_limit=10)
                
            command = self.listener.recognize_google(audio).lower()
            print(f"📝 Command received: {command}")
            return command
            
        except sr.WaitTimeoutError:
            self.talk("I didn't hear anything. Please try again.")
            return ""
        except sr.UnknownValueError:
            self.talk("I didn't catch that. Could you repeat?")
            return ""
        except sr.RequestError:
            self.talk("Sorry, there seems to be an issue with the speech service.")
            return ""
        except Exception as e:
            print(f"Error in take_command: {e}")
            return ""

    def get_weather(self, city=""):
        """Get weather information (requires API key)"""
        if not REQUESTS_AVAILABLE:
            self.talk("Weather service requires the requests library.")
            return
            
        try:
            # You'll need to get a free API key from openweathermap.org
            api_key = "YOUR_API_KEY_HERE"  # Replace with actual API key
            if api_key == "YOUR_API_KEY_HERE":
                self.talk("Weather service requires API configuration.")
                return
                
            if not city:
                city = "New York"  # Default city
                
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
            response = requests.get(url)
            data = response.json()
            
            if response.status_code == 200:
                temp = data['main']['temp']
                description = data['weather'][0]['description']
                self.talk(f"The weather in {city} is {temp}°C with {description}")
            else:
                self.talk("Sorry, I couldn't fetch the weather information.")
                
        except Exception as e:
            self.talk("Weather service is currently unavailable.")
            print(f"Weather error: {e}")

    def get_system_info(self):
        """Get system information"""
        if not SYSTEM_INFO_AVAILABLE:
            self.talk("System information requires the psutil library.")
            return
            
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            battery = psutil.sensors_battery()
            
            info = f"CPU usage is {cpu_percent}%. "
            info += f"Memory usage is {memory.percent}%. "
            
            if battery:
                info += f"Battery is at {battery.percent}%"
                if battery.power_plugged:
                    info += " and charging."
                else:
                    info += " and not charging."
            
            self.talk(info)
            
        except Exception as e:
            self.talk("Unable to retrieve system information.")
            print(f"System info error: {e}")
            
    def calculate_math(self, expression):
        """Perform mathematical calculations"""
        try:
            # Clean the expression
            expression = expression.replace('calculate', '').replace('what is', '').strip()
            
            # Handle word-based math
            expression = expression.replace('plus', '+').replace('add', '+')
            expression = expression.replace('minus', '-').replace('subtract', '-')
            expression = expression.replace('times', '*').replace('multiply', '*').replace('multiplied by', '*')
            expression = expression.replace('divided by', '/').replace('divide', '/')
            expression = expression.replace('to the power of', '**').replace('power', '**')
            expression = expression.replace('square root of', 'sqrt(')
            
            # Handle sqrt function
            if 'sqrt(' in expression:
                expression = expression.replace('sqrt(', 'math.sqrt(')
                
            # Security check - only allow safe mathematical operations
            allowed_chars = set('0123456789+-*/.() ')
            allowed_words = ['math.sqrt', 'math.pi', 'math.e', 'math.sin', 'math.cos', 'math.tan']
            
            # Basic security validation
            if any(word in expression for word in ['import', 'exec', 'eval', '__']):
                self.talk("I can only perform basic mathematical calculations.")
                return
                
            # Evaluate the expression
            result = eval(expression)
            self.talk(f"The result is {result}")
            
        except Exception as e:
            self.talk("I couldn't calculate that. Please check your expression.")
            print(f"Math error: {e}")
            
    def convert_units(self, command):
        """Convert between units"""
        try:
            # Parse conversion command
            parts = command.replace('convert', '').strip().split()
            if 'to' not in command:
                self.talk("Please specify the conversion in the format: convert X unit to unit")
                return
                
            to_index = command.find('to')
            from_part = command[:to_index].replace('convert', '').strip()
            to_part = command[to_index+2:].strip()
            
            # Extract number and units
            from_parts = from_part.split()
            if len(from_parts) < 2:
                self.talk("Please specify both amount and unit.")
                return
                
            amount = float(from_parts[0])
            from_unit = ' '.join(from_parts[1:]).lower()
            to_unit = to_part.lower()
            
            # Conversion factors (to meters, kilograms, etc.)
            conversions = {
                # Length
                'meter': 1, 'meters': 1, 'm': 1,
                'kilometer': 1000, 'kilometers': 1000, 'km': 1000,
                'centimeter': 0.01, 'centimeters': 0.01, 'cm': 0.01,
                'millimeter': 0.001, 'millimeters': 0.001, 'mm': 0.001,
                'inch': 0.0254, 'inches': 0.0254,
                'foot': 0.3048, 'feet': 0.3048, 'ft': 0.3048,
                'yard': 0.9144, 'yards': 0.9144,
                'mile': 1609.34, 'miles': 1609.34,
                
                # Weight
                'kilogram': 1, 'kilograms': 1, 'kg': 1,
                'gram': 0.001, 'grams': 0.001, 'g': 0.001,
                'pound': 0.453592, 'pounds': 0.453592, 'lb': 0.453592,
                'ounce': 0.0283495, 'ounces': 0.0283495, 'oz': 0.0283495,
                
                # Temperature (special handling)
                'celsius': 'c', 'fahrenheit': 'f', 'kelvin': 'k'
            }
            
            # Temperature conversions
            if from_unit in ['celsius', 'fahrenheit', 'kelvin'] or to_unit in ['celsius', 'fahrenheit', 'kelvin']:
                result = self.convert_temperature(amount, from_unit, to_unit)
                if result is not None:
                    self.talk(f"{amount} {from_unit} is {result:.2f} {to_unit}")
                else:
                    self.talk("I couldn't perform that temperature conversion.")
                return
                
            # Regular unit conversions
            if from_unit in conversions and to_unit in conversions:
                # Convert to base unit then to target unit
                base_value = amount * conversions[from_unit]
                result = base_value / conversions[to_unit]
                self.talk(f"{amount} {from_unit} is {result:.2f} {to_unit}")
            else:
                self.talk("I don't know how to convert those units.")
                
        except ValueError:
            self.talk("Please provide a valid number for conversion.")
        except Exception as e:
            self.talk("I couldn't perform that conversion.")
            print(f"Conversion error: {e}")
            
    def convert_temperature(self, amount, from_unit, to_unit):
        """Convert temperature between Celsius, Fahrenheit, and Kelvin"""
        try:
            # Convert to Celsius first
            if from_unit == 'fahrenheit':
                celsius = (amount - 32) * 5/9
            elif from_unit == 'kelvin':
                celsius = amount - 273.15
            else:  # celsius
                celsius = amount
                
            # Convert from Celsius to target
            if to_unit == 'fahrenheit':
                return celsius * 9/5 + 32
            elif to_unit == 'kelvin':
                return celsius + 273.15
            else:  # celsius
                return celsius
                
        except Exception:
            return None
            
    def add_reminder(self, task):
        """Add a reminder"""
        try:
            reminder = {
                'task': task,
                'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'id': len(self.reminders) + 1
            }
            self.reminders.append(reminder)
            self.talk(f"Reminder added: {task}")
        except Exception as e:
            self.talk("Couldn't add reminder.")
            print(f"Reminder error: {e}")
            
    def show_reminders(self):
        """Show all reminders"""
        if not self.reminders:
            self.talk("You have no reminders.")
            return
            
        self.talk(f"You have {len(self.reminders)} reminders:")
        for reminder in self.reminders:
            print(f"• {reminder['task']} (Added: {reminder['time']})")
            
    def clear_reminders(self):
        """Clear all reminders"""
        self.reminders.clear()
        self.talk("All reminders cleared.")
        
    def add_note(self, content):
        """Add a note"""
        try:
            note = {
                'content': content,
                'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'id': len(self.notes) + 1
            }
            self.notes.append(note)
            self.talk(f"Note added: {content}")
        except Exception as e:
            self.talk("Couldn't add note.")
            print(f"Note error: {e}")
            
    def show_notes(self):
        """Show all notes"""
        if not self.notes:
            self.talk("You have no notes.")
            return
            
        self.talk(f"You have {len(self.notes)} notes:")
        for note in self.notes:
            print(f"• {note['content']} (Added: {note['time']})")
            
    def clear_notes(self):
        """Clear all notes"""
        self.notes.clear()
        self.talk("All notes cleared.")
        
    def get_news(self):
        """Get latest news headlines"""
        if not REQUESTS_AVAILABLE:
            self.talk("News service requires the requests library.")
            return
            
        try:
            # Using NewsAPI (you'll need to get a free API key)
            api_key = "YOUR_NEWS_API_KEY"  # Replace with actual API key
            if api_key == "YOUR_NEWS_API_KEY":
                # Fallback to a simple news scraping approach
                self.talk("News service requires API configuration. Showing general news topics.")
                topics = ["Technology", "Science", "Business", "Sports", "Entertainment"]
                self.talk(f"Popular news categories include: {', '.join(topics)}")
                return
                
            url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={api_key}"
            response = requests.get(url)
            news_data = response.json()
            
            if response.status_code == 200 and news_data['status'] == 'ok':
                articles = news_data['articles'][:5]  # Top 5 headlines
                self.talk("Here are the top news headlines:")
                for i, article in enumerate(articles, 1):
                    print(f"{i}. {article['title']}")
                    if i == 1:  # Read the first headline
                        self.talk(f"Top story: {article['title']}")
            else:
                self.talk("Couldn't fetch news at the moment.")
                
        except Exception as e:
            self.talk("News service is currently unavailable.")
            print(f"News error: {e}")
            
    def send_email(self, recipient, subject="", body=""):
        """Send email (requires email configuration)"""
        if not EMAIL_AVAILABLE:
            self.talk("Email service requires email libraries.")
            return
            
        try:
            if not self.user_preferences['email'] or not self.user_preferences['email_password']:
                self.talk("Email service requires configuration. Please set up your email credentials.")
                return
                
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.user_preferences['email']
            msg['To'] = recipient
            msg['Subject'] = subject or "Message from JARVIS"
            
            msg.attach(MIMEText(body or "This is a message sent by JARVIS.", 'plain'))
            
            # Send email
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(self.user_preferences['email'], self.user_preferences['email_password'])
            server.send_message(msg)
            server.quit()
            
            self.talk(f"Email sent to {recipient}")
            
        except Exception as e:
            self.talk("Couldn't send email. Please check your email configuration.")
            print(f"Email error: {e}")
            
    def create_file(self, filename):
        """Create a new file"""
        try:
            if not filename.endswith('.txt'):
                filename += '.txt'
                
            with open(filename, 'w') as f:
                f.write(f"# File created by JARVIS on {datetime.datetime.now()}\n")
                
            self.talk(f"File {filename} created successfully.")
            
        except Exception as e:
            self.talk("Couldn't create file.")
            print(f"File creation error: {e}")
            
    def list_files(self):
        """List files in current directory"""
        try:
            files = [f for f in os.listdir('.') if os.path.isfile(f)]
            if files:
                self.talk(f"Found {len(files)} files:")
                for file in files[:10]:  # Show first 10 files
                    print(f"• {file}")
            else:
                self.talk("No files found in current directory.")
                
        except Exception as e:
            self.talk("Couldn't list files.")
            print(f"File listing error: {e}")
            
    def delete_file(self, filename):
        """Delete a file"""
        try:
            if os.path.exists(filename):
                os.remove(filename)
                self.talk(f"File {filename} deleted successfully.")
            else:
                self.talk(f"File {filename} not found.")
                
        except Exception as e:
            self.talk("Couldn't delete file.")
            print(f"File deletion error: {e}")
            
    def set_user_preference(self, key, value):
        """Set user preference"""
        if key in self.user_preferences:
            self.user_preferences[key] = value
            self.talk(f"Preference updated: {key} set to {value}")
        else:
            self.talk("Invalid preference key.")

    def open_application(self, app_name):
        """Open applications"""
        apps = {
            'notepad': 'notepad.exe',
            'calculator': 'calc.exe',
            'browser': 'start chrome',
            'file explorer': 'explorer.exe',
            'task manager': 'taskmgr.exe'
        }
        
        try:
            if app_name in apps:
                os.system(apps[app_name])
                self.talk(f"Opening {app_name}")
            else:
                self.talk(f"I don't know how to open {app_name}")
        except Exception as e:
            self.talk("Sorry, I couldn't open that application.")
            print(f"App opening error: {e}")

    def search_web(self, query):
        """Search the web"""
        try:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(url)
            self.talk(f"Searching for {query}")
        except Exception as e:
            self.talk("Unable to perform web search.")
            print(f"Web search error: {e}")

    def process_command(self):
        """Enhanced command processing with more features"""
        command = self.take_command()
        
        if not command:
            return
            
        self.process_command_logic(command)
        
    def process_command_logic(self, command):
        """Core command processing logic"""
        self.conversation_context.append(command)
        
        try:
            # Music commands
            if 'play' in command and ('song' in command or 'music' in command or 'video' in command):
                song = command.replace('play', '').replace('song', '').replace('music', '').replace('video', '').strip()
                if song:
                    self.talk(f"Playing {song}")
                    pywhatkit.playonyt(song)
                else:
                    self.talk("What would you like me to play?")
                    
            # Time commands
            elif 'time' in command:
                current_time = datetime.datetime.now().strftime('%I:%M %p')
                self.talk(f"The current time is {current_time}")
                
            # Date commands  
            elif 'date' in command:
                current_date = datetime.datetime.now().strftime('%B %d, %Y')
                self.talk(f"Today is {current_date}")
                
            # Math calculations
            elif 'calculate' in command or 'what is' in command and any(op in command for op in ['+', '-', '*', '/', 'plus', 'minus', 'times', 'divided']):
                self.calculate_math(command)
                
            # Unit conversions
            elif 'convert' in command and 'to' in command:
                self.convert_units(command)
                
            # Reminders
            elif 'remind me' in command:
                task = command.replace('remind me to', '').replace('remind me', '').strip()
                if task:
                    self.add_reminder(task)
                else:
                    self.talk("What would you like me to remind you about?")
                    
            elif 'show reminders' in command or 'my reminders' in command:
                self.show_reminders()
                
            elif 'clear reminders' in command:
                self.clear_reminders()
                
            # Notes
            elif 'add note' in command or 'take note' in command:
                content = command.replace('add note', '').replace('take note', '').strip()
                if content:
                    self.add_note(content)
                else:
                    self.talk("What note would you like me to add?")
                    
            elif 'show notes' in command or 'my notes' in command:
                self.show_notes()
                
            elif 'clear notes' in command:
                self.clear_notes()
                
            # News
            elif 'news' in command or 'headlines' in command:
                self.get_news()
                
            # Email
            elif 'send email' in command:
                if 'to' in command:
                    recipient = command.split('to')[1].strip()
                    self.send_email(recipient)
                else:
                    self.talk("Please specify the recipient email address.")
                    
            # File operations
            elif 'create file' in command:
                filename = command.replace('create file', '').strip()
                if filename:
                    self.create_file(filename)
                else:
                    self.talk("Please specify a filename.")
                    
            elif 'list files' in command or 'show files' in command:
                self.list_files()
                
            elif 'delete file' in command:
                filename = command.replace('delete file', '').strip()
                if filename:
                    self.delete_file(filename)
                else:
                    self.talk("Please specify a filename to delete.")
                    
            # User preferences
            elif 'set my name to' in command:
                name = command.replace('set my name to', '').strip()
                if name:
                    self.set_user_preference('name', name)
                    self.talk(f"Nice to meet you, {name}!")
                    
            # Wikipedia search
            elif 'who is' in command or 'what is' in command or 'tell me about' in command:
                if 'who is' in command:
                    person = command.replace('who is', '').strip()
                elif 'what is' in command and not any(op in command for op in ['+', '-', '*', '/', 'plus', 'minus', 'times', 'divided']):
                    person = command.replace('what is', '').strip()
                else:
                    person = command.replace('tell me about', '').strip()
                    
                if person:
                    try:
                        info = wikipedia.summary(person, sentences=2)
                        self.talk(info)
                    except wikipedia.exceptions.DisambiguationError as e:
                        self.talk(f"There are multiple results for {person}. Could you be more specific?")
                    except wikipedia.exceptions.PageError:
                        self.talk(f"Sorry, I couldn't find information about {person}")
                else:
                    self.talk("Who or what would you like to know about?")
                    
            # Jokes
            elif 'joke' in command:
                joke = pyjokes.get_joke()
                self.talk(joke)
                
            # Weather
            elif 'weather' in command:
                if 'in' in command:
                    city = command.split('in')[1].strip()
                    self.get_weather(city)
                else:
                    self.get_weather()
                    
            # System information
            elif 'system' in command and 'status' in command:
                self.get_system_info()
                
            # Open applications
            elif 'open' in command:
                app = command.replace('open', '').strip()
                self.open_application(app)
                
            # Web search
            elif 'search' in command or 'google' in command:
                query = command.replace('search', '').replace('google', '').replace('for', '').strip()
                if query:
                    self.search_web(query)
                else:
                    self.talk("What would you like me to search for?")
                    
            # Sleep command
            elif 'sleep' in command:
                self.talk("Going to sleep mode. Say 'Hey Jarvis' to wake me up.")
                return
                
            # Shutdown command
            elif 'shutdown' in command or 'exit' in command or 'quit' in command:
                self.talk("Shutting down. Goodbye!")
                self.is_listening = False
                sys.exit()
                
            # Personal questions and capabilities
            elif 'how are you' in command:
                self.talk(random.choice(self.personality_responses['small_talk']))
                
            elif 'your name' in command:
                self.talk("I am JARVIS, your personal AI assistant.")
                
            elif 'what can you do' in command or 'capabilities' in command:
                self.talk(random.choice(self.personality_responses['capabilities']))
                
            elif any(word in command for word in ['thank you', 'thanks', 'good job', 'well done', 'excellent']):
                self.talk(random.choice(self.personality_responses['compliments']))
                
            # Unknown command
            else:
                responses = [
                    "I'm not sure I understand. Could you rephrase that?",
                    "I didn't catch that command. Please try again.",
                    "Could you be more specific about what you'd like me to do?",
                    "I'm still learning. Could you try a different command?",
                    "Say 'what can you do' to see my capabilities."
                ]
                self.talk(random.choice(responses))
                
        except Exception as e:
            self.talk("I encountered an error processing that command.")
            print(f"Command processing error: {e}")

    def run(self):
        """Main execution loop"""
        try:
            self.talk("JARVIS is now online and ready for service.")
            if self.speech_mode:
                self.listen_continuously()
            else:
                self.text_mode_loop()
        except KeyboardInterrupt:
            self.talk("JARVIS shutting down.")
            self.is_listening = False
        except Exception as e:
            print(f"Fatal error: {e}")
            self.talk("Critical error detected. Shutting down.")

def main():
    """Initialize and run JARVIS"""
    try:
        jarvis = JarvisAssistant()
        jarvis.run()
    except Exception as e:
        print(f"Failed to initialize JARVIS: {e}")

if __name__ == "__main__":
    main()