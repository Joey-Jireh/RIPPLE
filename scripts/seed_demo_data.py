"""
RIPPLE Seed Script — 4-Year Curriculum Physical File Seeding
Generates real physical document files on disk under cache_storage/
and registers them in ripple.db across Years 1, 2, 3, and 4.
"""
import os
import sys
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Ensure repository root is in sys.path
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.db.database import SessionLocal, engine
from shared.db_models import Base, File, BandwidthSaving, AccessLog, CrawlerSource

# Create tables if not exist
Base.metadata.create_all(bind=engine)

def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)

# 4-Year Curriculum Sample Content Specs
CURRICULUM_DATA = [
    # Year 1 Courses
    {
        "course_code": "CSM157",
        "name": "CSM157_Structured_Program_Design_Notes.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM157/notes.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 157: Structured Program Design\n\n"
            "Chapter 1: Control Flow & Modular Decomposition\n"
            "1. Flowcharts and Pseudocode standards\n"
            "2. Top-down stepwise refinement techniques\n"
            "3. Variable scoping and function parameter passing\n"
            "4. Selection structures (if-else, switch) and iteration loops (while, for)\n\n"
            "Sample Exercise: Write a structured algorithm to compute prime numbers using the Sieve of Eratosthenes."
        ),
    },
    {
        "course_code": "CSM158",
        "name": "CSM158_Cplusplus_Programming_Lab_Guide.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM158/lab_guide.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 158: Programming with C++\n\n"
            "Lab 4: Pointers, Dynamic Memory Allocation and References\n"
            "1. Stack vs Heap allocation using new and delete operators\n"
            "2. Pointer arithmetic and array navigation\n"
            "3. Memory leaks and RAII (Resource Acquisition Is Initialization)\n"
            "4. Structs and basic class declarations in C++\n"
        ),
    },
    {
        "course_code": "MATH161",
        "name": "MATH161_Pure_Mathematics_Past_Questions_2025.pdf",
        "url": "https://vclass.knust.edu.gh/courses/MATH161/pasco2025.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST College of Science - MATH 161: Introductory Pure Mathematics I\n\n"
            "Past Mid-Semester Examination Questions\n"
            "Q1: Evaluate the limit as x approaches 0 for sin(5x)/x.\n"
            "Q2: Find the derivative of f(x) = e^(2x) * cos(3x) from first principles.\n"
            "Q3: Prove by mathematical induction that 1 + 2 + ... + n = n(n+1)/2 for all n >= 1."
        ),
    },

    # Year 2 Courses
    {
        "course_code": "CSM259",
        "name": "CSM259_Database_Concepts_Lecture_Slides.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM259/database_slides.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 259: Database Concepts & Technologies\n\n"
            "Module 3: Relational Algebra & Normalization (1NF to BCNF)\n"
            "1. Entity-Relationship (ER) Diagramming\n"
            "2. Primary keys, foreign keys, and referential integrity\n"
            "3. Functional dependencies and eliminating update anomalies\n"
            "4. SQL DDL and DML queries (SELECT, JOIN, GROUP BY, HAVING)\n"
        ),
    },
    {
        "course_code": "CSM281",
        "name": "CSM281_Java_OOP_Patterns_Inheritance.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM281/java_oop.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 281: Object Oriented Programming with Java\n\n"
            "Topic: Encapsulation, Polymorphism, and Interface Design\n"
            "1. Abstract classes vs Interfaces in Java 17+\n"
            "2. Exception handling with try-catch-finally and custom exceptions\n"
            "3. Java Collections Framework (ArrayList, HashMap, HashSet)\n"
            "4. Generics and lambda expression syntax\n"
        ),
    },
    {
        "course_code": "CSM255",
        "name": "CSM255_Linux_Kernel_OpenSource_OS_Manual.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM255/linux_manual.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 255: Open Source Operating Systems\n\n"
            "Lab Manual: Process Management & Bash Shell Scripting\n"
            "1. Inspection tools: top, htop, ps aux, kill -9\n"
            "2. Linux File Hierarchy Standard (FHS): /etc, /var, /usr, /proc\n"
            "3. Systemd service creation and systemctl management\n"
            "4. Writing automation scripts with awk, sed, and grep\n"
        ),
    },

    # Year 3 Courses
    {
        "course_code": "CSM352",
        "name": "CSM352_Computer_Architecture_Cache_Memory.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM352/cache_architecture.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 352: Computer Architecture\n\n"
            "Chapter 5: Memory Hierarchy, Cache Design, and Eviction Policies\n"
            "1. Direct-mapped vs N-way set associative caches\n"
            "2. Cache hit ratio calculation and AMAT (Average Memory Access Time)\n"
            "3. Eviction algorithms: Least Recently Used (LRU) and First-In First-Out (FIFO)\n"
            "4. Cache coherence protocols (MESI / MOESI) in multi-core systems\n"
        ),
    },
    {
        "course_code": "CSM387",
        "name": "CSM387_Data_Structures_Trees_Graphs_Notes.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM387/ds_trees_graphs.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 387: Data Structures I\n\n"
            "Lecture 8: AVL Trees, Red-Black Trees, and Graph Traversal\n"
            "1. Self-balancing binary search trees and tree rotations\n"
            "2. Breadth-First Search (BFS) vs Depth-First Search (DFS)\n"
            "3. Shortest path algorithms: Dijkstra's and Bellman-Ford\n"
            "4. Asymptotic time complexity analysis: Big-O, Big-Omega, Big-Theta\n"
        ),
    },
    {
        "course_code": "CSM395",
        "name": "CSM395_Artificial_Intelligence_Machine_Learning.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM395/ai_ml_overview.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 395: Introduction to Artificial Intelligence\n\n"
            "Overview: Heuristic Search & Supervised Machine Learning\n"
            "1. A* Search algorithm and admissible heuristic functions\n"
            "2. Decision Tree classification and Information Gain / Entropy\n"
            "3. Collaborative Filtering vs Content-Based Recommendation Systems\n"
            "4. Evaluating ML models: Precision, Recall, F1-Score, and Confusion Matrix\n"
        ),
    },

    # Year 4 Courses
    {
        "course_code": "CSM478",
        "name": "CSM478_Computer_Networks_Protocols_Notes.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM478/networking_protocols.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 478: Computer Networks\n\n"
            "Unit 4: Transport & Network Layer Architecture (TCP/IP vs OSI)\n"
            "1. TCP 3-way handshake and congestion control (Reno, Cubic)\n"
            "2. IP Addressing, CIDR subnetting, and NAT (Network Address Translation)\n"
            "3. DNS resolution flow and local captive portal redirection\n"
            "4. Socket programming with Python socket module\n"
        ),
    },
    {
        "course_code": "CSM494",
        "name": "CSM494_Computer_Security_Cryptography_SHA256.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM494/security_cryptography.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 494: Computer Security\n\n"
            "Chapter 3: Cryptographic Hash Functions & Digital Signatures\n"
            "1. SHA-256 block hashing and avalanche effect property\n"
            "2. Asymmetric RSA encryption and key exchange (Diffie-Hellman)\n"
            "3. Digital certificates and TLS/SSL handshake\n"
            "4. Preventing File Tampering & Man-in-the-Middle (MitM) attacks\n"
        ),
    },
    {
        "course_code": "CSM495",
        "name": "CSM495_Software_Engineering_Agile_Scrum_Docs.pdf",
        "url": "https://vclass.knust.edu.gh/courses/CSM495/software_eng.pdf",
        "dept": "CS",
        "content": (
            "%PDF-1.4\n"
            "KNUST Department of Computer Science - CSM 495: Introduction to Software Engineering\n\n"
            "Module 2: Software Lifecycle Models & CI/CD Pipelines\n"
            "1. Agile Scrum methodology: Sprints, Backlogs, and Daily Standups\n"
            "2. UML Modeling: Use Case Diagrams, Sequence Diagrams, Architecture Diagrams\n"
            "3. Automated testing strategies: Unit, Integration, and System Testing\n"
            "4. Version control workflows with Git, Pull Requests, and Feature Branching\n"
        ),
    },
]

