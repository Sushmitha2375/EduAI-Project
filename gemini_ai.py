import google.generativeai as genai

# 🔥 PUT YOUR REAL API KEY
genai.configure(api_key="AIzaSyDnfjAgnHg_Hu7-8vONgPigtxEg6l8LxOE")

model = genai.GenerativeModel("gemini-1.0-pro")


def generate_questions(subject, topic):

    try:
        prompt = f"""
Generate 3 MCQ questions for subject {subject} on topic {topic}.

Format:
Q: question
Options: opt1, opt2, opt3, opt4
Answer: correct_option
"""

        response = model.generate_content(prompt)
        text = response.text

        questions = []
        parts = text.split("Q:")

        for part in parts[1:]:
            lines = part.strip().split("\n")

            question = lines[0]

            options = lines[1].replace("Options:", "").split(",")
            options = [o.strip() for o in options]

            answer = lines[2].replace("Answer:", "").strip()

            questions.append({
                "question": question,
                "options": options,
                "answer": answer
            })

        # 🔥 if Gemini returns nothing → fallback
        if not questions:
            raise Exception("Empty response")

        return questions

    except Exception as e:
        print("Gemini failed:", e)

        # ✅ SUBJECT-WISE FALLBACK (IMPORTANT)
        if subject.lower() == "science":
            return [
                {"question": "Water formula?", "options": ["H2O","CO2","O2","NaCl"], "answer": "H2O"},
                {"question": "Sun is a?", "options": ["Planet","Star","Moon","Asteroid"], "answer": "Star"},
                {"question": "Gas we breathe?", "options": ["Oxygen","CO2","Nitrogen","Helium"], "answer": "Oxygen"}
            ]

        elif subject.lower() == "english":
            return [
                {"question": "Synonym of happy?", "options": ["Sad","Joyful","Angry","Cry"], "answer": "Joyful"},
                {"question": "Opposite of big?", "options": ["Small","Tall","Huge","Wide"], "answer": "Small"},
                {"question": "Plural of child?", "options": ["Childs","Children","Child","Childes"], "answer": "Children"}
            ]

        else:  # math default
            return [
                {"question": "2 + 2 = ?", "options": ["4","3","5","6"], "answer": "4"},
                {"question": "5 + 3 = ?", "options": ["8","6","7","9"], "answer": "8"},
                {"question": "10 - 4 = ?", "options": ["6","5","7","8"], "answer": "6"}
            ]