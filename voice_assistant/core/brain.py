
import sys, os, random, datetime, math, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class Brain:
    def __init__(self):
        self.conversation_history = []
        self.user_name = None
        print("🧠 Offline Brain ready! No API needed.")
    JOKES = [
        "Why don't scientists trust atoms? Because they make up everything!",
        "Why did the computer go to the doctor? Because it had a virus!",
        "What do you call a fake noodle? An impasta!",
        "Why did the math book look so sad? Because it had too many problems!",
        "What do you call a bear with no teeth? A gummy bear!",
        "Why did the scarecrow win an award? Because he was outstanding in his field!",
        "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads.",
        "Why do programmers prefer dark mode? Because light attracts bugs!",
        "What is a computer's favorite snack? Microchips!",
        "Why was the JavaScript developer sad? Because he didn't know how to 'null' his feelings.",
    ]

    FACTS = [
        "The human brain has about 86 billion neurons.",
        "Honey never spoils — archaeologists found 3000-year-old honey in Egyptian tombs.",
        "A day on Venus is longer than a year on Venus.",
        "Octopuses have three hearts and blue blood.",
        "The Eiffel Tower grows about 6 inches taller in summer due to heat expansion.",
        "Bananas are technically berries, but strawberries are not.",
        "A group of flamingos is called a flamboyance.",
        "The shortest war in history lasted only 38–45 minutes.",
        "Water can boil and freeze at the same time — it's called the triple point.",
        "There are more stars in the universe than grains of sand on all Earth's beaches.",
        "A snail can sleep for 3 years.",
        "Sharks are older than trees — they've existed for over 400 million years.",
        "The average person walks about 100,000 miles in their lifetime.",
        "Lightning strikes Earth about 100 times every second.",
    ]

    GREETINGS = [
        "Hello! I'm Aria, your offline assistant. How can I help you today?",
        "Hi there! Aria here — fully offline and ready to help!",
        "Hey! Great to hear from you. What can I do for you?",
        "Hello! I'm here and ready. What's on your mind?",
    ]

    FAREWELLS = [
        "Goodbye! Have a wonderful day!",
        "See you later! Take care!",
        "Bye! It was nice talking with you!",
        "Farewell! Come back anytime!",
    ]

    THANKS_RESPONSES = [
        "You're welcome! Happy to help.",
        "Anytime! That's what I'm here for.",
        "My pleasure! Is there anything else?",
        "Glad I could help!",
    ]

    
    KNOWLEDGE = {
        # Science
        "speed of light":    "The speed of light is approximately 299,792,458 meters per second, or about 186,000 miles per second.",
        "gravity":           "Gravity is a force that attracts objects with mass toward each other. On Earth, gravity accelerates objects at 9.8 m/s².",
        "dna":               "DNA stands for Deoxyribonucleic Acid. It carries the genetic instructions for the development and function of all living things.",
        "photosynthesis":    "Photosynthesis is the process plants use to convert sunlight, water, and CO2 into glucose and oxygen.",
        "atom":              "An atom is the smallest unit of matter. It consists of a nucleus containing protons and neutrons, surrounded by electrons.",
        "black hole":        "A black hole is a region in space where gravity is so strong that nothing, not even light, can escape from it.",
        "solar system":      "Our solar system has 8 planets: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, and Neptune, all orbiting the Sun.",
        "evolution":         "Evolution is the process by which species change over time through natural selection and genetic mutation.",

        # Technology
        "artificial intelligence": "Artificial Intelligence is the simulation of human intelligence by machines, enabling them to learn, reason, and solve problems.",
        "machine learning":  "Machine learning is a type of AI where systems learn from data and improve their performance without being explicitly programmed.",
        "python":            "Python is a high-level, easy-to-read programming language widely used for AI, web development, data science, and automation.",
        "internet":          "The Internet is a global network of computers that communicate using standardized protocols like TCP/IP.",
        "blockchain":        "Blockchain is a distributed digital ledger that records transactions across many computers in a secure and transparent way.",
        "cloud computing":   "Cloud computing delivers computing services like servers, storage, and software over the internet on a pay-as-you-go basis.",
        "cybersecurity":     "Cybersecurity is the practice of protecting systems, networks, and programs from digital attacks and unauthorized access.",

        # Geography
        "capital of ethiopia":   "The capital of Ethiopia is Addis Ababa, which means 'New Flower' in Amharic.",
        "capital of france":     "The capital of France is Paris.",
        "capital of usa":        "The capital of the United States is Washington, D.C.",
        "capital of china":      "The capital of China is Beijing.",
        "capital of uk":         "The capital of the United Kingdom is London.",
        "capital of japan":      "The capital of Japan is Tokyo.",
        "capital of germany":    "The capital of Germany is Berlin.",
        "capital of brazil":     "The capital of Brazil is Brasília.",
        "largest country":       "The largest country in the world by area is Russia.",
        "largest ocean":         "The largest ocean in the world is the Pacific Ocean.",
        "longest river":         "The longest river in the world is the Nile River in Africa, stretching about 6,650 km.",
        "highest mountain":      "The highest mountain in the world is Mount Everest, standing at 8,849 meters above sea level.",
        "largest continent":     "The largest continent in the world is Asia.",
        "smallest country":      "The smallest country in the world is Vatican City.",

        # Math
        "pi":                "Pi (π) is approximately 3.14159265. It is the ratio of a circle's circumference to its diameter.",
        "fibonacci":         "The Fibonacci sequence is 0, 1, 1, 2, 3, 5, 8, 13, 21... Each number is the sum of the two before it.",
        "pythagorean":       "The Pythagorean theorem states that a² + b² = c², where c is the hypotenuse of a right triangle.",

        # History
        "world war 2":       "World War 2 lasted from 1939 to 1945. It involved most of the world's nations and resulted in about 70-85 million casualties.",
        "world war 1":       "World War 1 lasted from 1914 to 1918. It involved the major world powers and resulted in about 20 million deaths.",
        "moon landing":      "The first moon landing was on July 20, 1969, when NASA astronauts Neil Armstrong and Buzz Aldrin walked on the Moon.",

        # Health
        "vitamins":          "Vitamins are essential nutrients your body needs. Key ones include A, B complex, C, D, E, and K, each with different roles.",
        "exercise":          "Regular exercise improves heart health, strengthens muscles, boosts mood, and reduces the risk of chronic diseases.",
        "sleep":             "Adults need 7-9 hours of sleep per night. Sleep is essential for memory, immune function, and overall health.",
        "water":             "Drinking enough water is vital. Adults should drink about 8 cups or 2 liters of water per day.",

        # About Aria
        "your name":         "My name is Group_2 I'm your offline voice assistant built with Python.",
        "who are you":       "I'm Group_2 , an AI-powered offline voice assistant built with Python, Flask, and rule-based intelligence!",
        "what can you do":   "I can answer questions, tell jokes, share facts, do math, check the time and date, open apps, search the web, and have conversations — all offline!",
        "how old are you":   "I was just created! I'm brand new and ready to help you.",
        "who made you":      "I was built by Group 2 as an AI Systems Project using Python, Flask, and rule-based AI.",
    }

    def think(self, user_input: str) -> str:
        text = user_input.lower().strip()
        self.conversation_history.append({"role": "user", "content": text})

        reply = (
            self._handle_name(text)        or
            self._handle_greeting(text)    or
            self._handle_farewell(text)    or
            self._handle_thanks(text)      or
            self._handle_joke(text)        or
            self._handle_fact(text)        or
            self._handle_math(text)        or
            self._handle_how_are_you(text) or
            self._handle_knowledge(text)   or
            self._handle_what_is(text)     or
            self._fallback(text)
        )

        self.conversation_history.append({"role": "assistant", "content": reply})
        return reply

    def _handle_name(self, text):
        if "my name is" in text:
            name = text.split("my name is")[-1].strip().capitalize()
            if name:
                self.user_name = name
                return f"Nice to meet you, {name}! How can I help you today?"
        if "what is my name" in text or "do you know my name" in text:
            if self.user_name:
                return f"Your name is {self.user_name}! I remembered."
            return "I don't know your name yet. Tell me — what's your name?"
        return None

    def _handle_greeting(self, text):
        greets = ["hello", "hi", "hey", "good morning", "good afternoon",
                  "good evening", "howdy", "greetings", "halo", "salam"]
        if any(g in text for g in greets):
            reply = random.choice(self.GREETINGS)
            if self.user_name:
                reply = reply.replace("!", f", {self.user_name}!")
            return reply
        return None

    def _handle_farewell(self, text):
        byes = ["bye", "goodbye", "see you", "farewell", "take care", "later"]
        if any(b in text for b in byes):
            return random.choice(self.FAREWELLS)
        return None

    def _handle_thanks(self, text):
        thanks = ["thank you", "thanks", "thank u", "thx", "appreciate"]
        if any(t in text for t in thanks):
            return random.choice(self.THANKS_RESPONSES)
        return None

    def _handle_joke(self, text):
        if any(w in text for w in ["joke", "funny", "laugh", "humor", "make me laugh"]):
            return "😄 " + random.choice(self.JOKES)
        return None

    def _handle_fact(self, text):
        if any(w in text for w in ["fact", "interesting", "did you know", "tell me something"]):
            return "🤓 Did you know? " + random.choice(self.FACTS)
        return None

    def _handle_how_are_you(self, text):
        if any(p in text for p in ["how are you", "how do you do", "are you okay", "you okay", "how r u"]):
            responses = [
                "I'm doing great, thank you for asking! I'm fully offline and running smoothly. How about you?",
                "I'm fantastic! Ready to help you with anything. How are you doing?",
                "All systems running perfectly! Thanks for asking. What can I do for you?",
            ]
            return random.choice(responses)
        return None

    def _handle_math(self, text):
        if any(w in text for w in ["calculate", "what is", "compute", "math", "solve", "plus", "minus", "times", "divided"]):
            
            expr = text
            for old, new in [
                ("plus","+"), ("minus","-"), ("times","*"), ("multiplied by","*"),
                ("divided by","/"), ("what is",""), ("calculate",""),
                ("compute",""), ("equals",""), ("=",""), ("the",""),("solve",""),
                ("square root of", "math.sqrt("), ("squared","**2"),
            ]:
                expr = expr.replace(old, new)
            expr = expr.strip()
            if "math.sqrt(" in expr and ")" not in expr.split("math.sqrt(")[-1]:
                expr += ")"
            try:
                result = eval(expr, {"__builtins__": {}, "math": math})
                if isinstance(result, float) and result == int(result):
                    result = int(result)
                return f"The answer is {result} 🔢"
            except:
                pass
        return None

    def _handle_knowledge(self, text):
        for key, answer in self.KNOWLEDGE.items():
            if key in text:
                return answer
        return None

    def _handle_what_is(self, text):
        patterns = ["what is ", "what are ", "tell me about ", "explain ", "define ", "describe "]
        for p in patterns:
            if text.startswith(p):
                topic = text[len(p):].strip().rstrip("?")
                for key, answer in self.KNOWLEDGE.items():
                    if key in topic or topic in key:
                        return answer
               
                
                return (f"That's an interesting question about '{topic}'. "
                        f"I'm an offline assistant so my knowledge is limited, but I'd suggest "
                        f"searching Google for more details. You can say 'search for {topic}' "
                        f"and I'll open Google for you!")
        return None

    def _fallback(self, text):
    
        if "?" in text:
            responses = [
                "That's a great question! I'm an offline assistant, so my knowledge has limits. Try saying 'search for' followed by your topic and I'll Google it for you!",
                "Hmm, I'm not sure about that one. Want me to search Google for you? Just say 'search for...'",
                "Good question! I don't have that answer stored offline. Say 'search for...' and I'll find it online!",
            ]
        else:
            responses = [
                "I understand! Is there something specific I can help you with?",
                "Got it! You can ask me questions, request jokes, hear fun facts, or I can open apps and search the web.",
                f"I'm here to help! Try asking me a question, or say 'tell me a joke' or 'give me a fact'.",
            ]
        return random.choice(responses)

    def clear_memory(self):
        self.conversation_history = []
        self.user_name = None
        print("🧹 Memory cleared!")