def seed_database():
    print("=" * 60)
    print("STARTING 4-YEAR CURRICULUM PHYSICAL FILE SEEDING")
    print("=" * 60)

    db = SessionLocal()

    # Create physical cache storage directory
    storage_dir = REPO_ROOT / "cache_storage"
    storage_dir.mkdir(parents=True, exist_ok=True)

    seeded_files_count = 0
    total_bytes_seeded = 0

    now = _utcnow()

    for item in CURRICULUM_DATA:
        # Write physical file payload to disk
        local_file_path = storage_dir / item["name"]
        raw_bytes = item["content"].encode("utf-8")
        
        # Pad file content with realistic byte size (~15MB to 35MB for demo metrics)
        padded_bytes = raw_bytes + (b"\n% RIPPLE Cached Payload\n" * 150000)
        
        with open(local_file_path, "wb") as f:
            f.write(padded_bytes)

        file_size = len(padded_bytes)
        sha256_hash = hashlib.sha256(padded_bytes).hexdigest()

        # Check if record exists
        existing = db.query(File).filter(File.original_url == item["url"]).first()
        if not existing:
            file_rec = File(
                name=item["name"],
                original_url=item["url"],
                local_path=str(local_file_path),
                sha256_hash=sha256_hash,
                file_size=file_size,
                content_type="application/pdf",
                dept=item["dept"],
                course_code=item["course_code"],
                fetch_date=now - timedelta(days=2),
                last_accessed=now,
                access_count=15,
                is_pinned=True,
            )
            db.add(file_rec)
            db.flush()

            # Seed realistic download access logs & bandwidth savings
            for i in range(12):
                log_time = now - timedelta(hours=i * 4)
                db.add(AccessLog(
                    file_id=file_rec.id,
                    accessed_at=log_time,
                    day_of_week=log_time.weekday(),
                    hour_of_day=log_time.hour,
                    week_of_semester=4,
                ))
                db.add(BandwidthSaving(
                    file_id=file_rec.id,
                    file_size=file_size,
                    served_at=log_time,
                ))

            seeded_files_count += 1
            total_bytes_seeded += file_size * 12
            print(f"  [+] Seeded Physical File: {item['course_code']} - {item['name']} ({file_size // 1024} KB)")

    # Seed Crawler Source URLs
    crawler_sources = [
        "https://vclass.knust.edu.gh/dept/computer-science/year1",
        "https://vclass.knust.edu.gh/dept/computer-science/year2",
        "https://vclass.knust.edu.gh/dept/computer-science/year3",
        "https://vclass.knust.edu.gh/dept/computer-science/year4",
    ]
    for url in crawler_sources:
        if not db.query(CrawlerSource).filter(CrawlerSource.url == url).first():
            db.add(CrawlerSource(url=url, dept="CS", status="active", last_crawled=now))

    db.commit()
    db.close()

    print("\n" + "=" * 60)
    print(f"SUCCESSFULLY SEEDED {seeded_files_count} PHYSICAL CURRICULUM FILES!")
    print(f"Total Bandwidth Saved Metric Seeded: {total_bytes_seeded / (1024**3):.2f} GB")
    print("=" * 60)

if __name__ == "__main__":
    seed_database()
