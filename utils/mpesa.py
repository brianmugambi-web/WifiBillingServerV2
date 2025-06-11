import requests
import json
import time
import requests
import base64
import datetime
import logging
import os
from requests.auth import HTTPBasicAuth 
from dotenv import load_dotenv

# A cache for access token
# So that we don't make a request everytime to safaricom for a new token

load_dotenv()

# TODO(Read these from environment variables)
MPESA_BASE_URL = os.getenv('MPESA_BASE_URL')
MPESA_CONSUMER_KEY = os.getenv('MPESA_CONSUMER_KEY')
MPESA_CONSUMER_SECRET = os.getenv('MPESA_CONSUMER_SECRET')
MPESA_SHORT_CODE = os.getenv('MPESA_SHORT_CODE')
MPESA_PASSKEY = os.getenv('MPESA_PASSKEY')
CALLBACK_URL = os.getenv('CALLBACK_URL')

token_cache = {
    "access_token": None,
    "expires_at": 0
}


logger = logging.getLogger(__name__)

def get_access_token():
    """Get access token from safaricom"""

    current_time = time.time()

    if token_cache["access_token"] is not None and current_time < token_cache["expires_at"]:
        return token_cache["access_token"]

    try:
        response = requests.get(f"{MPESA_BASE_URL}/oauth/v1/generate?grant_type=client_credentials", auth=HTTPBasicAuth(MPESA_CONSUMER_KEY, MPESA_CONSUMER_SECRET))

        response.raise_for_status()

        data = response.json()
        access_token = data["access_token"]
        expires_in = int(data["expires_in"])

        token_cache["access_token"] = access_token
        token_cache["expires_in"] = current_time + expires_in

        return access_token

    except requests.RequestException as e:
        raise Exception(f"Failed to fetch token {e}")
    except KeyError as e:
        raise Exception(f"Unexpected request format: missing {e}")
    except ValueError as e:
        raise Exception(f"Invalid expires_in value: {e}")

def check_payment_status(checkout_request_id):
    """Check payment status"""
    # For now let's return success
    #access_token = get_access_token()

    # We need to check 
    return {"status": "pending", "message": "Very nice"}

def get_password(short_code, passkey, timestamp):
    """Generate a base64 encoded password for STK push"""
    data_to_encode = f"{short_code}{passkey}{timestamp}"

    return base64.b64encode(data_to_encode.encode()).decode('utf-8')

def get_timestamp():
    """Returns current timestamp"""
    return datetime.datetime.now().strftime("%Y%m%d%H%M%S")

def make_payment(phone_number, amount):
    try:
        access_token = get_access_token()
        short_code = MPESA_SHORT_CODE
        passkey = MPESA_PASSKEY
        callback_url = CALLBACK_URL
        timestamp = get_timestamp()
        password = get_password(short_code, passkey, timestamp)

    
        logger.info(f"Initiating payment of Kshs {amount} from {phone_number}")
        #response = requests.request("POST", url, headers=headers, data=payload)
        
        payload = {
            "BusinessShortCode": short_code,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": 1,
            "PartyA": phone_number,
            "PartyB": short_code,
            "PhoneNumber": phone_number,
            "CallBackURL": callback_url,
            "AccountReference": "WifiYe2",
            "TransactionDesc": "Payment for wifi"
        }
        print("Here", payload)

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        response = requests.post(f"{MPESA_BASE_URL}/mpesa/stkpush/v1/processrequest", headers=headers, json=payload)
        
        if response.status_code == 200:
            logger.info("Payload initiated successfully")
            return True, response.json()

        else:
            logger.error(f"Payment initiation failed: {response.status_code} - {response.text}")
            return False, response.json()

    except Exception as e:
        # TODO I need to do some loggin here
        logger.exception("Exception during STK push payment")
        return False, {"error": str(e)}
