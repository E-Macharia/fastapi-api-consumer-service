from pydantic import BaseModel, Field
from typing import List

# ==========================================
# Health Schemas
# ==========================================
class HealthResponse(BaseModel):
    """Schema representing service health status."""
    status: str = Field(description="The current operational status of the service", examples=["healthy"])
    environment: str = Field(description="The deployment environment", examples=["development"])
    external_api_status: str = Field(description="The connectivity status to the external API", examples=["healthy"])
    timestamp: str = Field(description="ISO timestamp of the health check response")


# ==========================================
# Post Schemas
# ==========================================
class PostResponse(BaseModel):
    """
    Schema for a processed/transformed post.
    Demonstrates field renaming (e.g., userId -> user_id) and content summarization.
    """
    post_id: int = Field(alias="id", description="Unique identifier for the post")
    user_id: int = Field(alias="userId", description="The ID of the user who created the post")
    title: str = Field(description="The title of the post")
    snippet: str = Field(description="A shortened summary of the post content")

    # This config allows Pydantic to read fields by both their python name and alias,
    # making it easy to populate the model using raw JSON keys.
    model_config = {
        "populate_by_name": True
    }


# ==========================================
# User Summary Schemas
# ==========================================
class UserSummaryResponse(BaseModel):
    """
    Combined user and posts schema.
    Demonstrates flattening nested dictionaries and merging data from different endpoints.
    """
    user_id: int = Field(description="The user's unique ID")
    full_name: str = Field(description="The user's full name")
    username: str = Field(description="The user's username")
    email: str = Field(description="The user's email address")
    city: str = Field(description="The city where the user resides (extracted from address)")
    company_name: str = Field(description="The name of the user's company")
    posts: List[PostResponse] = Field(description="List of posts created by the user, formatted and cleaned")
