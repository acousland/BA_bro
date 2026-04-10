"""
Test script to demonstrate the Requirements Elicitation API
"""
import asyncio
import aiohttp
import json
from datetime import datetime

class RequirementsElicitationTester:
    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url
        self.session_id = None
    
    async def test_full_workflow(self):
        """Test the complete requirements elicitation workflow"""
        print("🧪 Starting Requirements Elicitation API Test")
        print("=" * 50)
        
        async with aiohttp.ClientSession() as session:
            try:
                # Test 1: Start conversation
                print("\n1. Testing conversation startup...")
                await self._test_start_conversation(session)
                
                # Test 2: Project discovery phase
                print("\n2. Testing project discovery phase...")
                await self._test_project_discovery(session)
                
                # Test 3: Stakeholder identification
                print("\n3. Testing stakeholder identification...")
                await self._test_stakeholder_identification(session)
                
                # Test 4: Functional requirements
                print("\n4. Testing functional requirements gathering...")
                await self._test_functional_requirements(session)
                
                # Test 5: Get conversation status
                print("\n5. Testing status retrieval...")
                await self._test_get_status(session)
                
                # Test 6: Get requirements
                print("\n6. Testing requirements retrieval...")
                await self._test_get_requirements(session)
                
                # Test 7: Export functionality
                print("\n7. Testing export functionality...")
                await self._test_export(session)
                
                print("\n✅ All tests completed successfully!")
                
            except Exception as e:
                print(f"❌ Test failed: {str(e)}")
    
    async def _test_start_conversation(self, session):
        """Test starting a new conversation"""
        async with session.post(f"{self.base_url}/conversations/start") as response:
            if response.status == 200:
                data = await response.json()
                self.session_id = data["session_id"]
                print(f"✅ Conversation started: {self.session_id}")
                print(f"   Current phase: {data['current_phase']}")
                print(f"   Initial message: {data['message'][:100]}...")
            else:
                raise Exception(f"Failed to start conversation: {response.status}")
    
    async def _test_project_discovery(self, session):
        """Test project discovery conversation"""
        messages = [
            "I want to build an e-commerce web application for my small business.",
            "It's for selling handmade jewelry online. I have about 50-100 products.",
            "My budget is around $10,000 and I need it in 3 months.",
            "The target customers are women aged 25-45 who like unique jewelry."
        ]
        
        for msg in messages:
            await self._send_message(session, msg)
    
    async def _test_stakeholder_identification(self, session):
        """Test stakeholder identification"""
        messages = [
            "The main users will be customers browsing and buying jewelry.",
            "I'll be managing the products and orders as the business owner.",
            "My web developer will help maintain the technical aspects.",
            "I might need customer service staff to handle inquiries."
        ]
        
        for msg in messages:
            await self._send_message(session, msg)
    
    async def _test_functional_requirements(self, session):
        """Test functional requirements gathering"""
        messages = [
            "Customers should be able to browse products by category like rings, necklaces, earrings.",
            "They need a shopping cart to add multiple items and checkout securely.",
            "I need an admin panel to manage inventory, add new products, and view orders.",
            "The system should send email confirmations for orders."
        ]
        
        for msg in messages:
            await self._send_message(session, msg)
    
    async def _send_message(self, session, message):
        """Send a message and print the response"""
        payload = {
            "session_id": self.session_id,
            "message": message,
            "role": "user"
        }
        
        async with session.post(
            f"{self.base_url}/conversations/{self.session_id}/message",
            json=payload
        ) as response:
            if response.status == 200:
                data = await response.json()
                print(f"   User: {message}")
                print(f"   Assistant: {data['message'][:150]}...")
                print(f"   Phase: {data['current_phase']}")
            else:
                print(f"❌ Failed to send message: {response.status}")
    
    async def _test_get_status(self, session):
        """Test getting conversation status"""
        async with session.get(f"{self.base_url}/conversations/{self.session_id}/status") as response:
            if response.status == 200:
                data = await response.json()
                print(f"✅ Status retrieved:")
                print(f"   Phase: {data['current_phase']}")
                print(f"   Requirements: {data['requirements_count']}")
                print(f"   Stakeholders: {data['stakeholders_count']}")
            else:
                raise Exception(f"Failed to get status: {response.status}")
    
    async def _test_get_requirements(self, session):
        """Test getting requirements"""
        async with session.get(f"{self.base_url}/conversations/{self.session_id}/requirements") as response:
            if response.status == 200:
                data = await response.json()
                print(f"✅ Requirements retrieved: {data['total_count']} requirements")
                for req in data['requirements'][:3]:  # Show first 3
                    print(f"   - {req['type']}: {req['description'][:50]}...")
            else:
                raise Exception(f"Failed to get requirements: {response.status}")
    
    async def _test_export(self, session):
        """Test export functionality"""
        async with session.post(f"{self.base_url}/conversations/{self.session_id}/export?format=json") as response:
            if response.status == 200:
                data = await response.json()
                print(f"✅ Export successful:")
                print(f"   Project: {data.get('project_context', {}).get('name', 'N/A')}")
                print(f"   Requirements: {len(data.get('requirements', {}).get('functional', []))} functional")
                print(f"   Stakeholders: {len(data.get('stakeholders', []))}")
            else:
                raise Exception(f"Failed to export: {response.status}")

