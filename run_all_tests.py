"""
Comprehensive SmartMarket Application Test Suite
Tests all major features and functionality
"""

import asyncio
from app.database.repo import init_db, get_user, upsert_user, get_data_auto, get_data_no_pop, pop_account
from app.database.balance_repo import add_balance, get_balance, subtract_balance, get_last_transactions
from app.database.shop_repo import (
    get_categories, get_products_by_category, get_product_by_key,
    create_order, decrease_stock
)
from app.database.cryptobot_repo import create_crypto_invoice, get_crypto_invoice, mark_crypto_invoice_paid, mark_crypto_invoice_credited
from app.database.deposit_repo import create_deposit_request, get_deposit_request_by_id, approve_deposit_request
from app.database.delivery_repo import create_delivery_record, get_free_digital_items


async def test_database_init():
    """Test 1: Database Initialization"""
    print("\n" + "="*70)
    print("TEST 1: DATABASE INITIALIZATION")
    print("="*70)
    try:
        await init_db()
        print("✓ Database initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        return False


async def test_user_management():
    """Test 2: User Management"""
    print("\n" + "="*70)
    print("TEST 2: USER MANAGEMENT")
    print("="*70)
    
    try:
        test_user_id = 111111111
        
        # Create user
        await upsert_user(test_user_id, "testuser", "Test User", "ru")
        print("✓ User created")
        
        # Retrieve user
        user = await get_user(test_user_id)
        assert user is not None, "User not found"
        assert user["tg_id"] == test_user_id
        print(f"✓ User retrieved: {user['first_name']}")
        
        return True
    except Exception as e:
        print(f"✗ User management failed: {e}")
        return False


async def test_balance_management():
    """Test 3: Balance Management"""
    print("\n" + "="*70)
    print("TEST 3: BALANCE MANAGEMENT")
    print("="*70)
    
    try:
        test_user_id = 222222222
        
        # Get initial balance (should be 0)
        balance = await get_balance(test_user_id)
        print(f"✓ Initial balance: ${balance}")
        assert balance == 0.0
        
        # Add balance
        result = await add_balance(test_user_id, 100.0, "Test deposit")
        assert result == True
        print("✓ Balance added: +$100.00")
        
        # Check balance
        balance = await get_balance(test_user_id)
        assert balance == 100.0
        print(f"✓ New balance: ${balance}")
        
        # Subtract balance
        result = await subtract_balance(test_user_id, 30.0, "Test purchase")
        assert result == True
        print("✓ Balance subtracted: -$30.00")
        
        # Check balance
        balance = await get_balance(test_user_id)
        assert balance == 70.0
        print(f"✓ Final balance: ${balance}")
        
        # Get transactions
        transactions = await get_last_transactions(test_user_id, 2)
        assert len(transactions) >= 2
        print(f"✓ Transaction history retrieved: {len(transactions)} transactions")
        
        return True
    except Exception as e:
        print(f"✗ Balance management failed: {e}")
        return False


async def test_shop_functionality():
    """Test 4: Shop Functionality"""
    print("\n" + "="*70)
    print("TEST 4: SHOP FUNCTIONALITY")
    print("="*70)
    
    try:
        # Get categories
        categories = await get_categories()
        assert len(categories) > 0
        print(f"✓ Categories retrieved: {len(categories)} categories")
        
        # Get products by category
        if categories:
            category_key = categories[0]["key"]
            products = await get_products_by_category(category_key)
            print(f"✓ Products in '{category_key}': {len(products)} products")
            
            if products:
                product_key = products[0]["product_key"]
                product = await get_product_by_key(product_key)
                assert product is not None
                print(f"✓ Product retrieved: {product['title']} (${product['price']})")
        
        return True
    except Exception as e:
        print(f"✗ Shop functionality failed: {e}")
        return False


async def test_order_creation():
    """Test 5: Order Creation & Management"""
    print("\n" + "="*70)
    print("TEST 5: ORDER CREATION & MANAGEMENT")
    print("="*70)
    
    try:
        test_user_id = 333333333
        
        # Add balance for purchase
        await add_balance(test_user_id, 500.0, "Test balance")
        print("✓ User balance: $500.00")
        
        # Get a product
        categories = await get_categories()
        if categories:
            products = await get_products_by_category(categories[0]["key"])
            if products:
                product = products[0]
                
                # Create order
                order_id = await create_order(
                    user_id=test_user_id,
                    product_id=product["id"],
                    quantity=2,
                    total_amount=product["price"] * 2,
                    status="processing"
                )
                assert order_id is not None
                print(f"✓ Order created: #{order_id}")
                
                # Test stock decrease
                initial_stock = product["stock"]
                result = await decrease_stock(product["id"], 1)
                assert result == True
                print(f"✓ Stock decreased: {initial_stock} → {initial_stock - 1}")
                
                return True
        
        print("⚠ No products available for testing")
        return True
    except Exception as e:
        print(f"✗ Order creation failed: {e}")
        return False


async def test_cryptobot_integration():
    """Test 6: CryptoBot Integration"""
    print("\n" + "="*70)
    print("TEST 6: CRYPTOBOT INTEGRATION")
    print("="*70)
    
    try:
        test_user_id = 444444444
        test_invoice_id = 99999
        
        # Create invoice
        await create_crypto_invoice(
            user_id=test_user_id,
            invoice_id=test_invoice_id,
            amount_usd=50.0,
            bot_invoice_url="https://pay.crypt.bot/test",
            mini_app_invoice_url=None,
            web_app_invoice_url=None,
            status="active"
        )
        print("✓ CryptoBot invoice created")
        
        # Get invoice
        invoice = await get_crypto_invoice(test_invoice_id)
        assert invoice is not None
        print(f"✓ Invoice retrieved: ${invoice['amount_usd']} USD")
        
        # Mark as paid
        await mark_crypto_invoice_paid(test_invoice_id, "paid", "2026-03-29T12:00:00")
        invoice = await get_crypto_invoice(test_invoice_id)
        assert invoice["status"] == "paid"
        print("✓ Invoice marked as paid")
        
        # Mark as credited
        await mark_crypto_invoice_credited(test_invoice_id)
        invoice = await get_crypto_invoice(test_invoice_id)
        assert invoice["credited"] == 1
        print("✓ Invoice marked as credited")
        
        return True
    except Exception as e:
        print(f"✗ CryptoBot integration failed: {e}")
        return False


async def test_deposit_requests():
    """Test 7: Deposit Requests"""
    print("\n" + "="*70)
    print("TEST 7: DEPOSIT REQUESTS")
    print("="*70)
    
    try:
        test_user_id = 555555555
        
        # Create deposit request
        request_id = await create_deposit_request(
            user_id=test_user_id,
            method="BTC",
            network="Bitcoin",
            address="1A1z7agoat7JFhfnUwqZgARhEBnsTuXU5",
            screenshot_file_id="file_123",
            status="pending"
        )
        assert request_id is not None
        print(f"✓ Deposit request created: #{request_id}")
        
        # Get request
        request = await get_deposit_request_by_id(request_id)
        assert request is not None
        assert request["status"] == "pending"
        print(f"✓ Request retrieved: {request['method']} deposit pending")
        
        # Approve request
        await approve_deposit_request(request_id, 100.0, 12345)
        request = await get_deposit_request_by_id(request_id)
        assert request["status"] == "approved"
        print(f"✓ Request approved: +${request['credited_amount']}")
        
        return True
    except Exception as e:
        print(f"✗ Deposit requests failed: {e}")
        return False


async def test_delivery():
    """Test 8: Delivery Management"""
    print("\n" + "="*70)
    print("TEST 8: DELIVERY MANAGEMENT")
    print("="*70)
    
    try:
        # Create delivery record
        delivery_id = await create_delivery_record(
            order_id=1,
            delivery_type="auto",
            content="test_account_data",
            status="done"
        )
        assert delivery_id is not None
        print(f"✓ Delivery record created: #{delivery_id}")
        
        return True
    except Exception as e:
        print(f"✗ Delivery management failed: {e}")
        return False


async def run_all_tests():
    """Run all tests"""
    print("\n" + "="*80)
    print(" "*20 + "SMARTMARKET APPLICATION TEST SUITE")
    print("="*80)
    
    tests = [
        ("Database Initialization", test_database_init),
        ("User Management", test_user_management),
        ("Balance Management", test_balance_management),
        ("Shop Functionality", test_shop_functionality),
        ("Order Creation", test_order_creation),
        ("CryptoBot Integration", test_cryptobot_integration),
        ("Deposit Requests", test_deposit_requests),
        ("Delivery Management", test_delivery),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ Test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*80)
    print(" "*25 + "TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:12} {test_name}")
    
    print("="*80)
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Application is ready for use.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the errors above.")
    
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    asyncio.run(run_all_tests())
