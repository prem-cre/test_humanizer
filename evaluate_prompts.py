
import os
import time
from dotenv import load_dotenv
import google.generativeai as genai
from templates import TEMPLATES

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("Error: GEMINI_API_KEY not found in .env")
    exit(1)

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash-lite")

INPUT_TEXT = '''Artificial Intelligence (AI) has emerged as one of the most influential technologies of the 21st century, reshaping industries, redefining human creativity, and challenging long‑standing assumptions about work, knowledge, and innovation. What was once a speculative idea confined to science fiction has now become a practical reality, embedded in everyday tools and global systems. From healthcare to finance, education to entertainment, AI is no longer a distant concept—it is a living force that continues to evolve at remarkable speed.

In healthcare, AI systems assist doctors in diagnosing diseases with unprecedented accuracy. Machine learning models can analyze medical images, detect anomalies, and even predict patient outcomes based on historical data. This not only accelerates treatment but also democratizes access to expertise, allowing rural clinics to benefit from the same diagnostic precision as urban hospitals. Similarly, in finance, AI algorithms monitor transactions in real time, identifying fraudulent activity and ensuring greater security for millions of users worldwide. The ability to process vast datasets instantly has made AI indispensable in safeguarding digital economies.

Education has also been transformed. Personalized learning platforms powered by AI adapt to individual students’ strengths and weaknesses, offering tailored lessons that maximize comprehension. Teachers can leverage these insights to focus on areas where students struggle, creating a more inclusive and effective learning environment. Meanwhile, in entertainment, AI curates playlists, recommends films, and even generates original music or visual art, blurring the line between human and machine creativity.

Yet, the rise of AI is not without challenges. Ethical concerns surrounding bias, privacy, and accountability remain pressing. Algorithms trained on flawed or incomplete data can perpetuate discrimination, while the automation of jobs raises questions about economic displacement. Policymakers, technologists, and communities must collaborate to ensure that AI serves humanity rather than undermines it. Transparency in design, fairness in application, and inclusivity in governance are essential to building trust in these systems.

Looking ahead, AI’s potential seems limitless. Advances in natural language processing, robotics, and generative models suggest a future where machines can not only assist but also collaborate meaningfully with humans. Imagine legal researchers aided by AI systems that instantly synthesize case law, or architects working alongside generative design tools that propose innovative structures. These possibilities highlight AI’s role not as a replacement for human ingenuity, but as a catalyst that amplifies it.

Ultimately, the story of AI is the story of human ambition. It reflects our desire to extend intelligence beyond biological limits, to create tools that mirror our capacity for learning, reasoning, and imagination. As society navigates this transformation, the challenge lies not in resisting AI, but in shaping it responsibly. By embedding ethical principles, fostering collaboration, and embracing creativity, humanity can ensure that AI becomes a partner in progress rather than a source of division. The future of AI is not predetermined—it is a canvas, and we hold the brush.'''
def evaluate_prompts():
    print("\n" + "="*100)
    print("EVALUATING 10 HUMANIZER PROMPT TEMPLATES")
    print("="*100)
    print(f"INPUT:\n{INPUT_TEXT}")
    print("="*100 + "\n")

    results = []

    for i, prompt in enumerate(TEMPLATES, 1):
        print(f"Testing Template #{i} ... ", end="", flush=True)
        
        system_instruction = (
            "You are a human writer. "
            "Your goal is to humanize the user's text. "
            "Do not include any intro/outro. Only return the humanized text. "
            f"STRATEGY: {prompt}"
        )
        
        try:
            temp_model = genai.GenerativeModel(
                model_name="gemini-2.0-flash-lite",
                system_instruction=system_instruction
            )
            
            response = temp_model.generate_content(INPUT_TEXT)
            output = response.text.strip()
            
            results.append((i, prompt, output))
            print("Done.")
            
            # Tiny delay to avoid rate limits if any
            time.sleep(1)
            
        except Exception as e:
            print(f"FAILED: {e}")
            results.append((i, prompt, f"ERROR: {str(e)}"))

    # Save and display results
    with open("evaluation_results.txt", "w", encoding="utf-8") as f:
        for idx, strategy, output in results:
            f.write(f"--- TEMPLATE #{idx} OUTPUT ---\n")
            f.write(f"{output}\n\n")
            f.write("-" * 80 + "\n\n")

    print("\n" + "="*100)
    print("EVALUATION COMPLETE. Full results saved to 'evaluation_results.txt'")
    print("="*100)

if __name__ == "__main__":
    evaluate_prompts()
