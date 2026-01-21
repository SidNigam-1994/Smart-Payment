"""
Payment Validation Module
Provides additional validation for payment processing
"""

import re
from typing import Optional, Tuple
from datetime import datetime


class PaymentValidator:
    """Validator class for payment-related data"""
    
    # Card brand patterns
    CARD_PATTERNS = {
        'visa': r'^4[0-9]{12}(?:[0-9]{3})?$',
        'mastercard': r'^5[1-5][0-9]{14}$',
        'amex': r'^3[47][0-9]{13}$',
        'discover': r'^6(?:011|5[0-9]{2})[0-9]{12}$'
    }
    
    def __init__(self):
        self.validation_errors = []
    
    def validate_card_number(self, card_number: str) -> Tuple[bool, Optional[str]]:
        """
        Validate credit card number using Luhn algorithm
        Returns: (is_valid, card_brand)
        """
        # Remove spaces and dashes
        card_number = re.sub(r'[\s-]', '', card_number)
        
        # Check if only digits
        if not card_number.isdigit():
            return False, None
        
        # Check length
        if len(card_number) < 13 or len(card_number) > 19:
            return False, None
        
        # Identify card brand
        card_brand = self._identify_card_brand(card_number)
        
        # Luhn algorithm validation
        if not self._luhn_check(card_number):
            return False, card_brand
        
        return True, card_brand
    
    def _identify_card_brand(self, card_number: str) -> Optional[str]:
        """Identify the card brand based on number pattern"""
        for brand, pattern in self.CARD_PATTERNS.items():
            if re.match(pattern, card_number):
                return brand
        return None
    
    def _luhn_check(self, card_number: str) -> bool:
        """Perform Luhn algorithm check"""
        def digits_of(n):
            return [int(d) for d in str(n)]
        
        digits = digits_of(card_number)
        odd_digits = digits[-1::-2]
        even_digits = digits[-2::-2]
        
        checksum = sum(odd_digits)
        for digit in even_digits:
            checksum += sum(digits_of(digit * 2))
        
        return checksum % 10 == 0
    
    def validate_expiry_date(self, month: int, year: int) -> bool:
        """
        Validate card expiry date
        """
        # Check month range
        if month < 1 or month > 12:
            return False
        
        # Check if card is expired
        current_date = datetime.now()
        current_year = current_date.year
        current_month = current_date.month
        
        # Convert 2-digit year to 4-digit if needed
        if year < 100:
            year += 2000
        
        # Check if expired
        if year < current_year:
            return False
        if year == current_year and month < current_month:
            return False
        
        # Check if expiry is too far in future (more than 20 years)
        if year > current_year + 20:
            return False
        
        return True
    
    def validate_cvv(self, cvv: str, card_brand: Optional[str] = None) -> bool:
        """
        Validate CVV based on card brand
        """
        if not cvv.isdigit():
            return False
        
        # American Express uses 4-digit CVV, others use 3-digit
        if card_brand == 'amex':
            return len(cvv) == 4
        else:
            return len(cvv) == 3
    
    def validate_amount(self, amount: float, min_amount: float = 0.50, max_amount: float = 999999.99) -> bool:
        """
        Validate payment amount
        """
        if amount < min_amount:
            return False
        if amount > max_amount:
            return False
        
        # Check for valid decimal places (max 2)
        amount_str = str(amount)
        if '.' in amount_str:
            decimal_places = len(amount_str.split('.')[1])
            if decimal_places > 2:
                return False
        
        return True
    
    def validate_currency_code(self, currency: str) -> bool:
        """
        Validate ISO 4217 currency code
        """
        # List of common currency codes
        valid_currencies = [
            'USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD', 'CHF', 'CNY', 
            'INR', 'MXN', 'BRL', 'ZAR', 'NZD', 'SGD', 'HKD', 'SEK',
            'NOK', 'DKK', 'PLN', 'THB', 'MYR', 'IDR', 'PHP', 'KRW'
        ]
        
        return currency.upper() in valid_currencies
    
    def sanitize_card_number(self, card_number: str) -> str:
        """
        Sanitize card number for logging/storage (show only last 4 digits)
        """
        card_number = re.sub(r'[\s-]', '', card_number)
        if len(card_number) < 4:
            return '****'
        return '*' * (len(card_number) - 4) + card_number[-4:]


def validate_payment_request(amount: float, currency: str, card_number: str, 
                            exp_month: int, exp_year: int, cvv: str) -> dict:
    """
    Comprehensive payment request validation
    Returns dict with validation results
    """
    validator = PaymentValidator()
    results = {
        'valid': True,
        'errors': []
    }
    
    # Validate amount
    if not validator.validate_amount(amount):
        results['valid'] = False
        results['errors'].append('Invalid payment amount')
    
    # Validate currency
    if not validator.validate_currency_code(currency):
        results['valid'] = False
        results['errors'].append('Invalid currency code')
    
    # Validate card number
    is_valid_card, card_brand = validator.validate_card_number(card_number)
    if not is_valid_card:
        results['valid'] = False
        results['errors'].append('Invalid card number')
    else:
        results['card_brand'] = card_brand
    
    # Validate expiry
    if not validator.validate_expiry_date(exp_month, exp_year):
        results['valid'] = False
        results['errors'].append('Invalid or expired card')
    
    # Validate CVV
    if not validator.validate_cvv(cvv, card_brand):
        results['valid'] = False
        results['errors'].append('Invalid CVV')
    
    return results
