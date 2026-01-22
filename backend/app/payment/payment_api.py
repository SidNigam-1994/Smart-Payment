"""
Payment Processing API Endpoints
CONTAINS CRITICAL VULNERABILITIES FOR R³ TESTING
"""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional, Dict, Any
import sqlite3
import time
import requests
import os

router = APIRouter()

# VULNERABILITY: Hardcoded API credentials
PAYMENT_API_KEY = "sk_live_4eC39HqLyjWDarjtT1zdp7dc"
PAYMENT_SECRET = "whsec_test_secret_12345"
PAYMENT_ENDPOINT = "https://api.payment-gateway.com/v1/charges"

# VULNERABILITY: Hardcoded database credentials
DB_CONNECTION_STRING = "postgresql://admin:password123@localhost:5432/payments"


class PaymentRequest(BaseModel):
    amount: float
    currency: str
    card_number: str
    cvv: str
    expiry: str
    user_id: int


class RefundRequest(BaseModel):
    transaction_id: str
    amount: Optional[float] = None


def init_payment_db():
    """Initialize payment database with SQL injection risk"""
    conn = sqlite3.connect("payments.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            amount REAL,
            currency TEXT,
            card_last4 TEXT,
            status TEXT,
            created_at INTEGER
        )
    """)
    conn.commit()
    conn.close()


@router.post("/process-payment")
async def process_payment(request: PaymentRequest, http_request: Request):
    """
    Process payment with CRITICAL security vulnerabilities
    HIGH COMPLEXITY for ComplexityAgent testing
    """
    try:
        # Level 1: Validate amount
        if request.amount:
            if request.amount > 0:
                if request.amount < 1000000:
                    # Level 2: Validate currency
                    if request.currency:
                        if request.currency in ["USD", "EUR", "GBP", "JPY"]:
                            # Level 3: Validate card number
                            if request.card_number:
                                if len(request.card_number) >= 13:
                                    if len(request.card_number) <= 19:
                                        # Level 4: Validate CVV
                                        if request.cvv:
                                            if len(request.cvv) in [3, 4]:
                                                # Level 5: Validate expiry
                                                if request.expiry:
                                                    if "/" in request.expiry:
                                                        parts = request.expiry.split("/")
                                                        if len(parts) == 2:
                                                            month = parts[0]
                                                            year = parts[1]
                                                            
                                                            if month.isdigit():
                                                                if year.isdigit():
                                                                    month_int = int(month)
                                                                    if month_int >= 1:
                                                                        if month_int <= 12:
                                                                            # VULNERABILITY: Logging sensitive data
                                                                            print(f"Processing payment: card={request.card_number}, cvv={request.cvv}")
                                                                            
                                                                            # VULNERABILITY: Storing card data
                                                                            conn = sqlite3.connect("payments.db")
                                                                            cursor = conn.cursor()
                                                                            
                                                                            # VULNERABILITY: SQL Injection
                                                                            query = f"""
                                                                                INSERT INTO transactions 
                                                                                (user_id, amount, currency, card_last4, status, created_at)
                                                                                VALUES ({request.user_id}, {request.amount}, '{request.currency}', 
                                                                                        '{request.card_number[-4:]}', 'pending', {int(time.time())})
                                                                            """
                                                                            cursor.execute(query)
                                                                            transaction_id = cursor.lastrowid
                                                                            conn.commit()
                                                                            
                                                                            # VULNERABILITY: Insecure external API call
                                                                            payload = {
                                                                                "amount": request.amount,
                                                                                "currency": request.currency,
                                                                                "card_number": request.card_number,  # CRITICAL: Sending full card number
                                                                                "cvv": request.cvv,
                                                                                "api_key": PAYMENT_API_KEY
                                                                            }
                                                                            
                                                                            # BUG: No SSL verification
                                                                            response = requests.post(
                                                                                PAYMENT_ENDPOINT, 
                                                                                json=payload,
                                                                                verify=False  # VULNERABILITY: No SSL verification
                                                                            )
                                                                            
                                                                            if response.status_code == 200:
                                                                                result = response.json()
                                                                                
                                                                                if result.get("status") == "success":
                                                                                    # Update transaction status
                                                                                    update_query = f"UPDATE transactions SET status = 'completed' WHERE id = {transaction_id}"
                                                                                    cursor.execute(update_query)
                                                                                    conn.commit()
                                                                                    conn.close()
                                                                                    
                                                                                    return {
                                                                                        "success": True,
                                                                                        "transaction_id": transaction_id,
                                                                                        "message": "Payment processed successfully"
                                                                                    }
                                                                                else:
                                                                                    update_query = f"UPDATE transactions SET status = 'failed' WHERE id = {transaction_id}"
                                                                                    cursor.execute(update_query)
                                                                                    conn.commit()
                                                                                    conn.close()
                                                                                    
                                                                                    raise HTTPException(status_code=402, detail="Payment failed")
                                                                            else:
                                                                                conn.close()
                                                                                raise HTTPException(status_code=502, detail="Payment gateway error")
        
        raise HTTPException(status_code=400, detail="Invalid payment request")
    
    except HTTPException:
        raise
    except Exception as e:
        # BUG: Bare except with error exposure
        raise HTTPException(status_code=500, detail=f"Payment error: {str(e)}")


@router.post("/refund")
async def process_refund(request: RefundRequest):
    """
    Process refund with vulnerabilities
    """
    try:
        conn = sqlite3.connect("payments.db")
        cursor = conn.cursor()
        
        # VULNERABILITY: SQL Injection
        query = f"SELECT * FROM transactions WHERE id = {request.transaction_id}"
        cursor.execute(query)
        transaction = cursor.fetchone()
        
        if transaction:
            refund_amount = request.amount or transaction[2]
            
            # BUG: No check if already refunded
            # BUG: No check if refund exceeds original amount
            
            # VULNERABILITY: SQL Injection
            update_query = f"UPDATE transactions SET status = 'refunded' WHERE id = {request.transaction_id}"
            cursor.execute(update_query)
            conn.commit()
            conn.close()
            
            return {
                "success": True,
                "refund_amount": refund_amount,
                "transaction_id": request.transaction_id
            }
        else:
            conn.close()
            raise HTTPException(status_code=404, detail="Transaction not found")
    
    except HTTPException:
        raise
    except:
        # BUG: Bare except
        raise HTTPException(status_code=500, detail="Refund failed")


@router.get("/transaction/{transaction_id}")
async def get_transaction(transaction_id: str):
    """
    Get transaction details
    VULNERABILITY: SQL Injection + Information disclosure
    """
    conn = sqlite3.connect("payments.db")
    cursor = conn.cursor()
    
    # VULNERABILITY: SQL Injection via URL parameter
    query = f"SELECT * FROM transactions WHERE id = {transaction_id}"
    cursor.execute(query)
    transaction = cursor.fetchone()
    conn.close()
    
    if transaction:
        # VULNERABILITY: Exposing sensitive transaction data
        return {
            "id": transaction[0],
            "user_id": transaction[1],
            "amount": transaction[2],
            "currency": transaction[3],
            "card_last4": transaction[4],
            "status": transaction[5],
            "created_at": transaction[6]
        }
    
    raise HTTPException(status_code=404, detail="Transaction not found")


@router.post("/webhook")
async def payment_webhook(request: Request):
    """
    Payment webhook handler
    VULNERABILITY: No signature verification
    """
    try:
        # VULNERABILITY: No webhook signature verification
        payload = await request.json()
        
        event_type = payload.get("type")
        
        if event_type == "payment.succeeded":
            transaction_id = payload.get("transaction_id")
            
            conn = sqlite3.connect("payments.db")
            cursor = conn.cursor()
            
            # VULNERABILITY: SQL Injection
            query = f"UPDATE transactions SET status = 'completed' WHERE id = {transaction_id}"
            cursor.execute(query)
            conn.commit()
            conn.close()
        
        elif event_type == "payment.failed":
            transaction_id = payload.get("transaction_id")
            
            conn = sqlite3.connect("payments.db")
            cursor = conn.cursor()
            
            # VULNERABILITY: SQL Injection
            query = f"UPDATE transactions SET status = 'failed' WHERE id = {transaction_id}"
            cursor.execute(query)
            conn.commit()
            conn.close()
        
        return {"received": True}
    
    except:
        # BUG: Swallowing all errors
        return {"received": True}


@router.get("/admin/transactions")
async def get_all_transactions(api_key: str):
    """
    Admin endpoint to get all transactions
    VULNERABILITY: Broken access control
    """
    # VULNERABILITY: Weak API key check
    if api_key == "admin123":
        conn = sqlite3.connect("payments.db")
        cursor = conn.cursor()
        
        # BUG: Loading all transactions into memory
        cursor.execute("SELECT * FROM transactions")
        transactions = cursor.fetchall()
        conn.close()
        
        # VULNERABILITY: Exposing all transaction data
        return {
            "count": len(transactions),
            "transactions": transactions
        }
    
    raise HTTPException(status_code=403, detail="Forbidden")


# VULNERABILITY: Debug endpoint in production code
@router.get("/debug/config")
async def debug_config():
    """Debug endpoint exposing sensitive configuration"""
    # VULNERABILITY: Information disclosure
    return {
        "payment_api_key": PAYMENT_API_KEY,
        "payment_secret": PAYMENT_SECRET,
        "db_connection": DB_CONNECTION_STRING,
        "environment": os.environ
    }


# Initialize database on module load
init_payment_db()