# Example conversation scenarios
EXAMPLE_CONVERSATIONS = {
    "ecommerce": {
        "description": "E-commerce jewelry website",
        "messages": [
            "I want to build an e-commerce website for my jewelry business",
            "It's for selling handmade jewelry online with about 100 products",
            "Budget is $10,000, timeline is 3 months",
            "Target customers are women aged 25-45",
            "Main users are customers and me as the shop owner",
            "Customers browse products, add to cart, and checkout",
            "I need to manage inventory and process orders",
            "System should be fast and secure for payments"
        ]
    },
    "mobile_app": {
        "description": "Task management mobile app", 
        "messages": [
            "I need a mobile app for task management and productivity",
            "It's for professionals who need to organize their work",
            "Budget is flexible, need it in 6 months",
            "Target users are business professionals and freelancers",
            "Users include team members, managers, and individual contributors",
            "Core features: create tasks, set deadlines, track progress",
            "Need team collaboration and file sharing capabilities",
            "Should work offline and sync when connected"
        ]
    }
}

async def run_example_conversation(scenario_name="ecommerce"):
    """Run a pre-defined example conversation"""
    print(f"🎬 Running example conversation: {EXAMPLE_CONVERSATIONS[scenario_name]['description']}")
    print("=" * 60)
    
    tester = RequirementsElicitationTester()
    
    async with aiohttp.ClientSession() as session:
        try:
            # Start conversation
            async with session.post(f"{tester.base_url}/conversations/start") as response:
                if response.status == 200:
                    data = await response.json()
                    tester.session_id = data["session_id"]
                    print(f"✅ Started conversation: {tester.session_id}")
                else:
                    print(f"❌ Failed to start conversation: {response.status}")
                    return
            
            # Send example messages
            messages = EXAMPLE_CONVERSATIONS[scenario_name]["messages"]
            for i, message in enumerate(messages, 1):
                print(f"\n--- Message {i} ---")
                await tester._send_message(session, message)
                
                # Add small delay to make it more readable
                await asyncio.sleep(0.5)
            
            # Get final status
            print(f"\n--- Final Status ---")
            await tester._test_get_status(session)
            
            print(f"\n✅ Example conversation completed!")
            print(f"Session ID: {tester.session_id}")
            
        except Exception as e:
            print(f"❌ Example conversation failed: {str(e)}")

if __name__ == "__main__":
    print("Requirements Elicitation API - Test Suite")
    print("=" * 50)
    print("Choose an option:")
    print("1. Run full test suite")
    print("2. Run e-commerce example")
    print("3. Run mobile app example")
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice == "1":
        asyncio.run(RequirementsElicitationTester().test_full_workflow())
    elif choice == "2":
        asyncio.run(run_example_conversation("ecommerce"))
    elif choice == "3":
        asyncio.run(run_example_conversation("mobile_app"))
    else:
        print("Invalid choice. Running e-commerce example by default.")
        asyncio.run(run_example_conversation("ecommerce"))