import requests
import json

# A cache for access token
# So that we don't make a request everytime to safaricom for a new token

token_cache = {
        "access_token": None,
        "expires_at": 0
}

def get_access_token():
    """Get access token from safaricom"""
    # Update the token_cache
    # Let's just have this for now
    token = "HLPSB1bZSOBAy99mxPGWGT2N7FfT"
    return token

def check_payment_status(checkout_request_id):
    """Check payment status"""
    # For now let's return success
    #access_token = get_access_token()

    # We need to check 
    return {"status": "pending", "message": "Very nice"}



def make_payment(phone_number, amount):
    access_token = get_access_token()
    print(f"Making payment of Kshs {amount} from {phone_number}")

    url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"

    payload = json.dumps({
        "BusinessShortCode": 174379,
        "Password": "MTc0Mzc5YmZiMjc5ZjlhYTliZGJjZjE1OGU5N2RkNzFhNDY3Y2QyZTBjODkzMDU5YjEwZjc4ZTZiNzJhZGExZWQyYzkxOTIwMjUwNjAzMTUwNjI1",
        "Timestamp": "20250603150625",
        "TransactionType": "CustomerPayBillOnline",
        "Amount": 1,
        "PartyA": phone_number,
        "PartyB": 174379,
        "PhoneNumber": phone_number,
        "CallBackURL": "https://c26c-197-248-90-111.ngrok-free.app/api/billing/callback/",
        "AccountReference": "CompanyXLTD",
        "TransactionDesc": "Payment of X"
    })

    headers = {
      'Authorization': f'Bearer {access_token}',
      'Content-Type': 'application/json',
      'Cookie': 'incap_ses_1841_2742146=S+sWCw0/SRmBWGHBLoyMGVnkPmgAAAAAA8lV9/9hgxur/6MLeKZjsA==; visid_incap_2742146=FBXi8eMLRju8jzj92wdN3FjkPmgAAAAAQUIPAAAAAACMAQPOA9DHMrRfxs25aUWg'
    }

    try:
        response = requests.request("POST", url, headers=headers, data=payload)
        
        print("Response from making payment", response)
        print("Response from making payment", response.json())
        if response.status_code == 200:
            resp_data = response.json()
            print("Success dude")
            return True, response.json()
        else:
            print("Failed duded")
            return False, None
    except Exception as e:
        # TODO I need to do some loggin here
        print(f"Payment error: {e}")
        return False, None
