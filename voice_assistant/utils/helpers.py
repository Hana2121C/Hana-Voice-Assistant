
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def print_banner():
    print("\n" + "="*50)
    print(f"   🎙️  {config.ASSISTANT_NAME} — AI Voice Assistant")
    print("="*50)
    print(f"   Wake word : '{config.WAKE_WORD}'")
    print(f"   AI Model  : {config.AI_MODEL}")
    print(f"   Language  : {config.LANGUAGE}")
    print("="*50)
    print("   Commands:")
    print("   • 'quit' / 'exit'   → Stop the assistant")
    print("   • 'clear memory'    → Reset conversation")
    print("="*50 + "\n")

def is_exit_command(text: str) -> bool:
    return any(w in text.lower() for w in ["quit","exit","stop","goodbye","bye","shutdown","shut down"])

def is_clear_memory_command(text: str) -> bool:
    return any(p in text.lower() for p in ["clear memory","forget everything","start over"])

def clean_text_for_speech(text: str) -> str:
    text = re.sub(r'\*+', '', text)
    text = re.sub(r'#+\s', '', text)
    text = re.sub(r'https?://\S+', 'a link', text)
    text = re.sub(r' +', ' ', text)
    return text.strip()
