from flask import Flask, render_template, request, jsonify, send_file
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import re

app = Flask(__name__)

# ==========================================================
# PROGRAM DATA
# ==========================================================
DATA = {
    "Program": {
        "exam_date": ["13 October 2025", "14 October 2025", "15 October 2025"],
        "registration_date": "30 October 2025",
        "fees_structure": {
            "first_year": 280000,
            "second_year": 315000,
            "third_year": 335000,
            "fourth_year": 335000
        }
    },

    # ==========================================================
    # SYLLABUS SECTION
    # ==========================================================
    "Syllabus": {
        "database management systems": {
            "Unit I": "Database system, relational model, ER model, Three-schema architecture, ER→Table conversion, Data Models.",
            "Unit II": "Relational algebra: selection, projection, set ops, joins, division, grouping, relational operators.",
            "Unit III": "Database design: Functional dependency, normalization (1NF–BCNF–5NF), decomposition.",
            "Unit IV": "Constraints, Views, SQL (DDL/DML), PL/SQL basics: procedures, functions, cursors, triggers.",
            "Unit V": "Query processing, optimization, transactions, ACID, concurrency control, recovery."
        },
        "python programming": {
            "Unit I": "Introduction to Python, installation, basics, I/O, data types.",
            "Unit II": "Sequences: Strings, Lists, Tuples, Dictionaries, Sets, slicing, built-in functions.",
            "Unit III": "Control flow: conditionals, loops, comprehensions, booleans.",
            "Unit IV": "Functions, modules, OOP basics, classes, polymorphism.",
            "Unit V": "Exception handling, file I/O, NumPy, SymPy, matplotlib basics."
        },
        "processor architecture & interfacing": {
            "Unit I": "Microcomputer intro, CPU, memory, I/O, architectures, assembly basics.",
            "Unit II": "8086 architecture, addressing modes, instruction set.",
            "Unit III": "80386 architecture, real mode, register set.",
            "Unit IV": "Arduino intro, microcontroller basics, programming structure.",
            "Unit V": "Arduino interfacing, sensors, communication protocols."
        },
        "software engineering": {
            "Unit I": "Software process models, Agile, SDLC, requirements analysis.",
            "Unit II": "Software design concepts, modularity, cohesion, coupling.",
            "Unit III": "UML diagrams, DFD, flowcharts, documentation.",
            "Unit IV": "Testing strategies, debugging, verification & validation.",
            "Unit V": "Software project management, configuration, risk management."
        },
        "data structures and algorithms": {
            "Unit I": "Introduction, complexity, arrays, linked lists.",
            "Unit II": "Stacks, queues, recursion.",
            "Unit III": "Trees, traversals, BST.",
            "Unit IV": "Graphs, BFS, DFS, shortest paths.",
            "Unit V": "Sorting & searching algorithms."
        }
    }
}

