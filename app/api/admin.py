from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from bson import ObjectId
from datetime import datetime, timedelta
from pydantic import BaseModel
from app.api.auth import get_current_user
from app.core.database import get_db

router = APIRouter()

class PortfolioCreate(BaseModel):
    name: str
    client_id: str
    description: Optional[str] = ""
    status: str = "active"

@router.get("/clients")
async def get_all_clients(
    current_user = Depends(get_current_user),
    db = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    clients = await db.users.find({"role": "client"}).skip(skip).limit(limit).to_list(limit)
    
    for client in clients:
        client["_id"] = str(client["_id"])
        # Get client stats
        file_count = await db.files.count_documents({"user_id": ObjectId(client["_id"])})
        report_count = await db.reports.count_documents({"user_id": ObjectId(client["_id"])})
        
        # Get client portfolios/projects
        portfolios = await db.projects.find({"user_id": ObjectId(client["_id"])}).to_list(100)
        for portfolio in portfolios:
            portfolio["_id"] = str(portfolio["_id"])
            # Get assets for this portfolio
            assets = await db.assets.find({"project_id": ObjectId(portfolio["_id"])}).to_list(100)
            for asset in assets:
                asset["_id"] = str(asset["_id"])
            portfolio["assets"] = assets
            portfolio["asset_count"] = len(assets)
        
        client["stats"] = {
            "files": file_count,
            "reports": report_count,
            "portfolios": len(portfolios),
            "total_assets": sum(p["asset_count"] for p in portfolios)
        }
        client["portfolios"] = portfolios
    
    total = await db.users.count_documents({"role": "client"})
    
    return {
        "clients": clients,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/client/{client_id}")
async def get_client_details(
    client_id: str,
    current_user = Depends(get_current_user),
    db = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    client = await db.users.find_one({"_id": ObjectId(client_id), "role": "client"})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    client["_id"] = str(client["_id"])
    
    # Get client files
    files = await db.files.find({"user_id": ObjectId(client_id)}).to_list(100)
    for file in files:
        file["_id"] = str(file["_id"])
    
    # Get client reports
    reports = await db.reports.find({"user_id": ObjectId(client_id)}).to_list(100)
    for report in reports:
        report["_id"] = str(report["_id"])
    
    return {
        "client": client,
        "files": files,
        "reports": reports,
        "stats": {
            "file_count": len(files),
            "report_count": len(reports)
        }
    }

@router.get("/dashboard-stats")
async def get_dashboard_stats(
    current_user = Depends(get_current_user),
    db = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Get statistics for the last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    total_clients = await db.users.count_documents({"role": "client"})
    total_files = await db.files.count_documents({})
    total_reports = await db.reports.count_documents({})
    
    new_clients = await db.users.count_documents({
        "role": "client",
        "created_at": {"$gte": thirty_days_ago}
    })
    
    recent_files = await db.files.find({
        "upload_date": {"$gte": thirty_days_ago}
    }).sort("upload_date", -1).to_list(50)
    
    for file in recent_files:
        file["_id"] = str(file["_id"])
    
    return {
        "total_clients": total_clients,
        "total_files": total_files,
        "total_reports": total_reports,
        "new_clients_30d": new_clients,
        "recent_files": recent_files,
        "esg_scores": {
            "average": 75,
            "min": 45,
            "max": 95,
            "trend": "improving"
        }
    }

@router.post("/portfolios")
async def create_portfolio(
    portfolio_data: PortfolioCreate,
    current_user = Depends(get_current_user),
    db = Depends(get_db)
):
    """Create a new portfolio for a client"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Verify client exists
    client = await db.users.find_one({"username": portfolio_data.client_id, "role": "client"})
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client '{portfolio_data.client_id}' not found"
        )
    
    # Check if portfolio name already exists for this client
    existing_portfolio = await db.projects.find_one({
        "user_id": client["_id"],
        "name": portfolio_data.name
    })
    if existing_portfolio:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Portfolio '{portfolio_data.name}' already exists for this client"
        )
    
    # Create portfolio
    portfolio = {
        "name": portfolio_data.name,
        "description": portfolio_data.description,
        "status": portfolio_data.status,
        "user_id": client["_id"],
        "client_id": portfolio_data.client_id,
        "type": "Portfolio",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "hasMeterData": True,
        "vendor": "eGauge",
        "meterName": "Local Mains"
    }
    
    result = await db.projects.insert_one(portfolio)
    portfolio["_id"] = str(result.inserted_id)
    
    # Update client's portfolio_access if not already included
    portfolio_id = portfolio_data.name.lower().replace(" ", "-")
    if portfolio_id not in client.get("portfolio_access", []):
        await db.users.update_one(
            {"_id": client["_id"]},
            {"$addToSet": {"portfolio_access": portfolio_id}}
        )
    
    return {
        "success": True,
        "portfolio": portfolio,
        "message": f"Portfolio '{portfolio_data.name}' created successfully for {client.get('full_name', portfolio_data.client_id)}"
    }

@router.delete("/clients/{username}")
async def delete_client(
    username: str,
    current_user = Depends(get_current_user),
    db = Depends(get_db)
):
    """Delete a client by username"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Find the client
    client = await db.users.find_one({"username": username, "role": "client"})
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client '{username}' not found"
        )
    
    try:
        # Delete client's files
        await db.files.delete_many({"user_id": client["_id"]})
        
        # Delete client's reports
        await db.reports.delete_many({"user_id": client["_id"]})
        
        # Delete client's portfolios/projects
        portfolios = await db.projects.find({"user_id": client["_id"]}).to_list(100)
        for portfolio in portfolios:
            # Delete assets in each portfolio
            await db.assets.delete_many({"project_id": portfolio["_id"]})
            # Delete the portfolio
            await db.projects.delete_one({"_id": portfolio["_id"]})
        
        # Delete the client
        result = await db.users.delete_one({"_id": client["_id"]})
        
        if result.deleted_count > 0:
            return {
                "success": True,
                "message": f"Client '{username}' and all associated data deleted successfully"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete client"
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting client: {str(e)}"
        )

@router.put("/clients/{username}")
async def update_client(
    username: str,
    update_data: dict,
    current_user = Depends(get_current_user),
    db = Depends(get_db)
):
    """Update a client by username"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Find the client
    client = await db.users.find_one({"username": username, "role": "client"})
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client '{username}' not found"
        )
    
    try:
        # Update allowed fields only
        allowed_fields = ["full_name", "email", "phone", "address", "status", "subscription", "company"]
        update_dict = {k: v for k, v in update_data.items() if k in allowed_fields}
        update_dict["updated_at"] = datetime.utcnow()
        
        result = await db.users.update_one(
            {"_id": client["_id"]},
            {"$set": update_dict}
        )
        
        if result.modified_count > 0:
            # Return updated client data
            updated_client = await db.users.find_one({"_id": client["_id"]})
            updated_client["_id"] = str(updated_client["_id"])
            
            return {
                "success": True,
                "client": updated_client,
                "message": f"Client '{username}' updated successfully"
            }
        else:
            return {
                "success": True,
                "message": "No changes made to client"
            }
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating client: {str(e)}"
        )