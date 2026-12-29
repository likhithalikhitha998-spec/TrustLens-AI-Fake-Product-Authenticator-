import sys
import os

def main():
    # Arguments: trust_score, image_verdict, detected_obj, dup_rate, fake_count
    trust = sys.argv[1] if len(sys.argv) > 1 else "0"
    img_verdict = sys.argv[2] if len(sys.argv) > 2 else "Unknown"
    det_obj = sys.argv[3] if len(sys.argv) > 3 else "Unknown"
    dup_rate = sys.argv[4] if len(sys.argv) > 4 else "0%"
    fake_count = sys.argv[5] if len(sys.argv) > 5 else "0"

    api_key = os.environ.get("OPENAI_API_KEY", "").strip()

    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            prompt = (
                f"You are an e-commerce fraud analyst. Summarize these forensic findings in 2 short, clear sentences "
                f"and give a final buyer recommendation (Safe to Buy / Caution / Avoid): "
                f"Trust Score={trust}%, Image Verdict={img_verdict}, CNN Detected={det_obj}, "
                f"Duplicate Reviews={dup_rate}, Flagged Spam={fake_count}."
            )
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=110
            )
            verdict = response.choices[0].message.content.strip().replace("\n", " ")
            print(f"GPT_VERDICT={verdict}")
            return
        except Exception:
            pass

    # Automatic fallback if OPENAI_API_KEY is not set
    score_num = int(trust) if trust.isdigit() else 0
    if score_num >= 70 and "Authentic" in img_verdict:
        fallback = f"AI Advisor: Listing appears trustworthy ({trust}% score) with authentic visual metadata ({det_obj}) and natural customer feedback. Safe to proceed with purchase."
    elif score_num >= 40:
        fallback = f"AI Advisor: Mixed signals detected ({trust}% score, {fake_count} spam reviews, {dup_rate} duplicates). Verify seller ratings carefully before buying."
    else:
        fallback = f"AI Advisor: High risk of review manipulation ({fake_count} flagged, {dup_rate} duplicates) or image anomaly ({img_verdict}). Avoid this listing."

    print(f"GPT_VERDICT={fallback}")

if __name__ == "__main__":
    main()
