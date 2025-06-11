import random
import string

def generate_credentials(mac):
    print("From generate credentials", mac)
    username = mac.replace(":", "") + str(random.randint(100, 999))
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=6))

    return username, password
		
