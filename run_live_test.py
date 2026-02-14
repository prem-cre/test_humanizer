
import os
from dotenv import load_dotenv
import i
import p

# Load environment variables from .env file
load_dotenv()

def run_test():
    input_text = "Trees are home to countless species of birds, insects, and mammals. They provide food in the form of fruits, nuts, and leaves, and shelter through their branches and trunks. Forest ecosystems are intricate webs of life, with trees at the center. Without them, biodiversity would collapse, leading to the extinction of many species."

    print("\n" + "="*80)
    print("LIVE HUMANIZER TEST WITH REAL API")
    print("="*80)
    print(f"INPUT TEXT:\n{input_text}")
    print("="*80)

    # Test i.py
    print("\n[Running i.py (Standard Humanizer) ...]")
    try:
        output_i = i.humanize_text(input_text)
        print(f"OUTPUT (i.py):\n{output_i}")
    except Exception as e:
        print(f"Error in i.py: {e}")

    # Test p.py
    print("\n[Running p.py (Advanced Humanizer) ...]")
    try:
        output_p = p.humanize_text(input_text)
        print(f"OUTPUT (p.py):\n{output_p}")
    except Exception as e:
        print(f"Error in p.py: {e}")

    print("\n" + "="*80)
    print("Test Completed")
    print("="*80 + "\n")

if __name__ == "__main__":
    run_test()
