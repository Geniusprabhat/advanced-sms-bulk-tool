import requests
import json
import base64
from typing import List, Dict, Any
from abc import ABC, abstractmethod

class SMSProvider(ABC):
    """Abstract base class for SMS providers"""
    
    @abstractmethod
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_account_info(self) -> Dict[str, Any]:
        pass

class TwilioSMS(SMSProvider):
    def __init__(self, account_sid: str, auth_token: str):
        self.account_sid = account_sid
        self.auth_token = auth_token
        self.base_url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}"
        self.session = requests.Session()
        self.session.auth = (account_sid, auth_token)
        self.session.headers.update({
            'Content-Type': 'application/x-www-form-urlencoded'
        })
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send SMS using Twilio API"""
        url = f"{self.base_url}/Messages.json"
        data = {
            'To': to,
            'Body': message,
            'From': from_name or 'SMS Tool'
        }
        
        try:
            response = self.session.post(url, data=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS using Twilio API"""
        results = []
        for recipient in recipients:
            result = self.send_sms(
                to=recipient.get('phone', ''),
                message=message,
                from_name=from_name
            )
            results.append(result)
        
        return {"results": results, "total_sent": len(results)}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from Twilio"""
        url = f"{self.base_url}/Messages.json"
        params = {"PageSize": limit}
        
        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from Twilio"""
        url = f"{self.base_url}.json"
        
        try:
            response = self.session.get(url)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class OctopushSMS(SMSProvider):
    def __init__(self, user_login: str, api_key: str):
        self.user_login = user_login
        self.api_key = api_key
        self.base_url = "https://api.octopush.com/v1/public"
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send SMS using Octopush API"""
        url = f"{self.base_url}/sms-campaign/send"
        data = {
            "user_login": self.user_login,
            "api_key": self.api_key,
            "sms_recipients": [{"phone_number": to, "first_name": "", "last_name": ""}],
            "sms_text": message,
            "sms_type": "FR",
            "sms_sender": from_name or "SMS Tool"
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS using Octopush API"""
        url = f"{self.base_url}/sms-campaign/send"
        sms_recipients = []
        
        for recipient in recipients:
            sms_recipients.append({
                "phone_number": recipient.get('phone', ''),
                "first_name": recipient.get('name', '').split()[0] if recipient.get('name') else "",
                "last_name": recipient.get('name', '').split()[-1] if recipient.get('name') and len(recipient.get('name', '').split()) > 1 else ""
            })
        
        data = {
            "user_login": self.user_login,
            "api_key": self.api_key,
            "sms_recipients": sms_recipients,
            "sms_text": message,
            "sms_type": "FR",
            "sms_sender": from_name or "SMS Tool"
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from Octopush"""
        url = f"{self.base_url}/sms-campaign/history"
        data = {
            "user_login": self.user_login,
            "api_key": self.api_key,
            "limit": limit
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from Octopush"""
        url = f"{self.base_url}/user/account"
        data = {
            "user_login": self.user_login,
            "api_key": self.api_key
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class TextMagicSMS(SMSProvider):
    def __init__(self, username: str, api_key: str):
        self.username = username
        self.api_key = api_key
        self.base_url = "https://rest.textmagic.com/api/v2"
        self.session = requests.Session()
        self.session.auth = (username, api_key)
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send SMS using TextMagic API"""
        url = f"{self.base_url}/messages"
        data = {
            "text": message,
            "phones": to
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS using TextMagic API"""
        url = f"{self.base_url}/messages"
        phones = [recipient.get('phone', '') for recipient in recipients]
        
        data = {
            "text": message,
            "phones": ",".join(phones)
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from TextMagic"""
        url = f"{self.base_url}/messages"
        params = {"limit": limit}
        
        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from TextMagic"""
        url = f"{self.base_url}/user"
        
        try:
            response = self.session.get(url)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class MessageBirdSMS(SMSProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://rest.messagebird.com"
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'AccessKey {api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send SMS using MessageBird API"""
        url = f"{self.base_url}/messages"
        data = {
            "recipients": to,
            "body": message,
            "originator": from_name or "SMS Tool"
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS using MessageBird API"""
        url = f"{self.base_url}/messages"
        recipients_list = [recipient.get('phone', '') for recipient in recipients]
        
        data = {
            "recipients": ",".join(recipients_list),
            "body": message,
            "originator": from_name or "SMS Tool"
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from MessageBird"""
        url = f"{self.base_url}/messages"
        params = {"limit": limit}
        
        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from MessageBird"""
        url = f"{self.base_url}/balance"
        
        try:
            response = self.session.get(url)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class NexmoSMS(SMSProvider):
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = "https://rest.nexmo.com"
        self.session = requests.Session()
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send SMS using Nexmo/Vonage API"""
        url = f"{self.base_url}/sms/json"
        data = {
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "to": to,
            "text": message,
            "from": from_name or "SMS Tool"
        }
        
        try:
            response = self.session.post(url, data=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS using Nexmo/Vonage API"""
        results = []
        for recipient in recipients:
            result = self.send_sms(
                to=recipient.get('phone', ''),
                message=message,
                from_name=from_name
            )
            results.append(result)
        
        return {"results": results, "total_sent": len(results)}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from Nexmo/Vonage"""
        url = f"{self.base_url}/search/messages"
        params = {
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "limit": limit
        }
        
        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from Nexmo/Vonage"""
        url = f"{self.base_url}/account/get-balance"
        params = {
            "api_key": self.api_key,
            "api_secret": self.api_secret
        }
        
        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class PlivoSMS(SMSProvider):
    def __init__(self, auth_id: str, auth_token: str):
        self.auth_id = auth_id
        self.auth_token = auth_token
        self.base_url = f"https://api.plivo.com/v1/Account/{auth_id}"
        self.session = requests.Session()
        self.session.auth = (auth_id, auth_token)
        self.session.headers.update({
            'Content-Type': 'application/json'
        })
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send SMS using Plivo API"""
        url = f"{self.base_url}/Message/"
        data = {
            "src": from_name or "SMS Tool",
            "dst": to,
            "text": message
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS using Plivo API"""
        url = f"{self.base_url}/Message/"
        dst_list = [recipient.get('phone', '') for recipient in recipients]
        
        data = {
            "src": from_name or "SMS Tool",
            "dst": ",".join(dst_list),
            "text": message
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from Plivo"""
        url = f"{self.base_url}/Message/"
        params = {"limit": limit}
        
        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from Plivo"""
        url = f"{self.base_url}/"
        
        try:
            response = self.session.get(url)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class AWSSNSSMS(SMSProvider):
    def __init__(self, access_key: str, secret_key: str, region: str = "us-east-1"):
        self.access_key = access_key
        self.secret_key = secret_key
        self.region = region
        self.base_url = f"https://sns.{region}.amazonaws.com"
        self.session = requests.Session()
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send SMS using AWS SNS"""
        # Note: AWS SNS requires proper AWS SDK integration
        # This is a simplified implementation
        return {"error": "AWS SNS requires AWS SDK integration. Please use boto3 library."}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS using AWS SNS"""
        return {"error": "AWS SNS requires AWS SDK integration. Please use boto3 library."}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from AWS SNS"""
        return {"error": "AWS SNS requires AWS SDK integration. Please use boto3 library."}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from AWS SNS"""
        return {"error": "AWS SNS requires AWS SDK integration. Please use boto3 library."}

class AzureCommunicationSMS(SMSProvider):
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.base_url = "https://communication.azure.com"
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json'
        })
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send SMS using Azure Communication Services"""
        # Note: Azure Communication Services requires proper SDK integration
        return {"error": "Azure Communication Services requires Azure SDK integration."}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS using Azure Communication Services"""
        return {"error": "Azure Communication Services requires Azure SDK integration."}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from Azure Communication Services"""
        return {"error": "Azure Communication Services requires Azure SDK integration."}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from Azure Communication Services"""
        return {"error": "Azure Communication Services requires Azure SDK integration."}

# Provider registry
SMS_PROVIDERS = {
    "ClickSend": {
        "class": "ClickSendSMS",
        "credentials": ["username", "api_key"],
        "description": "Global SMS service with competitive rates"
    },
    "Bird.com": {
        "class": "BirdSMS", 
        "credentials": ["api_key"],
        "description": "European SMS provider with good delivery rates"
    },
    "Twilio": {
        "class": "TwilioSMS",
        "credentials": ["account_sid", "auth_token"],
        "description": "Popular cloud communications platform"
    },
    "Octopush": {
        "class": "OctopushSMS",
        "credentials": ["user_login", "api_key"],
        "description": "French SMS provider with global reach"
    },
    "TextMagic": {
        "class": "TextMagicSMS",
        "credentials": ["username", "api_key"],
        "description": "Reliable SMS service with good API"
    },
    "MessageBird": {
        "class": "MessageBirdSMS",
        "credentials": ["api_key"],
        "description": "Cloud communications platform"
    },
    "Nexmo/Vonage": {
        "class": "NexmoSMS",
        "credentials": ["api_key", "api_secret"],
        "description": "Vonage communications platform"
    },
    "Plivo": {
        "class": "PlivoSMS",
        "credentials": ["auth_id", "auth_token"],
        "description": "Cloud communications platform"
    }
}
