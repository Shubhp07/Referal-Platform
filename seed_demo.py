#!/usr/bin/env python3
"""
Script to seed demo user for evaluation
Email: hire-me@anshumat.org
Password: HireMe@2025!
"""

import redis
import json
from datetime import datetime
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

load_dotenv("config.env")

# Redis connection
redis_client = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def seed_demo_user():
    """Create the mandatory demo user for evaluation"""
    
    # Demo user data
    demo_email = "hire-me@anshumat.org"
    demo_password = "HireMe@2025!"
    
    # Check if user already exists
    if redis_client.get(f"user:{demo_email}"):
        print(f"Demo user {demo_email} already exists")
        return
    
    # Create user
    hashed_password = pwd_context.hash(demo_password)
    user_data = {
        "email": demo_email,
        "first_name": "Demo",
        "last_name": "User",
        "hashed_password": hashed_password,
        "created_at": datetime.utcnow().isoformat()
    }
    
    redis_client.set(f"user:{demo_email}", json.dumps(user_data))
    
    # Create demo profile
    profile_data = {
        "user_email": demo_email,
        "personal_info": {
            "phone": "+1-555-0123",
            "location": "San Francisco, CA",
            "linkedin": "https://linkedin.com/in/demouser",
            "bio": "Experienced software engineer looking for new opportunities"
        },
        "education": [
            {
                "degree": "Bachelor of Science",
                "field": "Computer Science",
                "institution": "University of California",
                "year": "2020"
            }
        ],
        "employment": [
            {
                "title": "Senior Software Engineer",
                "company": "Tech Corp",
                "duration": "2020-2024",
                "description": "Led development of scalable web applications"
            }
        ],
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    redis_client.set(f"profile:{demo_email}", json.dumps(profile_data))
    
    # Create sample referrals
    sample_referrals = [
        {
            "id": "ref_demo_1",
            "user_email": demo_email,
            "title": "Senior Frontend Developer",
            "company": "Google",
            "description": "Looking for a senior frontend developer with React experience. Must have 5+ years experience.",
            "status": "open",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        },
        {
            "id": "ref_demo_2",
            "user_email": demo_email,
            "title": "Full Stack Engineer",
            "company": "Microsoft",
            "description": "Full stack position with Python/Django backend and React frontend. Remote work available.",
            "status": "pending",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        },
        {
            "id": "ref_demo_3",
            "user_email": demo_email,
            "title": "DevOps Engineer",
            "company": "Amazon",
            "description": "DevOps engineer position focusing on AWS, Kubernetes, and CI/CD pipelines.",
            "status": "closed",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
    ]
    
    # Store referrals
    referral_ids = []
    for referral in sample_referrals:
        redis_client.set(f"referral:{referral['id']}", json.dumps(referral))
        referral_ids.append(referral['id'])
    
    # Store user's referral list
    redis_client.set(f"user_referrals:{demo_email}", json.dumps(referral_ids))
    
    print(f"Demo user {demo_email} created successfully!")
    print(f"Password: {demo_password}")
    print(f"Created {len(sample_referrals)} sample referrals")
    print("Demo user is ready for evaluation!")

if __name__ == "__main__":
    try:
        seed_demo_user()
    except Exception as e:
        print(f"Error seeding demo user: {e}")
        print("Make sure Redis is running on localhost:6379")
