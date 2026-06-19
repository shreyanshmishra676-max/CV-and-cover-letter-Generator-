import ollama
from prompts import SYSTEM_PROMPT
from data_handler import save_user_data, create_session_folder
from generator import generate_documents, save_documents, regenerate_documents
from validator import validate_input, detect_field

def get_job_descriptions():
    job_descriptions = []
    print("=== CV Generator ===\n")
    print("How many job descriptions do you want to apply for?")
    
    while True:
        try:
            count = int(input("Enter number (1-5): "))
            if 1 <= count <= 5:
                break
            print("Please enter a number between 1 and 5.")
        except ValueError:
            print("Please enter a valid number.")
    
    for i in range(count):
        print(f"\nPaste Job Description {i+1} below.")
        print("Press Enter twice when done:\n")
        
        jd_lines = []
        while True:
            line = input()
            if line == "" and jd_lines:
                break
            else:
                jd_lines.append(line)
        
        job_descriptions.append("\n".join(jd_lines))
        print(f"✓ Job Description {i+1} saved.\n")
    
    return job_descriptions

def edit_mode(messages, job_descriptions, folder):
    print("\n=== Edit Mode ===")
    print("You can now request changes to your CV or Cover Letter.")
    print("Type 'done' when you are finished editing.\n")

    while True:
        edit_input = input("What would you like to change? ").strip()

        if edit_input.lower() == "done":
            print("Exiting edit mode.")
            break

        if edit_input == "":
            print("Please describe what you want to change.\n")
            continue

        print("\nRegenerating documents with your changes...\n")
        messages = regenerate_documents(messages, job_descriptions, edit_input, folder)
        print("\nDocuments updated. You can make more changes or type 'done' to finish.\n")

    return messages

def run_chat(job_descriptions):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    jd_text = ""
    for i, jd in enumerate(job_descriptions):
        jd_text += f"\nJob Description {i+1}:\n{jd}\n"

    messages.append({
        "role": "user",
        "content": f"Here are the job descriptions I am applying for:\n{jd_text}\nPlease start collecting my information."
    })

    response = ollama.chat(model="llama3", messages=messages)
    reply = response["message"]["content"]
    messages.append({"role": "assistant", "content": reply})
    print(f"\nAssistant: {reply}\n")

    user_name = "applicant"
    documents_generated = False
    folder = None
    current_field = detect_field(reply)

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            if folder:
                save_user_data(messages, job_descriptions, folder)
            break

        if user_input == "":
            print("Please type a response.\n")
            continue

        is_valid, error_message = validate_input(current_field, user_input)

        if not is_valid:
            print(f"\nInvalid input: {error_message}\n")
            continue

        if "full name" in reply.lower() and user_name == "applicant":
            user_name = user_input
            folder = create_session_folder(user_name)
            print(f"Session folder created: {folder}\n")

        messages.append({"role": "user", "content": user_input})

        response = ollama.chat(model="llama3", messages=messages)
        reply = response["message"]["content"]
        messages.append({"role": "assistant", "content": reply})
        print(f"\nAssistant: {reply}\n")

        current_field = detect_field(reply)

        if "generating your cv and cover letter now" in reply.lower() and not documents_generated:
            documents_generated = True
            print("\nExtracting and saving your documents...\n")
            output, messages = generate_documents(messages, job_descriptions)
            print(output)
            save_documents(output, folder)
            save_user_data(messages, job_descriptions, folder)
            print("\n=== All documents saved successfully ===")
            print(f"Files saved in: {folder}")
            messages = edit_mode(messages, job_descriptions, folder)
            save_user_data(messages, job_descriptions, folder)
            print("\nType 'exit' to quit.")

def main():
    job_descriptions = get_job_descriptions()
    run_chat(job_descriptions)

if __name__ == "__main__":
    main()