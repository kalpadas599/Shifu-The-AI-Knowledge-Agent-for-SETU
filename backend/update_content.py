# Script to rebuild knowledge index with comprehensive setuschool.com content
import os
import json

# Comprehensive content from setuschool.com (updated 2025-12-22)
REAL_CONTENT = [
    {
        "url": "https://setuschool.com",
        "text": "Shifu - your personal AI learning coach. Stop searching. Start Learning with a clear path. Just in 3 simple steps: Step 1: Tell Shifu your goal (e.g., 'Want to be a Data Analyst' or 'learn Agentic AI in Finance'?). Step 2: Get your personalized roadmap - Shifu analyzes millions of paths to build the one just for you. Step 3: Access Curated Contents - The best articles, videos, and courses, all in one place."
    },
    {
        "url": "https://setuschool.com/live-workshops",
        "text": "DAP Live Workshops: Vibe Coding a GenAI application(C3) - Class Full, GenAI Powered Transformative HR - Class Full, GenAI-Powered Digital Marketing Mastery - Class Full, Python for All - Class Full, AI Meets Agile - Class Full, Agentic AI for Non-Coders - Class Full, Agentic AI - Build Autonomous Solutions (C1) - Class Full"
    },
    {
        "url": "https://setuschool.com/self-paced-courses",
        "text": "DAP Self Paced Courses: Large Language Modeling (LLM), Generative Business Intelligence (GenBI), MLOPs & LLMOPs, Career Transition with AI, Data Strategy for Senior Professionals, Supervised Learning (ML), Unsupervised Learning (ML), Data Engineering with AWS, Data Engineering with Azure, Data Engineering with Snowflake, PowerBI & Power Automate, Managing Semi-structured Data with NoSQL, RDBMS & SQL (PostgreSQL), Mathematics behind Machine Learning, EDA with Applied Statistics, Time-series Forecasting, Tableau Fundamentals, Excel with Excel"
    },
    {
        "url": "https://setuschool.com/assessments",
        "text": "Skill Based Assessment: SQL, Big Data, Data Science, Python, Java, NoSQL, Machine Learning, RDBMS, PowerBI, Data Engineering with AWS, Large Language Modeling (LLM), Snowflake, MLops, Business Intelligence, Data Engineering with Azure. Profile Based Assessment: Business Analysis, Product Lead/Manager, Data Scientist, LLM Engineer, Data Engineer, ML Engineer, Data Leader, AI Sales Professional, Product Developer, Python Tech Compass"
    },
    {
        "url": "https://setuschool.com/projects",
        "text": "Industry Projects: Analytical Projects, Machine Learning Projects, AI/GenAI Projects, Data Engineering Projects. These projects provide hands-on experience with real-world scenarios and industry use cases."
    },
    {
        "url": "https://setuschool.com/blogs",
        "text": "Blogs & Best Practices: Data Engineering Blogs - Explore expert insights ETL, data lakes, cloud migration, serverless computing, and real-time processing to master practical Data & Cloud Engineering challenges. Data Science Blogs - Explore industry insights on machine learning, deep learning, feature engineering, model deployment, and data storytelling to solve real-world Data Science challenges. NLP-LLM Blogs - Explore practical guidance on text analytics, transformers, embeddings, prompt engineering, and fine-tuning LLMs to build powerful NLP and Generative AI solutions. AI-GenAI Blogs - Insights on AI and Generative AI technologies, applications, and best practices. Career Transition - Navigate expert insights on upskilling, industry trends, hands-on projects, mentorship, and networking to accelerate your career transition into high-growth roles. Leadership in the AI Era - Aspiring CDAOs? Explore Data & AI strategy, decision intelligence, AI-GenAI at scale, and ethical AI to lead with impact in the AI era."
    },
    {
        "url": "https://setuschool.com/mentoring",
        "text": "Mentoring by Pragñan Community: A great Mentor is your guiding light—illuminating hidden potential, navigating challenges, and steering you toward your greatest success. Here you can Schedule Mentoring and Career Coaching Session with Global Technology Leaders. Visit the Pragñan series to listen to the pearls of wisdom of these leaders."
    },
    {
        "url": "https://setuschool.com/contact",
        "text": "Contact Information: Email: mitra@setuschool.com, Phone & WhatsApp: 8100551189, Address: Blob Coworking Space, 7th Floor, Yamuna Building, 86 Golaghata Road, Dakshindari, Ultadanga, Kolkata, West Bengal 700048"
    },
    {
        "url": "https://setuschool.com/about",
        "text": "About SetuSchool: SetuSchool is an AI-driven career guidance and specialized training platform focusing on AI, Data, and GenAI domains. The platform offers both live workshops and self-paced courses designed for professionals looking to upskill in data science, AI, and generative AI technologies. SetuSchool provides personalized learning paths, skill-based and profile-based assessments, industry projects, and mentoring through the Pragñan Community."
    }
]

# Update the setuschool_docs.json file
data_path = os.path.join(os.path.dirname(__file__), "..", "data", "setuschool_docs.json")

# Update with comprehensive content
new_chunks = []
new_sources = []

for i, doc in enumerate(REAL_CONTENT):
    new_chunks.append(doc["text"])
    new_sources.append({"url": doc["url"], "doc_id": i})

# Save updated data
updated_data = {
    "chunks": new_chunks,
    "sources": new_sources
}

with open(data_path, 'w', encoding='utf-8') as f:
    json.dump(updated_data, f, ensure_ascii=False, indent=2)

print(f"✓ Updated {data_path} with {len(new_chunks)} comprehensive content chunks from setuschool.com")
print("\nContent sources:")
for source in new_sources:
    print(f"  - {source['url']}")

print("\n✅ Knowledge base updated successfully!")
print("The chatbot now has information about:")
print("  • Shifu AI coach and personalized roadmaps")
print("  • 7 Live Workshops")
print("  • 18 Self-Paced Courses")
print("  • Skill & Profile Based Assessments")
print("  • Industry Projects")
print("  • Blogs & Best Practices")
print("  • Mentoring by Pragñan Community")
print("  • Contact Information")
