import hashlib
import os
import sys
from pathlib import Path

# Add repo root to sys.path
repo_root = Path(__file__).resolve().parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

from app.db.database import engine, SessionLocal
from app.db.models import Base, File

COURSES_DATA = [
    {
        "filename": "CSM352_Computer_Architecture_Cache_Memory.pdf",
        "course_code": "CSM352",
        "dept": "CS",
        "title": "CSM352: Computer Architecture & Cache Memory",
        "content": [
            "Overview of Memory Hierarchies and Cache Design Principles",
            "In modern computer architecture, memory hierarchy resolves the speed gap between high-speed CPU registers and relatively slow main RAM.",
            "Cache memory relies on two fundamental principles of locality: Temporal Locality (if an item is referenced, it will tend to be referenced again soon) and Spatial Locality (if an item is referenced, nearby items will tend to be referenced soon).",
            "Cache Mapping Schemes:",
            "1. Direct Mapping: Each main memory block maps to exactly one cache line (Cache line = Block Address mod Num Lines). Fast lookup, but susceptible to thrashing.",
            "2. Set-Associative Mapping: Memory blocks map to a set of cache lines. N-way set associative allows flexiblity and balances complexity.",
            "3. Fully Associative Mapping: A memory block can be placed in any cache line. Requires associative search hardware.",
            "Eviction and Replacement Policies: Least Recently Used (LRU), First-In First-Out (FIFO), and Random Eviction."
        ]
    },
    {
        "filename": "CSM157_Structured_Program_Design_Notes.pdf",
        "course_code": "CSM157",
        "dept": "CS",
        "title": "CSM157: Introduction to Structured Program Design",
        "content": [
            "Foundations of Structured Programming & Control Flow",
            "Structured programming is a programming paradigm aimed at improving code clarity, quality, and development time by using structured control flow constructs.",
            "The Three Fundamental Control Structures:",
            "1. Sequence: Executing statements sequentially one after another.",
            "2. Selection: Conditional execution using IF-THEN-ELSE and SWITCH statements.",
            "3. Iteration: Repeating statements using WHILE, DO-WHILE, and FOR loops.",
            "Modularization and Top-Down Design: Breaking complex problems into independent procedures and functions with clean interfaces."
        ]
    },
    {
        "filename": "CSM158_Cplusplus_Programming_Lab_Guide.pdf",
        "course_code": "CSM158",
        "dept": "CS",
        "title": "CSM158: Programming with C++ Lab Guide",
        "content": [
            "Practical C++ Syntax, Memory Management, and Pointers",
            "C++ combines procedural and object-oriented programming concepts with direct system memory control.",
            "Key Lab Concepts:",
            "1. Dynamic Memory Allocation: Using new and delete operators to allocate memory on the heap.",
            "2. Pointers & References: Pointer arithmetic, dereferencing (*), and passing parameters by reference (&).",
            "3. Class Constructors & Destructors: Automatic resource management (RAII) and encapsulation.",
            "4. Standard Template Library (STL): Vector, list, map, and algorithm utilities."
        ]
    },
    {
        "filename": "CSM255_Linux_Kernel_OpenSource_OS_Manual.pdf",
        "course_code": "CSM255",
        "dept": "CS",
        "title": "CSM255: Open Source Operating Systems & Linux Kernel",
        "content": [
            "Linux System Architecture, Shell Scripting & Kernel Subsystems",
            "The Linux operating system kernel manages process scheduling, virtual memory, file systems, and network stacks.",
            "Core Topics Covered:",
            "1. Process Management: Process creation via fork(), execution via execve(), and IPC mechanisms.",
            "2. System Calls & Kernel Space: Transitioning from User Mode to Kernel Mode via software interrupts.",
            "3. Network Configuration: Setting up interfaces (ip addr, iptables, dnsmasq, hostapd) for wireless access points and captive portals.",
            "4. Shell Automation: Bash scripts, systemctl service management, and POSIX signal handling."
        ]
    },
    {
        "filename": "CSM259_Database_Concepts_Lecture_Slides.pdf",
        "course_code": "CSM259",
        "dept": "CS",
        "title": "CSM259: Database Concepts and Technologies I",
        "content": [
            "Relational Database Management Systems & SQL Fundamentals",
            "Database management systems provide data independence, concurrency control, transaction management, and crash recovery.",
            "Key Relational Concepts:",
            "1. Entity-Relationship (ER) Modeling: Entities, attributes, primary keys, foreign keys, and cardinalities.",
            "2. Normalization: 1NF, 2NF, 3NF, and BCNF to eliminate redundancy and update anomalies.",
            "3. ACID Properties: Atomicity, Consistency, Isolation, and Durability in transaction processing.",
            "4. Structured Query Language (SQL): SELECT, INSERT, UPDATE, DELETE, JOIN operations, and index optimization."
        ]
    },
    {
        "filename": "CSM281_Java_OOP_Patterns_Inheritance.pdf",
        "course_code": "CSM281",
        "dept": "CS",
        "title": "CSM281: Object Oriented Programming with Java",
        "content": [
            "Java OOP Principles, Interfaces, and Exception Handling",
            "Java provides platform independence via the Java Virtual Machine (JVM) and strong object-oriented features.",
            "The Four Pillars of OOP:",
            "1. Encapsulation: Hiding implementation details via private fields and public getter/setter methods.",
            "2. Inheritance: Extending base classes using the 'extends' keyword for code reuse.",
            "3. Polymorphism: Method overriding (runtime) and method overloading (compile-time).",
            "4. Abstraction: Abstract classes and interfaces defining operational contracts."
        ]
    },
    {
        "filename": "CSM387_Data_Structures_Trees_Graphs_Notes.pdf",
        "course_code": "CSM387",
        "dept": "CS",
        "title": "CSM387: Data Structures I — Trees & Graphs",
        "content": [
            "Advanced Data Structures & Algorithmic Complexity",
            "Efficient organization of data structures enables optimal search, retrieval, and storage operations.",
            "Data Structures Analyzed:",
            "1. Binary Search Trees (BST): Insertion, deletion, in-order traversal, and height-balancing (AVL / Red-Black Trees).",
            "2. Heaps & Priority Queues: Max-heap and min-heap implementations for scheduling.",
            "3. Graph Algorithms: Breadth-First Search (BFS), Depth-First Search (DFS), Dijkstra's shortest path, and Prim's MST.",
            "4. Asymptotic Notation: Big-O analysis for worst-case, average-case, and best-case time complexity."
        ]
    },
    {
        "filename": "CSM395_Artificial_Intelligence_Machine_Learning.pdf",
        "course_code": "CSM395",
        "dept": "CS",
        "title": "CSM395: Introduction to Artificial Intelligence & Machine Learning",
        "content": [
            "Artificial Intelligence Search, Machine Learning Models & Classification",
            "Artificial Intelligence enables computational systems to solve problems, learn from patterns, and make automated decisions.",
            "Key AI & ML Concepts:",
            "1. Search Algorithms: Uninformed search (BFS, DFS) vs Informed search (A* search with heuristic functions).",
            "2. Supervised Learning: Classification using Random Forest, Decision Trees, and Support Vector Machines.",
            "3. Demand Prediction: Using historical access features (day of week, hour of day) to predict workload demand spikes.",
            "4. Collaborative Filtering: Recommender systems using co-occurrence matrices and item similarity metrics."
        ]
    },
    {
        "filename": "CSM478_Computer_Networks_Protocols_Notes.pdf",
        "course_code": "CSM478",
        "dept": "CS",
        "title": "CSM478: Computer Networks & Protocol Engineering",
        "content": [
            "OSI & TCP/IP Stack, Wireless APs & Peer-to-Peer Caching",
            "Computer networks establish communication protocols across physical links, local networks, and autonomous routing domains.",
            "Network Architecture Topics:",
            "1. Transport Layer: TCP reliable byte-stream delivery vs UDP datagram delivery.",
            "2. Captive Portal Mechanism: DNS redirection via dnsmasq and HTTP interception via iptables.",
            "3. Local Caching Nodes: Reducing WAN bandwidth consumption by caching popular resources on local LAN access points.",
            "4. SHA-256 Digest Tracking: Hash verification ensuring local node cached copies mirror remote source materials."
        ]
    },
    {
        "filename": "CSM494_Computer_Security_Cryptography_SHA256.pdf",
        "course_code": "CSM494",
        "dept": "CS",
        "title": "CSM494: Computer Security & Cryptography",
        "content": [
            "Symmetric/Asymmetric Encryption, Cryptographic Hashes & Authentication",
            "Information security safeguards systems against unauthorized access, eavesdropping, and data tampering.",
            "Security Engineering Topics:",
            "1. Cryptographic Hash Functions: SHA-256 one-way hashing for file integrity and verification digests.",
            "2. Constant-Time Authentication: Preventing timing attacks by using constant-time string comparison algorithms.",
            "3. Server-Side Request Forgery (SSRF): Sanitizing outbound fetch URLs and blocking internal IP ranges (127.x, 10.x, 192.168.x).",
            "4. Data Confidentiality & Authorization: Restricting student assignment access and enforcing admin secret credentials."
        ]
    },
    {
        "filename": "CSM495_Software_Engineering_Agile_Scrum_Docs.pdf",
        "course_code": "CSM495",
        "dept": "CS",
        "title": "CSM495: Introduction to Software Engineering & Agile Methods",
        "content": [
            "Agile Development, Systems Integration & Quality Assurance",
            "Software engineering applies disciplined principles to software design, testing, deployment, and maintenance.",
            "Agile Principles & Architecture:",
            "1. Microservices & Layered Architecture: Decoupling frontend web UIs from FastAPI backend engines.",
            "2. Automated Test Suites: Integration testing with pytest and in-process TestClient execution.",
            "3. Continuous Integration: Verifying system builds, schema migrations, and route authentication.",
            "4. System Documentation: Ensuring project claims accurately match physical implementation capabilities."
        ]
    },
    {
        "filename": "MATH161_Pure_Mathematics_Past_Questions_2025.pdf",
        "course_code": "MATH161",
        "dept": "CS",
        "title": "MATH161: Introductory Pure Mathematics I — Revision Guide",
        "content": [
            "Set Theory, Functions, Complex Numbers & Calculus Fundamentals",
            "Pure mathematics provides the formal logical foundation for theoretical computer science and algorithm design.",
            "Mathematical Topics Covered:",
            "1. Set Theory & Relations: Equivalence relations, partial orderings, and cardinality of sets.",
            "2. Differential Calculus: Derivatives, chain rule, implicit differentiation, and Taylor series expansion.",
            "3. Integral Calculus: Definite and indefinite integrals, integration by parts, and applications to area/volume.",
            "4. Complex Numbers: Argand diagrams, Euler's formula, De Moivre's theorem, and complex roots."
        ]
    }
]