# ==========================================================
# SOC SY CLASS DATA (Teacher + Subject Faculty)
# ==========================================================
DATA["SY"] = {
    1: {"class_teacher": {"name": "Prof. Sneha Singha", "email": "sneha.singha@mituniversity.edu.in", "phone": "7875790685"},
        "subjects": {"Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)", 
                     "Database Management Systems": "Dr. Jagannath Nalavade (JN)", 
                     "Software Engineering": "Prof. Sneha Singha (SS)", 
                     "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)", 
                     "Python Programming Lab": "Prof. Sneha Singha / Prof. Kanchan Wankhade (SS / KVW)"}}, 

    2: {"class_teacher": {"name": "Prof. Vaibhav Sawalkar", "email": "vaibhav.sawalkar@mituniversity.edu.in", "phone": "9665368452"}, 
        "subjects": {"Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)", 
                     "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)", 
                     "Software Engineering": "Prof. Rashmi Tuptewar (RT)",
                     "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)",
                     "Python Programming Lab": "Prof. Sneha Singha / Prof. Komal Munde (SS / KSM)"}},
    
    3: {"class_teacher": {"name": "Prof. Vrushali Kondhalkar", "email": "vrushali.kondhalkar@mituniversity.edu.in", "phone": "8237323676"},
        "subjects": {"Data Structures and Algorithms": "Prof. Vrushali Kondhalkar (VVK)",
                     "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
                     "Software Engineering": "Prof. . Komal Munde(KSM)",
                     "Processor Architecture & Interfacing (PAI)": "Dr. Madhukar Nimbalkar (MVN)",
                     "Python Programming Lab": "Prof. Komal Munde / Prof. Sneha Singha (KSM / SS)"}},
     4: {
        "class_teacher": {"name": "Prof. Anuja Chincholkar", "email": "anuja.chincholkar@mituniversity.edu.in ", "phone": "9623372566"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Vrushali Kondhalkar (VVK)",
            "Database Management Systems": "Prof. Sachin Jagadale (SMJ)",
            "Software Engineering": "Prof. Anuja Chincholkar (APC)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Dr. Madhukar Nimbalkar (MVN)",
            "Python Programming Lab": "Prof. Kanchan Wankhade /  Prof. Anuja Chincholkar"
        }
    },
     5: {"class_teacher": {"name": "Prof. Nitin Alzende", "email": "nitin.alzende@mituniversity.edu.in", "phone": "9881007542"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Bhagyashree Shendkar (BS)",
            "Database Management Systems": "Prof. Sachin Jagadale (SMJ)",
            "Software Engineering": "Prof. Nitin Alzende (NA)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Harshad Lokhande",
            "Python Programming Lab": "Prof. Chaitanya Garware / Prof. Nitin AlZende"
        }
    },
    6: {
        "class_teacher": {"name": "Prof. Anuja Chincholkar", "email": "anuja.chincholkar@mituniversity.edu.in", "phone": "9867345788"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Vrushali Kondhalkar (VVK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Anuja Chincholkar (APC)",
            "Processor Architecture & Interfacing (PAI)": "Dr. Madhukar Nimbalkar (MVN)",
            "Python Programming Lab": "Prof. Komal Munde / Prof. Sneha Singha (KSM / SS)"
        }
    },
    7: {
        "class_teacher": {"name": "Prof. Bhushan Bhokse", "email": "bhushan.bhokse@mituniversity.edu.in", "phone": "9511686571"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Bhagyashree Patil (BVP)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)",
            "Python Programming Lab": "Prof. Sneha Singha / Prof. Komal Munde (SS / KSM)"
        }
    },
    8: {
        "class_teacher": {"name": "Prof. Kanchan Wankhade", "email": "kanchan.wankhade@mituniversity.edu.in", "phone": "9865487123"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Vrushali Kondhalkar (VVK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Anuja Chincholkar (APC)",
            "Processor Architecture & Interfacing (PAI)": "Dr. Madhukar Nimbalkar (MVN)",
            "Python Programming Lab": "Prof. Komal Munde / Prof. Sneha Singha (KSM / SS)"
        }
    },
    9: {
        "class_teacher": {"name": "Prof. Moushmee Kuri", "email": "moushmee.kuri@mituniversity.edu.in", "phone": "9876543120"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Anuja Chincholkar (APC)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)",
            "Python Programming Lab": "Prof. Sneha Singha / Prof. Komal Munde (SS / KSM)"
        }
    },
    10: {
        "class_teacher": {"name": "Prof. Vaishnavi Deshmukh", "email": "vaishnavi.deshmukh@mituniversity.edu.in", "phone": "9765985478"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Bhagyashree Patil (BVP)",
            "Processor Architecture & Interfacing (PAI)": "Dr. Madhukar Nimbalkar (MVN)",
            "Python Programming Lab": "Prof. Komal Munde / Prof. Sneha Singha (KSM / SS)"
        }
    },
    11: {
        "class_teacher": {"name": "Prof. Prachi Bhore", "email": "prachi.bhore@mituniversity.edu.in", "phone": "9922874567"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Vrushali Kondhalkar (VVK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Anuja Chincholkar (APC)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)",
            "Python Programming Lab": "Prof. Sneha Singha / Prof. Komal Munde (SS / KSM)"
        }
    },
    12: {
        "class_teacher": {"name": "Prof. Harshada Ghule", "email": "harshada.ghule@mituniversity.edu.in", "phone": "9087654321"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Vrushali Kondhalkar (VVK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Bhagyashree Patil (BVP)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)",
            "Python Programming Lab": "Prof. Sneha Singha / Prof. Komal Munde (SS / KSM)"
        }
    },
    13: {
        "class_teacher": {"name": "Prof. Kalyani Shinde", "email": "kalyani.shinde@mituniversity.edu.in", "phone": "9856743128"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Bhagyashree Patil (BVP)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)",
            "Python Programming Lab": "Prof. Komal Munde / Prof. Sneha Singha (KSM / SS)"
        }
    },
    14: {
        "class_teacher": {"name": "Prof. Shruti Borse", "email": "shruti.borse@mituniversity.edu.in", "phone": "9887765432"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Anuja Chincholkar (APC)",
            "Processor Architecture & Interfacing (PAI)": "Dr. Madhukar Nimbalkar (MVN)",
            "Python Programming Lab": "Prof. Sneha Singha / Prof. Komal Munde (SS / KSM)"
        }
    },
    15: {
        "class_teacher": {"name": "Prof. Rutuja Mane", "email": "rutuja.mane@mituniversity.edu.in", "phone": "9012456783"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Bhagyashree Patil (BVP)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)",
            "Python Programming Lab": "Prof. Komal Munde / Prof. Sneha Singha (KSM / SS)"
        }
    },
    16: {
        "class_teacher": {"name": "Prof. Pooja Patil", "email": "pooja.patil@mituniversity.edu.in", "phone": "9825476134"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Vrushali Kondhalkar (VVK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Anuja Chincholkar (APC)",
            "Processor Architecture & Interfacing (PAI)": "Dr. Madhukar Nimbalkar (MVN)",
            "Python Programming Lab": "Prof. Sneha Singha / Prof. Komal Munde (SS / KSM)"
        }
    },
    17: {
        "class_teacher": {"name": "Prof. Yogita Gade", "email": "yogita.gade@mituniversity.edu.in", "phone": "9687451234"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Anuja Chincholkar (APC)",
            "Processor Architecture & Interfacing (PAI)": "Prof. Bhushan Bhokse (BB)",
            "Python Programming Lab": "Prof. Komal Munde / Prof. Sneha Singha (KSM / SS)"
        }
    },
    18: {
        "class_teacher": {"name": "Prof. Rachana Kulkarni", "email": "rachana.kulkarni@mituniversity.edu.in", "phone": "9865314278"},
        "subjects": {
            "Data Structures and Algorithms": "Prof. Moushmee Kuri (MMK)",
            "Database Management Systems": "Prof. Vaibhav Sawalkar (VPS)",
            "Software Engineering": "Prof. Bhagyashree Patil (BVP)",
            "Processor Architecture & Interfacing (PAI)": "Dr. Madhukar Nimbalkar (MVN)",
            "Python Programming Lab": "Prof. Sneha Singha / Prof. Komal Munde (SS / KSM)"
        }
    }
}

