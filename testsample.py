import pandas as pd
import random

# Base Legitimate Jobs
legit_jobs = [
    {
        "title": "VLSI Design Engineer - Memory Architectures", 
        "department": "Hardware Engineering", 
        "company_profile": "Leading semiconductor research firm.", 
        "description": "Seeking an engineer for the VLSI Design of a Resistive RAM Based Memory Array. The role involves simulating core RRAM architectures and drafting problem statements.", 
        "requirements": "Proficiency in modern VLSI design tools and deep understanding of memory characteristics.", 
        "benefits": "Health insurance, 401k, stock options, and relocation assistance."
    },
    {
        "title": "Senior C++ Developer", 
        "department": "Software Engineering", 
        "company_profile": "Global software solutions provider specializing in low-latency systems.", 
        "description": "Develop high-performance backend systems, optimize memory management, and debug complex architectural errors.", 
        "requirements": "5+ years of C++ experience, mastery of STL, and multithreading.", 
        "benefits": "Competitive salary, remote work options, continuous learning budget."
    },
    {
        "title": "Production Assistant - Feature Film", 
        "department": "Production", 
        "company_profile": "Award-winning production house.", 
        "description": "Assist the directorial team on an upcoming major Hindi film. Coordinate set schedules, manage logistics, and support the cinematography crew.", 
        "requirements": "Fluent in Hindi, strong organizational skills, and ability to work long set hours.", 
        "benefits": "Travel allowance, catered meals on set, and screen credit."
    },
    {
        "title": "Machine Learning Engineer", 
        "department": "AI Research", 
        "company_profile": "Tech startup building NLP solutions.", 
        "description": "Train and deploy deep learning models including Bi-LSTMs and transformers for text classification.", 
        "requirements": "Python, TensorFlow, experience with sequence models and class imbalance.", 
        "benefits": "Flexible hours, gym membership, high-end workstation."
    },
    {
        "title": "Data Analyst", 
        "department": "Analytics", 
        "company_profile": "E-commerce retail giant.", 
        "description": "Analyze customer behavior datasets to provide actionable insights for the marketing team.", 
        "requirements": "SQL, Python (Pandas/NumPy), Tableau.", 
        "benefits": "Annual bonus, comprehensive healthcare."
    }
]

# Base Scam Jobs
fake_jobs = [
    {
        "title": "URGENT: Data Entry Clerk", 
        "department": "", 
        "company_profile": "", 
        "description": "Make $5000 a week working from home! Just type numbers into a spreadsheet. No experience needed.", 
        "requirements": "Must have a bank account to receive immediate wire transfers.", 
        "benefits": "Unlimited earning potential! $$$"
    },
    {
        "title": "Crypto Typist - Be Your Own Boss", 
        "department": "Finance", 
        "company_profile": "", 
        "description": "Earn massive returns. Just pay a $50 onboarding fee and start earning thousands in crypto daily.", 
        "requirements": "Send your social security number for identity verification.", 
        "benefits": "Fast Cash, flexible schedule."
    },
    {
        "title": "Mystery Shopper Needed ASAP", 
        "department": "Retail", 
        "company_profile": "Global Shoppers Inc.", 
        "description": "We will send you a check for $2000. Deposit it, keep $500, and wire the rest to our agent.", 
        "requirements": "Trustworthy individuals only.", 
        "benefits": "Keep the items you buy!"
    },
    {
        "title": "Remote Email Processor", 
        "department": "Admin", 
        "company_profile": "", 
        "description": "Process emails for us. Earn $50 per email processed. Immediate hiring.", 
        "requirements": "Valid ID and bank details required upfront before training.", 
        "benefits": "Work 1 hour a day."
    }
]

# Generate exactly 50 rows (mixing legit and fake to test the model)
data = []
locations = ['San Francisco, CA', 'Mumbai, MH', 'Remote', 'Bengaluru, KA', 'Austin, TX', 'Work From Home']

for i in range(1, 51):
    # Create an 80% Real / 20% Fake split to mimic real-world job boards
    is_legit = random.random() > 0.2 
    
    if is_legit:
        job = random.choice(legit_jobs).copy()
        job['location'] = random.choice(locations[:4])
    else:
        job = random.choice(fake_jobs).copy()
        job['location'] = random.choice(locations[2:])
        
    # Append a unique ID to the title so you can easily track rows in the UI table
    job['title'] = f"REQ-{1000+i}: {job['title']}"
    data.append(job)

# Save to CSV
df = pd.DataFrame(data)
filename = 'bulk_test_dataset_50.csv'
df.to_csv(filename, index=False)
print(f"✅ Successfully created '{filename}' with 50 perfectly formatted rows!")