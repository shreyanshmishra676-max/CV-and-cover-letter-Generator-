import ollama
from datetime import datetime

def generate_documents(messages, job_descriptions):
    generation_prompt = """Generate the final CV and Cover Letter now.

You MUST follow this exact structure, including the separators:

=== CV ===
[write the complete CV here]

=== COVER LETTER ===
[write the complete cover letter here]

Use all the information collected during our conversation.
Tailor both documents to the job descriptions provided.
Do not write anything before === CV === or after the cover letter.
Do not explain or add commentary. Just output the two documents."""

    messages.append({
        "role": "user",
        "content": generation_prompt
    })

    response = ollama.chat(model="llama3", messages=messages)
    reply = response["message"]["content"]

    return reply, messages

def save_documents(output, folder):
    cv_text = ""
    cover_letter_text = ""

    if "=== CV ===" in output and "=== COVER LETTER ===" in output:
        parts = output.split("=== COVER LETTER ===")
        cv_text = parts[0].replace("=== CV ===", "").strip()
        cover_letter_text = parts[1].strip()
    elif "=== CV ===" in output:
        cv_text = output.replace("=== CV ===", "").strip()
        print("Warning: Cover letter not found in output.")
    else:
        cv_text = output.strip()
        print("Warning: Could not detect document separators.")

    cv_filename = f"{folder}/cv.txt"
    with open(cv_filename, "w") as f:
        f.write(cv_text)
    print(f"CV saved to {cv_filename}")

    if cover_letter_text:
        cl_filename = f"{folder}/cover_letter.txt"
        with open(cl_filename, "w") as f:
            f.write(cover_letter_text)
        print(f"Cover Letter saved to {cl_filename}")
    else:
        print("Cover letter was empty — not saved.")

    return cv_filename

def regenerate_documents(messages, job_descriptions, edits, folder):
    edit_prompt = f"""The user wants to make the following changes:
{edits}

Please regenerate both documents incorporating these changes.
Follow the exact same format as before:

=== CV ===
[updated CV here]

=== COVER LETTER ===
[updated cover letter here]"""

    messages.append({
        "role": "user",
        "content": edit_prompt
    })

    response = ollama.chat(model="llama3", messages=messages)
    reply = response["message"]["content"]
    messages.append({"role": "assistant", "content": reply})

    print("\n=== Updated Documents ===\n")
    print(reply)
    save_documents(reply, folder)

    return messages