# ==========================================================
# ROUTES
# ==========================================================
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    q = request.get_json().get("question", "").lower()

    # === FEES ===
    if "fee" in q or "fees" in q:
        fees = DATA["Program"]["fees_structure"]
        answer = "\n".join([f"{year.replace('_', ' ').title()}: ₹{amt}" for year, amt in fees.items()])
        return jsonify({"answer": "💰 Fees Structure:\n" + answer})

    # === EXAM DATES ===
    if "exam" in q:
        return jsonify({"answer": "🗓 Exam Dates: " + ", ".join(DATA["Program"]["exam_date"])})
    if "registration" in q:
        return jsonify({"answer": f"📝 Registration Date: {DATA['Program']['registration_date']}"})

    # === CLASS TEACHER ===
    match = re.search(r"sy\s*(\d+)", q)
    if match:
        sy_num = int(match.group(1))
        if "class teacher" in q:
            if sy_num in DATA["SY"]:
                teacher = DATA["SY"][sy_num]["class_teacher"]
                return jsonify({"answer": f"👩‍🏫 Class Teacher of SY{sy_num}: {teacher}"})
            else:
                return jsonify({"answer": f"No data found for SY{sy_num}."})

        # === SUBJECT FACULTY ===
        for sub in ["dbms", "dsa", "se", "pai", "python"]:
            if sub in q:
                faculty = DATA["SY"][sy_num]["subjects"].get(sub.upper(), None)
                if not faculty:
                    faculty = next((f for s, f in DATA["SY"][sy_num]["subjects"].items() if sub in s.lower()), None)
                if faculty:
                    return jsonify({"answer": f"📘 {sub.upper()} in SY{sy_num} is taught by {faculty}."})
                else:
                    return jsonify({"answer": f"No faculty found for {sub.upper()} in SY{sy_num}."})

    # === SYLLABUS ===
    for subj, content in DATA["Syllabus"].items():
        if subj.split()[0] in q or subj.lower() in q:
            lines = "\n".join([f"{u}: {t}" for u, t in content.items()])
            return jsonify({
                "answer": f"📚 Syllabus for {subj.title()}:\n{lines}",
                "download_option": f"/download_syllabus/{subj.replace(' ', '_')}"
            })

    return jsonify({"answer": "❓ Try asking: syllabus, class teacher name, faculty name, fees, or exam date."})


@app.route("/download_syllabus/<subject>")
def download_syllabus(subject):
    subject = subject.replace("_", " ").lower()
    syllabus = DATA["Syllabus"].get(subject, None)
    if not syllabus:
        return jsonify({"error": "Syllabus not found"}), 404

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(180, 750, f"Syllabus - {subject.title()}")
    c.setFont("Helvetica", 12)
    y = 710
    for unit, text in syllabus.items():
        c.drawString(60, y, f"{unit}: {text}")
        y -= 30
    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"{subject.title()}_Syllabus.pdf", mimetype="application/pdf")


if __name__ == "__main__":
    app.run(debug=True)
