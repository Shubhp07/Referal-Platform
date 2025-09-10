from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
import redis
import json
import os
from typing import Optional, List
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Referral Platform API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://127.0.0.1:3000",
        "http://frontend:3000",
        "http://referral-platform-frontend-1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis connection
redis_client = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

# Security
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Pydantic models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ProfileCreate(BaseModel):
    personal_info: dict
    education: List[dict]
    employment: List[dict]

class ReferralCreate(BaseModel):
    title: str
    company: str
    description: str
    status: str = "open"

class ReferralUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

# Utility functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user_data = redis_client.get(f"user:{email}")
    if user_data is None:
        raise credentials_exception
    
    return json.loads(user_data)

# Authentication endpoints
@app.post("/auth/signup", response_model=Token)
async def signup(user: UserCreate):
    # Check if user already exists
    if redis_client.get(f"user:{user.email}"):
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # Create user
    hashed_password = get_password_hash(user.password)
    user_data = {
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "hashed_password": hashed_password,
        "created_at": datetime.utcnow().isoformat()
    }
    
    redis_client.set(f"user:{user.email}", json.dumps(user_data))
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/auth/login", response_model=Token)
async def login(user: UserLogin):
    user_data = redis_client.get(f"user:{user.email}")
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    user_dict = json.loads(user_data)
    if not verify_password(user.password, user_dict["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

# Profile endpoints
@app.post("/profile")
async def create_profile(profile: ProfileCreate, current_user: dict = Depends(get_current_user)):
    profile_data = {
        "user_email": current_user["email"],
        "personal_info": profile.personal_info,
        "education": profile.education,
        "employment": profile.employment,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    redis_client.set(f"profile:{current_user['email']}", json.dumps(profile_data))
    return {"message": "Profile created successfully", "profile": profile_data}

@app.get("/profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    profile_data = redis_client.get(f"profile:{current_user['email']}")
    if not profile_data:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )
    
    return json.loads(profile_data)

@app.put("/profile")
async def update_profile(profile: ProfileCreate, current_user: dict = Depends(get_current_user)):
    existing_profile = redis_client.get(f"profile:{current_user['email']}")
    if not existing_profile:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )
    
    profile_data = {
        "user_email": current_user["email"],
        "personal_info": profile.personal_info,
        "education": profile.education,
        "employment": profile.employment,
        "created_at": json.loads(existing_profile)["created_at"],
        "updated_at": datetime.utcnow().isoformat()
    }
    
    redis_client.set(f"profile:{current_user['email']}", json.dumps(profile_data))
    return {"message": "Profile updated successfully", "profile": profile_data}

# Referral endpoints
@app.post("/referral")
async def create_referral(referral: ReferralCreate, current_user: dict = Depends(get_current_user)):
    referral_id = f"ref_{datetime.utcnow().timestamp()}"
    referral_data = {
        "id": referral_id,
        "user_email": current_user["email"],
        "title": referral.title,
        "company": referral.company,
        "description": referral.description,
        "status": referral.status,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    redis_client.set(f"referral:{referral_id}", json.dumps(referral_data))
    
    # Add to user's referral list
    user_referrals = redis_client.get(f"user_referrals:{current_user['email']}")
    if user_referrals:
        referrals_list = json.loads(user_referrals)
    else:
        referrals_list = []
    
    referrals_list.append(referral_id)
    redis_client.set(f"user_referrals:{current_user['email']}", json.dumps(referrals_list))
    
    return {"message": "Referral created successfully", "referral": referral_data}

@app.get("/referral")
async def list_referrals(current_user: dict = Depends(get_current_user)):
    user_referrals = redis_client.get(f"user_referrals:{current_user['email']}")
    if not user_referrals:
        return {"referrals": []}
    
    referrals_list = json.loads(user_referrals)
    referrals_data = []
    
    for ref_id in referrals_list:
        referral_data = redis_client.get(f"referral:{ref_id}")
        if referral_data:
            referrals_data.append(json.loads(referral_data))
    
    return {"referrals": referrals_data}

@app.get("/referral/public")
async def get_public_referrals():
    # Get all referrals for public feed
    all_keys = redis_client.keys("referral:*")
    public_referrals = []
    
    for key in all_keys:
        referral_data = redis_client.get(key)
        if referral_data:
            ref_dict = json.loads(referral_data)
            # Remove sensitive information for public view
            public_ref = {
                "id": ref_dict["id"],
                "title": ref_dict["title"],
                "company": ref_dict["company"],
                "description": ref_dict["description"],
                "status": ref_dict["status"],
                "created_at": ref_dict["created_at"]
            }
            public_referrals.append(public_ref)
    
    return {"referrals": public_referrals}

@app.put("/referral/{referral_id}")
async def update_referral(referral_id: str, referral: ReferralUpdate, current_user: dict = Depends(get_current_user)):
    existing_referral = redis_client.get(f"referral:{referral_id}")
    if not existing_referral:
        raise HTTPException(
            status_code=404,
            detail="Referral not found"
        )
    
    referral_data = json.loads(existing_referral)
    
    # Check if user owns this referral
    if referral_data["user_email"] != current_user["email"]:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to update this referral"
        )
    
    # Update fields
    if referral.title is not None:
        referral_data["title"] = referral.title
    if referral.company is not None:
        referral_data["company"] = referral.company
    if referral.description is not None:
        referral_data["description"] = referral.description
    if referral.status is not None:
        referral_data["status"] = referral.status
    
    referral_data["updated_at"] = datetime.utcnow().isoformat()
    
    redis_client.set(f"referral:{referral_id}", json.dumps(referral_data))
    return {"message": "Referral updated successfully", "referral": referral_data}

@app.delete("/referral/{referral_id}")
async def delete_referral(referral_id: str, current_user: dict = Depends(get_current_user)):
    existing_referral = redis_client.get(f"referral:{referral_id}")
    if not existing_referral:
        raise HTTPException(
            status_code=404,
            detail="Referral not found"
        )
    
    referral_data = json.loads(existing_referral)
    
    # Check if user owns this referral
    if referral_data["user_email"] != current_user["email"]:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to delete this referral"
        )
    
    # Delete referral
    redis_client.delete(f"referral:{referral_id}")
    
    # Remove from user's referral list
    user_referrals = redis_client.get(f"user_referrals:{current_user['email']}")
    if user_referrals:
        referrals_list = json.loads(user_referrals)
        if referral_id in referrals_list:
            referrals_list.remove(referral_id)
            redis_client.set(f"user_referrals:{current_user['email']}", json.dumps(referrals_list))
    
    return {"message": "Referral deleted successfully"}

# Search endpoint
@app.get("/referral/search")
async def search_referrals(q: str, current_user: dict = Depends(get_current_user)):
    all_keys = redis_client.keys("referral:*")
    matching_referrals = []
    
    for key in all_keys:
        referral_data = redis_client.get(key)
        if referral_data:
            ref_dict = json.loads(referral_data)
            # Search in title, company, and description
            search_text = f"{ref_dict['title']} {ref_dict['company']} {ref_dict['description']}".lower()
            if q.lower() in search_text:
                matching_referrals.append(ref_dict)
    
    return {"referrals": matching_referrals}

# Dashboard endpoint
@app.get("/dashboard")
async def get_dashboard(current_user: dict = Depends(get_current_user)):
    # Get profile
    profile_data = redis_client.get(f"profile:{current_user['email']}")
    profile = json.loads(profile_data) if profile_data else None
    
    # Get referrals
    user_referrals = redis_client.get(f"user_referrals:{current_user['email']}")
    referrals = []
    if user_referrals:
        referrals_list = json.loads(user_referrals)
        for ref_id in referrals_list:
            referral_data = redis_client.get(f"referral:{ref_id}")
            if referral_data:
                referrals.append(json.loads(referral_data))
    
    return {
        "user": current_user,
        "profile": profile,
        "referrals": referrals,
        "referral_count": len(referrals)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