def create_pdf(file_path: Path, title: str, paragraphs_text: list):
    """Generates a valid, readable PDF document using ReportLab."""
    doc = SimpleDocTemplate(
        str(file_path),
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=12
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        textColor=colors.HexColor('#334155'),
        spaceAfter=10
    )
    
    story = []
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Department of Computer Science — KNUST</b>", body_style))
    story.append(Spacer(1, 12))
    
    for text in paragraphs_text:
        story.append(Paragraph(text, body_style))
        story.append(Spacer(1, 8))
        
    doc.build(story)


def main():
    print("Generating 100% valid, readable PDF files for all course materials...")
    cache_dir = repo_root / "cache_storage"
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    db = SessionLocal()
    try:
        Base.metadata.create_all(bind=engine)
        
        for item in COURSES_DATA:
            filename = item["filename"]
            target_path = cache_dir / filename
            
            # Create valid PDF using ReportLab
            create_pdf(target_path, item["title"], item["content"])
            
            file_size = target_path.stat().st_size
            sha256 = hashlib.sha256(target_path.read_bytes()).hexdigest()
            
            # Check if file exists in DB
            db_file = db.query(File).filter(File.name == filename).first()
            if not db_file:
                db_file = File(
                    name=filename,
                    original_url=f"https://vclass.knust.edu.gh/materials/{filename}",
                    local_path=str(target_path),
                    dept=item["dept"],
                    course_code=item["course_code"],
                    file_size=file_size,
                    content_type="application/pdf",
                    sha256_hash=sha256,
                    access_count=10,
                    is_pinned=False
                )
                db.add(db_file)
            else:
                db_file.local_path = str(target_path)
                db_file.file_size = file_size
                db_file.sha256_hash = sha256
                db_file.content_type = "application/pdf"
            
            print(f"  [OK] {filename} (Size: {file_size} bytes, SHA256: {sha256[:12]}...)")
            
        db.commit()
        print("\nAll 12 course materials re-seeded with 100% valid PDF files & updated DB records!")
    finally:
        db.close()

if __name__ == "__main__":
    main()
