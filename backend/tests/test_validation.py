"""
Unit tests for payment validation module
"""

import pytest
from app.payment.validation import PaymentValidator, validate_payment_request


class TestPaymentValidator:
    """Test suite for PaymentValidator class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.validator = PaymentValidator()
    
    def test_validate_visa_card(self):
        """Test validation of Visa card numbers"""
        # Valid Visa card
        is_valid, brand = self.validator.validate_card_number("4532015112830366")
        assert is_valid is True
        assert brand == "visa"
    
    def test_validate_mastercard(self):
        """Test validation of Mastercard numbers"""
        # Valid Mastercard
        is_valid, brand = self.validator.validate_card_number("5425233430109903")
        assert is_valid is True
        assert brand == "mastercard"
    
    def test_validate_amex_card(self):
        """Test validation of American Express card numbers"""
        # Valid Amex
        is_valid, brand = self.validator.validate_card_number("374245455400126")
        assert is_valid is True
        assert brand == "amex"
    
    def test_invalid_card_number(self):
        """Test validation rejects invalid card numbers"""
        is_valid, brand = self.validator.validate_card_number("1234567890123456")
        assert is_valid is False
    
    def test_card_number_with_spaces(self):
        """Test validation handles card numbers with spaces"""
        is_valid, brand = self.validator.validate_card_number("4532 0151 1283 0366")
        assert is_valid is True
        assert brand == "visa"
    
    def test_validate_expiry_date_valid(self):
        """Test validation of valid expiry dates"""
        # Future date should be valid
        assert self.validator.validate_expiry_date(12, 2025) is True
    
    def test_validate_expiry_date_expired(self):
        """Test validation rejects expired dates"""
        # Past date should be invalid
        assert self.validator.validate_expiry_date(1, 2020) is False
    
    def test_validate_expiry_date_invalid_month(self):
        """Test validation rejects invalid months"""
        assert self.validator.validate_expiry_date(13, 2025) is False
        assert self.validator.validate_expiry_date(0, 2025) is False
    
    def test_validate_cvv_standard(self):
        """Test CVV validation for standard cards"""
        assert self.validator.validate_cvv("123", "visa") is True
        assert self.validator.validate_cvv("456", "mastercard") is True
    
    def test_validate_cvv_amex(self):
        """Test CVV validation for American Express"""
        assert self.validator.validate_cvv("1234", "amex") is True
        assert self.validator.validate_cvv("123", "amex") is False
    
    def test_validate_cvv_invalid(self):
        """Test CVV validation rejects invalid CVVs"""
        assert self.validator.validate_cvv("12", "visa") is False
        assert self.validator.validate_cvv("abcd", "visa") is False
    
    def test_validate_amount_valid(self):
        """Test amount validation with valid amounts"""
        assert self.validator.validate_amount(10.00) is True
        assert self.validator.validate_amount(100.50) is True
        assert self.validator.validate_amount(9999.99) is True
    
    def test_validate_amount_invalid(self):
        """Test amount validation rejects invalid amounts"""
        assert self.validator.validate_amount(0.25) is False  # Below minimum
        assert self.validator.validate_amount(0) is False
        assert self.validator.validate_amount(-10) is False
        assert self.validator.validate_amount(1000000) is False  # Above maximum
    
    def test_validate_currency_code(self):
        """Test currency code validation"""
        assert self.validator.validate_currency_code("USD") is True
        assert self.validator.validate_currency_code("usd") is True
        assert self.validator.validate_currency_code("EUR") is True
        assert self.validator.validate_currency_code("GBP") is True
        assert self.validator.validate_currency_code("XXX") is False
        assert self.validator.validate_currency_code("INVALID") is False
    
    def test_sanitize_card_number(self):
        """Test card number sanitization for logging"""
        sanitized = self.validator.sanitize_card_number("4532015112830366")
        assert sanitized == "************0366"
        
        sanitized = self.validator.sanitize_card_number("4532 0151 1283 0366")
        assert sanitized == "************0366"


class TestValidatePaymentRequest:
    """Test suite for validate_payment_request function"""
    
    def test_valid_payment_request(self):
        """Test validation of a complete valid payment request"""
        result = validate_payment_request(
            amount=100.00,
            currency="USD",
            card_number="4532015112830366",
            exp_month=12,
            exp_year=2025,
            cvv="123"
        )
        assert result['valid'] is True
        assert len(result['errors']) == 0
        assert result['card_brand'] == 'visa'
    
    def test_invalid_payment_request_amount(self):
        """Test validation rejects invalid amounts"""
        result = validate_payment_request(
            amount=0.25,  # Below minimum
            currency="USD",
            card_number="4532015112830366",
            exp_month=12,
            exp_year=2025,
            cvv="123"
        )
        assert result['valid'] is False
        assert 'Invalid payment amount' in result['errors']
    
    def test_invalid_payment_request_card(self):
        """Test validation rejects invalid card numbers"""
        result = validate_payment_request(
            amount=100.00,
            currency="USD",
            card_number="1234567890123456",  # Invalid
            exp_month=12,
            exp_year=2025,
            cvv="123"
        )
        assert result['valid'] is False
        assert 'Invalid card number' in result['errors']
    
    def test_invalid_payment_request_multiple_errors(self):
        """Test validation returns multiple errors"""
        result = validate_payment_request(
            amount=0.25,  # Invalid amount
            currency="XXX",  # Invalid currency
            card_number="1234567890123456",  # Invalid card
            exp_month=13,  # Invalid month
            exp_year=2020,  # Expired
            cvv="12"  # Invalid CVV
        )
        assert result['valid'] is False
        assert len(result['errors']) > 1
